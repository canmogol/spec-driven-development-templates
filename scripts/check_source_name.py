#!/usr/bin/env python3
"""Fails when the source project's name appears in a file a generated project gets (D-031).

Every file under common/, backend/, frontend/, cli/ and combined/ is read (binary files too, as bytes); a match of
the name in any case is an error. The name may appear in this repository's own docs (the inventory names the source
project once, as a link), never in the templates.

Usage: python3 -I scripts/check_source_name.py [ROOT]
"""
import os
import re
import sys

NAME = re.compile(rb"jharness", re.IGNORECASE)
FOLDERS = ("common", "backend", "frontend", "cli", "combined")
SKIP = {".git", "node_modules", "target", "dist", "__pycache__", ".ruff_cache", "test-results", "playwright-report"}


def findings(root):
    found = []
    for top in FOLDERS:
        for folder, dirs, names in os.walk(os.path.join(root, top)):
            dirs[:] = sorted(d for d in dirs if d not in SKIP)
            for name in sorted(names):
                path = os.path.join(folder, name)
                with open(path, "rb") as f:
                    for n, line in enumerate(f, 1):
                        if NAME.search(line):
                            found.append(f"{os.path.relpath(path, root)}:{n}")
        if NAME.search(top.encode()):
            found.append(top)
    for folder, dirs, names in os.walk(root):
        dirs[:] = [d for d in dirs if d not in SKIP]
        rel = os.path.relpath(folder, root)
        if rel.split(os.sep)[0] in FOLDERS:
            found += [os.path.join(rel, n) for n in dirs + names if NAME.search(n.encode())]
    return found


def main(argv):
    root = argv[1] if len(argv) > 1 else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    found = findings(root)
    for f in found:
        print(f"{f}: names the source project; templates must not (D-031)")
    if found:
        print(f"check_source_name: {len(found)} places", file=sys.stderr)
        return 1
    print(f"check_source_name: {', '.join(FOLDERS)} don't name the source project")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
