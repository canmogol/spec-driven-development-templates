#!/usr/bin/env python3
"""Checks a project made by new-project.sh: every common file is there, every placeholder is filled, the git hooks are
executable, CLAUDE.md is the one pointer line, each chosen part has its folder, its stack's files and its
workflows, and the files of the combined/ folders its parts call for (new_project.py, "Combinations") are there.
Fill-in placeholders (`<Capitalised text>`) may stay only where the project fills them in: none in a part's Markdown
files (but the third-party texts of its license notices, written from the packages' own), and no placeholder row
in a table that a part's testing.md, threat-model.md or tech-stack.md added rows to.

Usage: python3 -I scripts/check_generated.py TARGET [--part TYPE/STACK]...
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from new_project import combinations  # noqa: E402 - the generator's own rule for which combined/ folders apply
SKIP = {"__pycache__", ".ruff_cache", ".pytest_cache", "node_modules", "dist", "target", "test-results",
        "playwright-report", "coverage"}
FRAGMENTS = {"testing.md": os.path.join("docs", "testing", "README.md"),
             "threat-model.md": os.path.join("docs", "threat-model.md"),
             "tech-stack.md": os.path.join("product", "tech-stack.md")}
STACK_ONLY = {".github", *FRAGMENTS}
FILL_IN = re.compile(r"<[A-Z][^<>\n]*>")
CELL = re.compile(r"<[^<>`|]+>")
CODE = re.compile(r"`[^`\n]*`|<!--.*?-->")
SHARED = "_shared"
PLACEHOLDER = re.compile(r"\{\{[A-Z][A-Z0-9_]*\}\}")
POINTER = "Read and follow AGENTS.md.\n"
# A part's license notices: copied from third-party packages by scripts/third_party_notices.py, not written here.
NOTICES = ("THIRD-PARTY-NOTICES.md", "third-party-licenses")


def common_files():
    base = os.path.join(ROOT, "common")
    for folder, dirs, names in os.walk(base):
        dirs[:] = [d for d in dirs if d not in SKIP]
        for name in names:
            yield os.path.relpath(os.path.join(folder, name), base)


def stack_files(part):
    """The path in the project of each file of a stack (or of combined/NAME), as new-project.sh places them."""
    kind = part.split("/")[0]
    base = os.path.join(ROOT, part)
    if not os.path.isdir(base) or sorted(n for n in os.listdir(base) if n not in SKIP) == ["README.md"]:
        return
    # A stack's files go to TYPE/; a combined folder's to the project's top folder.
    into = "" if kind == "combined" else kind
    for folder, dirs, names in os.walk(base):
        rel = os.path.relpath(folder, base)
        dirs[:] = [d for d in dirs if d not in SKIP and not (rel == "." and d in STACK_ONLY)]
        for name in names:
            if not (rel == "." and name in STACK_ONLY):
                yield os.path.normpath(os.path.join(into, rel, name))
    workflows = os.path.join(base, ".github", "workflows")
    if os.path.isdir(workflows):
        for name in os.listdir(workflows):
            yield os.path.join(".github", "workflows", name)
    actions = os.path.join(base, ".github", "actions")
    for folder, dirs, names in os.walk(actions):
        dirs[:] = [d for d in dirs if d not in SKIP]
        for name in names:
            yield os.path.join(".github", "actions", os.path.relpath(os.path.join(folder, name), actions))
    # What every stack of the type shares, added before the stack's own.
    if kind != "combined" and not part.endswith("/" + SHARED) and os.path.isdir(os.path.join(ROOT, kind, SHARED)):
        yield from stack_files(f"{kind}/{SHARED}")


def fill_ins(text):
    """The `<Capitalised>` placeholders of a Markdown text, outside code and comments."""
    found, fenced = [], False
    for line in text.splitlines():
        if line.lstrip().startswith(("```", "~~~")):
            fenced = not fenced
        elif not fenced:
            found += FILL_IN.findall(CODE.sub("", line))
    return found


def is_placeholder_row(row):
    cells = [c.strip() for c in row.strip().strip("|").split("|")]
    return bool(CELL.fullmatch(cells[0])) or (len(cells) > 1 and all(CELL.fullmatch(c) for c in cells[1:]))


def headings_with_rows(path):
    """The `## ` headings of a fragment that have table rows under them."""
    headings, heading, header_seen = [], None, False
    with open(path, encoding="utf-8") as f:
        for row in f.read().splitlines():
            if row.startswith("## "):
                heading, header_seen = row, False
            elif heading and row.startswith("|") and not set(row) <= set("|-: "):
                if header_seen and heading not in headings:
                    headings.append(heading)
                header_seen = True
    return headings


def leftover_rows(target, part):
    """Placeholder rows left in the tables that the part's fragments (and its type's _shared ones) add rows to."""
    kind, found = part.split("/")[0], []
    shared = kind != "combined" and os.path.isdir(os.path.join(ROOT, kind, SHARED))
    folders = [part] + ([f"{kind}/{SHARED}"] if shared else [])
    for folder in folders:
        for fragment, dest in FRAGMENTS.items():
            src = os.path.join(ROOT, folder, fragment)
            path = os.path.join(target, dest)
            if not os.path.isfile(src) or not os.path.isfile(path):
                continue
            with open(path, encoding="utf-8") as f:
                lines = f.read().splitlines()
            for heading in headings_with_rows(src):
                if heading not in lines:
                    continue
                i = lines.index(heading) + 1
                while i < len(lines) and not lines[i].startswith(("|", "## ")):
                    i += 1
                rows = []
                while i < len(lines) and lines[i].startswith("|"):
                    rows.append(lines[i])
                    i += 1
                found += [f"{dest}: placeholder row under {heading!r}, which --part {part} fills: {row}"
                          for row in rows[2:] if is_placeholder_row(row)]
    return found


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
    combined = [f"combined/{name}" for name in combinations(p.split("/")[0] for p in parts)]
    for part in parts + combined:
        kind = part.split("/")[0]
        if kind != "combined" and not os.path.isfile(os.path.join(target, kind, "README.md")):
            found.append(f"{kind}/README.md: missing for --part {part}")
        for rel in sorted(stack_files(part)):
            path = os.path.join(target, rel)
            if not os.path.isfile(path):
                found.append(f"{rel}: missing for --part {part}")
            elif rel.endswith(".md") and not any(n in rel.split(os.sep) for n in NOTICES):
                with open(path, encoding="utf-8") as f:
                    found += [f"{rel}: placeholder {p} left by --part {part}" for p in fill_ins(f.read())]
        found += sorted(set(leftover_rows(target, part)))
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
