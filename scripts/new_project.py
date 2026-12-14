#!/usr/bin/env python3
"""Makes a new project from these templates: common/ plus one stack per chosen type, with the placeholders filled.

Usage:
  scripts/new-project.sh --name NAME [--slug SLUG] [--description TEXT] [--default-branch BRANCH]
                         [--merge agent|person] [--part TYPE/STACK]... [--git] TARGET

| Option | Default | Fills |
| --- | --- | --- |
| --name | (required) | {{PROJECT_NAME}} |
| --slug | the name in lower case, words joined by - | {{PROJECT_SLUG}} |
| --description | "<One sentence: what it is and for whom.>" | {{PROJECT_DESCRIPTION}} |
| --default-branch | master | {{DEFAULT_BRANCH}} |
| --merge | agent | {{MERGE}}: who merges a green pull request, the agent that wrote the spec or a person |
| --part | none | {{PARTS_TABLE}}, {{PARTS_LIST}}; copies TYPE/STACK/ to TARGET/TYPE/ (see "A stack's files") |
| --git | off | runs git init on the default branch and sets core.hooksPath to .githooks (no commit) |

TYPE is backend, frontend or cli, at most one stack each. TARGET must not exist or be an empty folder. Every
{{UPPER_CASE}} placeholder must be filled; one left over is an error.

A stack's files:

| In TYPE/STACK/ | Goes to |
| --- | --- |
| README.md alone | Nothing: TARGET/TYPE/README.md is a stub saying the template has no files yet |
| .github/workflows/*.yml | TARGET/.github/workflows/ (a name the project already has is an error) |
| .github/actions/NAME/ | TARGET/.github/actions/NAME/ (a name the project already has is an error) |
| .github/dependabot.yml | Its `updates:` entries, appended to TARGET/.github/dependabot.yml |
| .github/required-checks | Its names, appended to TARGET/.github/required-checks (scripts/protect_branch.py) |
| testing.md | Its table rows, appended to the table under the same `## ` heading of TARGET/docs/testing/README.md |
| Everything else | TARGET/TYPE/ |

TYPE/_shared/, when a type has one, holds what all its stacks share; it is added the same way, before the stack.
"""
import argparse
import datetime
import os
import re
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TYPES = ("backend", "frontend", "cli")
SKIP = {"__pycache__", ".ruff_cache", ".pytest_cache", "node_modules", "dist", "target", "test-results",
        "playwright-report", "coverage"}
STACK_ONLY = {".github", "testing.md"}
SHARED = "_shared"
PLACEHOLDER = re.compile(r"\{\{[A-Z][A-Z0-9_]*\}\}")
TITLES = {"backend": "Backend", "frontend": "Frontend", "cli": "CLI"}


class Refused(Exception):
    pass


def slugify(name):
    return re.sub(r"-+", "-", re.sub(r"[^a-z0-9]+", "-", name.lower())).strip("-")


def stacks(kind):
    folder = os.path.join(ROOT, kind)
    if not os.path.isdir(folder):
        return []
    return sorted(d for d in os.listdir(folder) if os.path.isfile(os.path.join(folder, d, "README.md")))


def parse_parts(values):
    parts = {}
    for value in values:
        kind, _, stack = value.partition("/")
        if kind not in TYPES:
            raise Refused(f"unknown type {kind!r} in --part {value}; types: {', '.join(TYPES)}")
        if stack not in stacks(kind):
            raise Refused(f"unknown stack {stack!r} for {kind}; stacks: {', '.join(stacks(kind))}")
        if kind in parts:
            raise Refused(f"two stacks for {kind}: {parts[kind]} and {stack}; a project has one folder per type")
        parts[kind] = stack
    return {k: parts[k] for k in TYPES if k in parts}


def copy_tree(src, dst, skip_top=()):
    copied = 0
    for folder, dirs, names in os.walk(src):
        rel = os.path.relpath(folder, src)
        dirs[:] = sorted(d for d in dirs if d not in SKIP and not (rel == "." and d in skip_top))
        for name in sorted(names):
            if rel == "." and name in skip_top:
                continue
            target = os.path.join(dst, rel, name)
            os.makedirs(os.path.dirname(target), exist_ok=True)
            shutil.copy2(os.path.join(folder, name), target)
            copied += 1
    return copied


