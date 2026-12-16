"""Compare what was visible at a cutoff with a revised view of that window."""
import csv
from datetime import datetime
import re
import sys


def utc(text):
    if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z", text):
        raise ValueError
    return datetime.strptime(text, "%Y-%m-%dT%H:%M:%SZ")


def compare(source, cutoff):
    rows = csv.reader(source, strict=True)
    if next(rows, []) != ["batch", "occurred", "visible", "units"]:
        raise ValueError
    occurred = {}
    versions = {}
    for batch, event, arrival, value in rows:
        if not re.fullmatch("[a-z][a-z0-9-]{0,31}", batch):
            raise ValueError
        if not re.fullmatch("[0-9]{1,9}|drop", value):
            raise ValueError
        event, arrival = utc(event), utc(arrival)
        if event > arrival or occurred.setdefault(batch, event) != event:
            raise ValueError
        history = versions.setdefault(batch, {})
        if arrival in history:
            raise ValueError
        history[arrival] = None if value == "drop" else int(value)

    old, new = {}, {}
    for batch, history in versions.items():
        if occurred[batch] > cutoff:
            continue
        for instant in sorted(history):
            snapshots = (new, old) if instant <= cutoff else (new,)
            for snapshot in snapshots:
                if history[instant] is None:
                    snapshot.pop(batch, None)
                else:
                    snapshot[batch] = history[instant]
    return old, new


def main(args):
    path, when = args
    with open(path, encoding="utf-8", newline="") as source:
        old, new = compare(source, utc(when))
    for label, view in (("asof", old), ("revised", new)):
        print(f"{label} records={len(view)} units={sum(view.values())}")
    common = old.keys() & new.keys()
    changed = sum(old[k] != new[k] for k in common)
    print(f"late={len(new) - len(common)} changed={changed} withdrawn={len(old) - len(common)}")


if __name__ == "__main__":
    try:
        main(sys.argv[1:])
    except (OSError, ValueError, csv.Error, OverflowError):
        print("INVALID")
        sys.exit(2)
