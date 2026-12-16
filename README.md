# As-of replay · 决策时点回放

Could a later correction have influenced an earlier decision? Rebuild a small
inventory report from the versions actually available at the cutoff. Compare it
with today's reconstruction of the same past window. The difference exposes
late arrivals, edits and withdrawals even when their effects cancel out.

先按事件时间确定范围，再按可见时间选择当时版本。即使总数相同，也要核对新增、修订和撤回了几条。
样例模拟陶器工作室的出窑记录，所有数据均为虚构。

## Try it

Unpack this folder. Open a terminal here with Python 3.10+ on PATH.
The script only reads a local CSV and uses the standard library.

```sh
python3 replay.py examples/kiln.csv 2030-04-01T09:00:00Z
python3 replay.py examples/kiln.csv 2030-04-01T09:20:00Z
```

At 09:00 the two visible batches total 12. In the final ledger for that same
window the count is still two and the total is still 12. Yet all three changes matter.

```text
asof records=2 units=12
revised records=2 units=12
late=1 changed=1 withdrawn=1
```

At 09:20 the extra batch is in scope, both totals are 18 across three records,
and all change counts are zero. Success exits 0. Invalid input prints INVALID and exits 2.

## Start your own ledger

Copy [the CSV header](template/ledger.csv) and [decision worksheet](template/decision.md).
Use small local files, one row per version. Keep past rows intact.

| Field | Contract |
| --- | --- |
| batch | Stable anonymous key, lowercase letter followed by up to 31 lowercase letters, digits or hyphens |
| occurred | Time of the event, immutable for a given batch |
| visible | When this version became available, at or after occurrence |
| units | Nonnegative integer up to nine digits, or the word drop for a withdrawal |

Times are UTC at whole seconds in the exact format above. Equal cutoff times count.
Do not guess ingestion times from occurrence. Duplicate batch plus visibility time
is ambiguous and rejected even if the rows agree. Rows can arrive in any order.
The last visible version wins and a later number can restore a withdrawn batch.
To correct an occurrence time, withdraw the old key and add a fresh key.

The revised view uses the latest supplied version for each in-scope batch, including
edits after the cutoff. Never use that view as a historical feature. The late count includes restored keys absent at the cutoff. Changes compare
the two snapshots, so an edit followed by a full reversal disappears. Missing
records and zero units differ. Nothing here verifies the source ledger or proves
that an operator actually saw a record. See [MIT license](LICENSE).

## Regression tests

Run `python3 test_cli.py` here. Expect two tests and OK. The suite drives the CLI in
a temporary working directory and checks exact output and exit codes with new data.