def append_dependabot(src, target):
    """Appends the entries under `updates:` of a stack's dependabot.yml to the project's."""
    text = read(src)
    _, found, entries = text.partition("\nupdates:\n")
    if not found or not entries.strip():
        raise Refused(f"{os.path.relpath(src, ROOT)} has no updates: entries")
    path = os.path.join(target, ".github", "dependabot.yml")
    with open(path, "a", encoding="utf-8") as f:
        f.write(entries if entries.endswith("\n") else entries + "\n")


def merge_testing_rows(src, target):
    """Appends each table row of a stack's testing.md to the table under the same ## heading of the project's index.
    Each table's header row must match the project's, so the columns line up."""
    path = os.path.join(target, "docs", "testing", "README.md")
    lines = read(path).split("\n")
    name = os.path.relpath(src, ROOT)
    heading, header = None, None
    for row in read(src).splitlines():
        if row.startswith("## "):
            heading, header = row, None
            continue
        if not row.startswith("|") or set(row) <= set("|- ") or heading is None:
            continue
        if heading not in lines:
            raise Refused(f"{name}: docs/testing/README.md has no {heading!r}")
        start = lines.index(heading) + 1
        while start < len(lines) and not lines[start].startswith(("|", "## ")):
            start += 1
        end = start
        while end < len(lines) and lines[end].startswith("|"):
            end += 1
        if start == end or lines[start].startswith("## "):
            raise Refused(f"{name}: docs/testing/README.md has no table under {heading!r}")
        if header is None:
            header = row
            if row != lines[start]:
                raise Refused(f"{name}: the table under {heading!r} has header {row!r}, not {lines[start]!r}")
            continue
        lines.insert(end, row)
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def copy_part(kind, stack, target):
    """Copies one stack: its files to TARGET/TYPE/, its workflows, Dependabot entries and testing rows to the root."""
    src = os.path.join(ROOT, kind, stack)
    dst = os.path.join(target, kind)
    if sorted(n for n in os.listdir(src) if n not in SKIP) == ["README.md"]:
        os.makedirs(dst, exist_ok=True)
        with open(os.path.join(dst, "README.md"), "w", encoding="utf-8") as f:
            f.write(f"# {{{{PROJECT_NAME}}}} — {TITLES[kind]} ({stack})\n\n"
                    f"The `{kind}/{stack}` template has no files yet. Its README in the templates repository says"
                    " what it will contain.\n")
        return
    copy_tree(src, dst, skip_top=STACK_ONLY)
    workflows = os.path.join(src, ".github", "workflows")
    if os.path.isdir(workflows):
        for name in sorted(os.listdir(workflows)):
            out = os.path.join(target, ".github", "workflows", name)
            if os.path.exists(out):
                raise Refused(f"{kind}/{stack} and another part both have .github/workflows/{name}")
            shutil.copy2(os.path.join(workflows, name), out)
    actions = os.path.join(src, ".github", "actions")
    if os.path.isdir(actions):
        for name in sorted(os.listdir(actions)):
            out = os.path.join(target, ".github", "actions", name)
            if os.path.exists(out):
                raise Refused(f"{kind}/{stack} and another part both have .github/actions/{name}")
            copy_tree(os.path.join(actions, name), out)
    if os.path.isfile(os.path.join(src, ".github", "dependabot.yml")):
        append_dependabot(os.path.join(src, ".github", "dependabot.yml"), target)
    checks = os.path.join(src, ".github", "required-checks")
    if os.path.isfile(checks):
        with open(os.path.join(target, ".github", "required-checks"), "a", encoding="utf-8") as f:
            f.write(read(checks))
    if os.path.isfile(os.path.join(src, "testing.md")):
        merge_testing_rows(os.path.join(src, "testing.md"), target)


def fill(target, values):
    left = []
    for folder, _, names in os.walk(target):
        if ".git" in os.path.relpath(folder, target).split(os.sep):
            continue
        for name in names:
            path = os.path.join(folder, name)
            try:
                with open(path, encoding="utf-8") as f:
                    text = f.read()
            except UnicodeDecodeError:
                continue
            new = text
            for key, value in values.items():
                new = new.replace("{{" + key + "}}", value)
            if new != text:
                with open(path, "w", encoding="utf-8") as f:
                    f.write(new)
            for m in PLACEHOLDER.finditer(new):
                left.append(f"{os.path.relpath(path, target)}: {m.group(0)}")
    return left


