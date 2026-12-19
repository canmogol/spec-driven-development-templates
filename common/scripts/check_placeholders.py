#!/usr/bin/env python3
"""Lists the fill-in placeholders (`<Capitalised text>`) still left in the project's docs, so none is forgotten.

A new project starts with placeholders in `product/`, `docs/`, `SECURITY.md` and the README: the mission, the
threat model's assets, the answer time for security reports. This check names each one with its file and line.

| Phase 0 of product/roadmap.md | Result |
| --- | --- |
| An item still open | A warning per placeholder; exit 0 |
| Every item ticked | An error per placeholder; exit 1 |

What counts: `<` and a capital letter up to the next `>`, outside inline code and fenced code blocks, in every
Markdown file but `specs/` (the spec template keeps its placeholders), `.github/` (the PR template), built or
downloaded folders, and the third-party texts `scripts/third_party_notices.py` copies (`THIRD-PARTY-NOTICES.md`,
`third-party-licenses/`), which the project doesn't write. `<!-- comments -->`, HTML tags and `<https://...>` links
don't count.

Usage: python3 -I scripts/check_placeholders.py [ROOT]
"""
import os
import re
import sys

SKIP = {".git", ".github", "specs", "node_modules", "target", "dist", "build", "vendor", ".venv", "__pycache__",
        "coverage", "playwright-report", "test-results", "third-party-licenses"}
# Written by scripts/third_party_notices.py from the packages' own texts.
SKIP_FILES = {"THIRD-PARTY-NOTICES.md"}
PLACEHOLDER = re.compile(r"<[A-Z][^<>\n]*>")
CODE = re.compile(r"`[^`\n]*`|<!--.*?-->")
FENCE = re.compile(r"^\s*(```|~~~)")


def placeholders(root):
    """(relative path, line number, placeholder) for every placeholder, in a stable order."""
    found = []
    for folder, dirs, names in os.walk(root):
        dirs[:] = sorted(d for d in dirs if d not in SKIP)
        for name in sorted(names):
            if not name.endswith(".md") or name in SKIP_FILES:
                continue
            path = os.path.join(folder, name)
            with open(path, encoding="utf-8") as f:
                lines = f.read().splitlines()
            fenced = False
            for number, line in enumerate(lines, 1):
                if FENCE.match(line):
                    fenced = not fenced
                    continue
                if fenced:
                    continue
                for m in PLACEHOLDER.finditer(CODE.sub("", line)):
                    found.append((os.path.relpath(path, root), number, m.group(0)))
    return found


def phase0_done(root):
    """True when product/roadmap.md's Phase 0 has items and every one is ticked."""
    path = os.path.join(root, "product", "roadmap.md")
    if not os.path.isfile(path):
        return False
    items, inside = [], False
    with open(path, encoding="utf-8") as f:
        for line in f:
            if line.startswith("## "):
                inside = line.startswith("## Phase 0")
            elif inside and re.match(r"^- \[[ xX]\] ", line):
                items.append(line[3] in "xX")
    return bool(items) and all(items)


def main(argv):
    root = argv[1] if len(argv) > 1 else "."
    found = placeholders(root)
    strict = phase0_done(root)
    kind = "error" if strict else "warning"
    for rel, number, text in found:
        print(f"{rel}:{number}: {kind}: placeholder {text} is not filled in")
    if not found:
        print("check_placeholders: no placeholders left")
        return 0
    if strict:
        print(f"check_placeholders: {len(found)} placeholders left and Phase 0 is ticked; fill them in",
              file=sys.stderr)
        return 1
    print(f"check_placeholders: {len(found)} placeholders left; they become errors once Phase 0 is ticked")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
