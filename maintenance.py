"""Build reproducible CSV regression cases from known record mutations."""

import csv
from datetime import date
from io import StringIO
import json
from pathlib import Path
from random import Random

VALUES = {
    "embedded line breaks": ["row one\nrow two", "line 1\r\nline 2", "a\n\nb"],
    "quoted delimiters": [',', '3,200', 'red, blue', 'Smith, A.'],
    "Unicode": ["café", "Jalapeño", "東京", "São Paulo", "पुणे"],
    "escaped quotes": ['He said "yes"', '14" panel', '""', '"High", north'],
    "empty and padded values": ["", " ", "  arch", "end  "],
    "numeric-looking text": ["0003", "3.00", "1e03", "-0", "10000000000000000000"],
}


def encode(columns, rows):
    stream = StringIO(newline="")
    writer = csv.DictWriter(stream, fieldnames=columns)
    writer.writeheader()
    writer.writerows(rows)
    return stream.getvalue()


def scenario(rng, category, composite, schema):
    keys = ["sku", "site"] if composite else ["sku"]
    samples = VALUES[category]
    start = rng.randrange(1, 9000)
    records = [
        {"sku": f"{start + (i//2 if composite else i):06d}", "site": "E" if i%2 else "W",
         "description": rng.choice(samples)} for i in range(5)
    ]
    before = records[:4]
    removed, added = records[3], records[4].copy()
    after = [row.copy() for row in records[:3]] + [added]
    edited = rng.randrange(3)
    old = before[edited]["description"]
    new = rng.choice([s for s in samples if s != old])
    after[edited]["description"] = new

    # Derive expected edits from the operations themselves, independently of the CLI.
    changes = []
    for i, row in enumerate(after):
        fields = {}
        if schema:
            row["note"] = rng.choice(["", "restocked", "held"])
            fields["note"] = {"from": None, "to": row["note"]}
        if i == edited:
            fields["description"] = {"from": old, "to": new}
        if i < 3 and fields:
            changes.append({"key": {k: row[k] for k in keys}, "fields": fields})
    changes.sort(key=lambda item: tuple(item["key"][k] for k in keys))
    rng.shuffle(before)
    rng.shuffle(after)
    return {
        "category": category, "keys": keys,
        "before": encode(before[0].keys(), before),
        "after": encode(list(reversed(after[0])), after),
        "expected": {"added": [added], "removed": [removed], "changed": changes},
    }


def cases(day):
    rng = Random(day.isoformat())
    categories = rng.sample(list(VALUES), 3)
    return [scenario(rng, label, bool(i % 2), i > 1) for i, label in enumerate(categories)]


def update(day: date):
    batch = cases(day)
    data = json.dumps(batch, ensure_ascii=False, indent=2)
    Path("cases.json").write_bytes((data + "\n").encode())
    return ["cases.json"], f"Exercise CSV diffs with {batch[0]['category']} and {batch[1]['category']}"


if __name__ == "__main__":
    update(date.today())
