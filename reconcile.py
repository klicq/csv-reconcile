"""Compare CSV snapshots without relying on row order."""

import argparse
import csv
import json
from pathlib import Path


def load(stream, keys):
    reader = csv.DictReader(stream, strict=True)
    columns = reader.fieldnames or []
    if len(set(columns)) != len(columns) or "" in columns:
        raise ValueError("Duplicate or blank column title")
    if not keys or not set(keys) <= set(columns):
        raise ValueError("Expected key columns: " + ", ".join(keys))
    records = {}
    for row in reader:
        if None in row or None in row.values():
            raise ValueError(f"Column count mismatch at line {reader.line_num}")
        identifier = tuple(row[k] for k in keys)
        if not all(v.strip() for v in identifier) or identifier in records:
            raise ValueError(f"Blank or repeated key at line {reader.line_num}")
        records[identifier] = row
    return records


def compare(before, after, keys):
    old, new = (load(stream, keys) for stream in (before, after))
    report = {"added": [], "removed": [], "changed": []}
    for identity in sorted(old.keys() | new.keys()):
        if identity not in old:
            report["added"].append(new[identity])
        elif identity not in new:
            report["removed"].append(old[identity])
        else:
            a, b = old[identity], new[identity]
            fields = {k: {"from": a.get(k), "to": b.get(k)}
                      for k in sorted(a.keys() | b.keys()) if a.get(k) != b.get(k)}
            if fields:
                report["changed"].append({"key": dict(zip(keys, identity)), "fields": fields})
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before", type=Path)
    parser.add_argument("after", type=Path)
    parser.add_argument("--key", action="append", required=True)
    parser.add_argument("--counts", action="store_true")
    args = parser.parse_args()
    try:
        with args.before.open(encoding="utf-8-sig", newline="") as old, \
                args.after.open(encoding="utf-8-sig", newline="") as new:
            report = compare(old, new, args.key)
    except (ValueError, OSError, csv.Error) as exc:
        parser.error(str(exc))
    print(json.dumps({k: len(v) for k, v in report.items()} if args.counts else report, indent=2))
    return int(any(report.values()))


if __name__ == "__main__":
    raise SystemExit(main())
