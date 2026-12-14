#!/usr/bin/env python3
"""Counts docs/inventory.md's items per bucket and checks its Totals table against the count.

Items are the rows of every table whose header starts `| Item | Bucket |`. A bucket is `common`, `type: ...`,
`stack: ...` or `JHarness-only`; anything else is an error.

Usage: python3 -I scripts/count_inventory.py [INVENTORY]
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BUCKETS = ("common", "type", "stack", "JHarness-only")


def count(text):
    counts, errors, in_items = dict.fromkeys(BUCKETS, 0), [], False
    for n, line in enumerate(text.splitlines(), 1):
        cells = [c.strip() for c in line.strip().strip("|").split("|")] if line.startswith("|") else None
        if cells is None:
            in_items = False
            continue
        if cells[:2] == ["Item", "Bucket"]:
            in_items = True
            continue
        if not in_items or all(re.fullmatch(r":?-{3,}:?", c) for c in cells):
            continue
        bucket = cells[1].split(":")[0].strip() if len(cells) > 1 else ""
        if bucket not in BUCKETS:
            errors.append(f"line {n}: unknown bucket {cells[1] if len(cells) > 1 else ''!r}")
        else:
            counts[bucket] += 1
    return counts, errors


def totals(text):
    found = {}
    for bucket in (*BUCKETS, "**All**"):
        m = re.search(rf"^\| {re.escape(bucket)} \| (\**)(\d+)\1 \|$", text, re.MULTILINE)
        if m:
            found[bucket.strip("*")] = int(m.group(2))
    return found


def main(argv):
    path = argv[1] if len(argv) > 1 else os.path.join(ROOT, "docs", "inventory.md")
    with open(path, encoding="utf-8") as f:
        text = f.read()
    counts, errors = count(text)
    counts["All"] = sum(counts.values())
    stated = totals(text)
    for bucket, n in counts.items():
        if stated.get(bucket) != n:
            errors.append(f"Totals: {bucket} says {stated.get(bucket)}, the tables have {n}")
    for e in errors:
        print(e)
    print("count_inventory: " + ", ".join(f"{b} {n}" for b, n in counts.items()))
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
