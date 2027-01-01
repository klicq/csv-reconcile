# CSV Reconcile

Compare CSV snapshots by key and report added, removed and edited records.

Compare two product exports even when the rows or columns have moved.

```sh
python reconcile.py before.csv after.csv --key sku --counts
# {"added": 1, "removed": 1, "changed": 1}
```

Omit `--counts` to see added and removed rows and the old and new values for edited fields.
Repeat `--key` for a composite key. IDs stay as strings, so leading zeros survive.
Missing columns appear as JSON null, while empty cells remain empty strings.

The command exits with 0 for identical records, 1 for differences and 2 for invalid input.
Both UTF-8 files must fit in memory. Duplicate or empty keys stop the comparison.

## Tests

Run `python3 -m unittest -v` in the project directory with Python 3.11+.

The [current regression pack](cases.json) contains paired CSV inputs and
expected edits. The generator knows which records it changed before serializing
them, so the tests can catch errors in both parsing and comparison. The suite
also exercises 300 generated combinations on every run. On selected days GitHub
Actions rotates the checked-in examples. Older packs are available through Git.
