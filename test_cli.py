"""Run from this package root with python3 test_cli.py."""
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parent


class Check(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory(prefix="trial space ")
        self.addCleanup(scratch.cleanup)
        self.tmp = Path(scratch.name)

    def check(self, args, status, expected):
        run = subprocess.run([sys.executable, "-I", "-B", "-S", str(ROOT / SCRIPT), *args],
                             cwd=self.tmp, capture_output=True, text=True, timeout=10)
        self.assertEqual(run.stderr, "")
        self.assertEqual(run.returncode, status)
        self.assertEqual(run.stdout.strip(), expected)

    def test_fixtures(self):
        file = ROOT / "examples/kiln.csv"
        self.check([file, "2030-04-01T09:00:00Z"], 0,
                   "asof records=2 units=12\nrevised records=2 units=12\nlate=1 changed=1 withdrawn=1")
        self.check([file, "2030-04-01T09:20:00Z"], 0,
                   "asof records=3 units=18\nrevised records=3 units=18\nlate=0 changed=0 withdrawn=0")

    def test_alternate_ledger(self):
        path = self.tmp / "new.csv"
        header = "batch,occurred,visible,units\n"
        def stamp(n):
            return f"2035-01-01T00:00:{n:02d}Z"
        def row(i, j, v):
            return f"b,{stamp(i)},{stamp(j)},{v}\n"
        rows = [row(1, 4, 7), row(1, 3, "drop"), row(1, 2, 0)]
        path.write_text(header + "".join(rows))
        self.check([path, stamp(2)], 0,
                   "asof records=1 units=0\nrevised records=1 units=7\nlate=0 changed=1 withdrawn=0")
        self.check([path, stamp(3)], 0,
                   "asof records=0 units=0\nrevised records=1 units=7\nlate=1 changed=0 withdrawn=0")
        self.check([path, stamp(0)], 0,
                   "asof records=0 units=0\nrevised records=0 units=0\nlate=0 changed=0 withdrawn=0")
        self.check([path, "local"], 2, "INVALID")
        for bad in [row(1, 2, 4), row(3, 4, 1), row(1, 0, 3), row(1, 5, -1), row(1, 60, 1)]:
            path.write_text(header + rows[2] + bad)
            self.check([path, stamp(5)], 2, "INVALID")


SCRIPT = "replay.py"

if __name__ == "__main__":
    unittest.main()