def make(args):
    target = os.path.abspath(args.target)
    if os.path.exists(target) and (not os.path.isdir(target) or os.listdir(target)):
        raise Refused(f"{args.target} exists and is not an empty folder; nothing was written")
    if target == ROOT or target.startswith(ROOT + os.sep):
        raise Refused(f"{args.target} is inside the templates repository; pick a folder outside it")
    if not args.name.strip():
        raise Refused("--name is empty")
    slug = args.slug or slugify(args.name)
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", slug):
        raise Refused(f"slug {slug!r} must be lower case letters, digits and single dashes")
    if not re.fullmatch(r"[A-Za-z0-9._/-]+", args.default_branch):
        raise Refused(f"default branch {args.default_branch!r} is not a plain branch name")
    parts = parse_parts(args.part)

    os.makedirs(target, exist_ok=True)
    copy_tree(os.path.join(ROOT, "common"), target)
    for kind, stack in parts.items():
        if os.path.isdir(os.path.join(ROOT, kind, SHARED)):
            copy_part(kind, SHARED, target)
        copy_part(kind, stack, target)

    rows = [f"| `{k}/` | {TITLES[k]}: {s} |" for k, s in parts.items()]
    stack_rows = [f"| {TITLES[k]} | {s} | `{k}/` |" for k, s in parts.items()]
    readme = os.path.join(target, "README.md")
    values = {
        "PROJECT_NAME": args.name.strip(),
        "PROJECT_SLUG": slug,
        "PROJECT_DESCRIPTION": args.description.strip(),
        "DEFAULT_BRANCH": args.default_branch,
        "MERGE": args.merge,
        "DATE": args.date or datetime.date.today().isoformat(),
        "PARTS_LIST": ", ".join(f"{k}/{s}" for k, s in parts.items()) or "no parts yet",
        "PARTS_TABLE": "\n".join(stack_rows) or "| — | — | — |",
    }
    # The README's layout table lists the parts' folders before the common ones; with no parts the row goes.
    with open(readme, encoding="utf-8") as f:
        text = f.read()
    with open(readme, "w", encoding="utf-8") as f:
        f.write(text.replace("{{PARTS_TABLE}}\n", "".join(r + "\n" for r in rows)))
    left = fill(target, values)
    if left:
        raise Refused("placeholders left unfilled (a template bug):\n  " + "\n  ".join(left))

    if args.git:
        subprocess.run(["git", "init", "-q", "-b", args.default_branch, target], check=True)
        subprocess.run(["git", "-C", target, "config", "core.hooksPath", ".githooks"], check=True)
    return target, parts


def main(argv):
    p = argparse.ArgumentParser(prog="new-project.sh", description=__doc__.split("\n")[0])
    p.add_argument("--name", required=True)
    p.add_argument("--slug")
    p.add_argument("--description", default="<One sentence: what it is and for whom.>")
    p.add_argument("--default-branch", default="master")
    p.add_argument("--merge", choices=("agent", "person"), default="agent")
    p.add_argument("--part", action="append", default=[], metavar="TYPE/STACK")
    p.add_argument("--git", action="store_true")
    p.add_argument("--date", help=argparse.SUPPRESS)
    p.add_argument("target")
    args = p.parse_args(argv[1:])
    try:
        target, parts = make(args)
    except Refused as e:
        print(f"new-project: {e}", file=sys.stderr)
        return 1
    print(f"new-project: wrote {target}")
    for kind, stack in parts.items():
        print(f"  {kind}/  from {kind}/{stack}")
    print("Next:")
    if not args.git:
        print(f"  git init -b {args.default_branch} && git config core.hooksPath .githooks")
    print("  merge scripts/agent-settings.json into your coding agent's project settings, if it runs pre-tool hooks")
    print("  push to GitHub, then a developer (never an agent) runs scripts/protect_branch.py to protect"
          f" {args.default_branch}")
    print("  fill in product/mission.md, product/user-stories.md and Phase 1 of product/roadmap.md")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
