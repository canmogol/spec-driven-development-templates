#!/usr/bin/env python3
"""Checks a project made by new-project.sh: every common file is there, every placeholder is filled, the git hooks are
executable, CLAUDE.md is the one pointer line, and each chosen part has its folder.

Usage: python3 -I scripts/check_generated.py TARGET [--part TYPE/STACK]...
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKIP = {"__pycache__", ".ruff_cache", ".pytest_cache"}
PLACEHOLDER = re.compile(r"\{\{[A-Z][A-Z0-9_]*\}\}")
POINTER = "Read and follow AGENTS.md.\n"


def common_files():
    base = os.path.join(ROOT, "common")
    for folder, dirs, names in os.walk(base):
        dirs[:] = [d for d in dirs if d not in SKIP]
        for name in names:
            yield os.path.relpath(os.path.join(folder, name), base)


def problems(target, parts):
    found = []
    for rel in sorted(common_files()):
        if not os.path.isfile(os.path.join(target, rel)):
            found.append(f"{rel}: missing")
    for folder, dirs, names in os.walk(target):
        dirs[:] = [d for d in dirs if d != ".git"]
        for name in names:
            path = os.path.join(folder, name)
            try:
                with open(path, encoding="utf-8") as f:
                    text = f.read()
            except (UnicodeDecodeError, OSError):
                continue
            for m in PLACEHOLDER.finditer(text):
                found.append(f"{os.path.relpath(path, target)}: unfilled {m.group(0)}")
    for hook in ("commit-msg", "pre-commit", "pre-push"):
        path = os.path.join(target, ".githooks", hook)
        if os.path.isfile(path) and not os.access(path, os.X_OK):
            found.append(f".githooks/{hook}: not executable")
    claude = os.path.join(target, "CLAUDE.md")
    if os.path.isfile(claude):
        with open(claude, encoding="utf-8") as f:
            if f.read() != POINTER:
                found.append(f"CLAUDE.md: must be exactly {POINTER.strip()!r}")
    for part in parts:
        kind = part.split("/")[0]
        if not os.path.isfile(os.path.join(target, kind, "README.md")):
            found.append(f"{kind}/README.md: missing for --part {part}")
    return found


def main(argv):
    args = argv[1:]
    if not args:
        print(__doc__, file=sys.stderr)
        return 2
    target, parts, i = args[0], [], 1
    while i < len(args):
        if args[i] == "--part" and i + 1 < len(args):
            parts.append(args[i + 1])
            i += 2
        else:
            print(f"check_generated: unknown argument {args[i]}", file=sys.stderr)
            return 2
    found = problems(target, parts)
    for p in found:
        print(p)
    if found:
        print(f"check_generated: {len(found)} problems in {target}", file=sys.stderr)
        return 1
    print(f"check_generated: {target} has every common file, no placeholders left, {len(parts)} parts")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
