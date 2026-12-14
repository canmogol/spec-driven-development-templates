#!/usr/bin/env python3
"""Makes a new project from these templates: common/ plus one stack per chosen type, with the placeholders filled.

Usage:
  scripts/new-project.sh --name NAME [--slug SLUG] [--description TEXT] [--default-branch BRANCH]
                         [--merge agent|person] [--repo OWNER/NAME] [--cli-name NAME] [--part TYPE/STACK]...
                         [--git] (TARGET | --into EXISTING)

| Option | Default | Fills |
| --- | --- | --- |
| --name | (required) | {{PROJECT_NAME}} |
| --slug | the name in lower case, words joined by - | {{PROJECT_SLUG}} |
| --description | "<One sentence: what it is and for whom.>" | {{PROJECT_DESCRIPTION}} |
| --default-branch | master; with --into, the repository's current branch | {{DEFAULT_BRANCH}} |
| --merge | agent | {{MERGE}}: who merges a green pull request, the agent that wrote the spec or a person |
| --repo | with --into, the GitHub `origin` remote; else OWNER/SLUG | {{REPO}}: install URLs, Go module paths |
| --cli-name | the slug without dashes | {{CLI_NAME}}: the CLI's command and binary name |
| --part | none | {{PARTS_TABLE}}, {{PARTS_LIST}}, {{PARTS_CHECKS}}; copies TYPE/STACK/ to TARGET/TYPE/ |
| --git | off | runs git init on the default branch (not with --into) and sets core.hooksPath to .githooks (no commit) |
| --into | off | applies the templates to EXISTING, a git repository with a clean work tree (see "--into") |

TYPE is backend, frontend or cli, at most one stack each. TARGET must not exist or be an empty folder. Every
{{UPPER_CASE}} placeholder must be filled; one left over is an error.

--into EXISTING, for a repository made on GitHub with a README, a LICENSE and a .gitignore and then cloned:

| Path in EXISTING | What happens |
| --- | --- |
| A path the templates don't write (LICENSE, other files) | Kept as it is |
| README.md | Replaced by the template's; the old text stays in git history (the work tree must be clean) |
| .gitignore | Merged: its lines are kept, the template's lines it lacks are appended |
| Any other path the templates write | A conflict: the run is refused and nothing is written |

A stack's files:

| In TYPE/STACK/ | Goes to |
| --- | --- |
| README.md alone | Nothing: TARGET/TYPE/README.md is a stub saying the template has no files yet |
| .github/workflows/*.yml | TARGET/.github/workflows/ (a name the project already has is an error) |
| .github/actions/NAME/ | TARGET/.github/actions/NAME/ (a name already there is an error), and Dependabot's list |
| .github/dependabot.yml | Its `updates:` entries, appended to TARGET/.github/dependabot.yml |
| .github/required-checks | Its names, appended to TARGET/.github/required-checks (scripts/protect_branch.py) |
| testing.md | Its table rows, merged into TARGET/docs/testing/README.md (see "Rows") |
| threat-model.md, tech-stack.md | The same into TARGET/docs/threat-model.md and TARGET/product/tech-stack.md |
| Everything else | TARGET/TYPE/ |

TYPE/_shared/, when a type has one, holds what all its stacks share; it is added the same way, before the stack.
A stack's display name ("Go, net/http") is the parenthesis at the end of its README's first line.

Combinations: combined/NAME/ holds files for parts that work together, added after the parts when the project has
them. Its .github/ and fragments are placed as a stack's are; everything else goes to the project's top folder, as it
lies (combined/contract/scripts/backend.py to scripts/backend.py).

| Folder | Added with | Adds |
| --- | --- | --- |
| combined/contract/ | a backend, and a frontend or a CLI | contract/, scripts/backend.py, the `contract` job |
| combined/backend-frontend/ | a backend and a frontend | frontend/e2e-backend.sh, the `e2e-frontend` job |
| combined/backend-cli/ | a backend and a CLI | cli/scripts/smoke-backend.sh, the `e2e-cli` job |

Rows: each table row of a fragment goes to the table under the same `## ` heading of the project's file, whose
header row must match; it is appended after the table's last row, and a first cell `T-NN` gets the next threat
number. When a fragment adds rows to a table, that table's placeholder rows (first cell `<...>`, or every other cell
`<...>`) go first, so a part's real rows don't sit under generic ones.
"""
import argparse
import datetime
import os
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TYPES = ("backend", "frontend", "cli")
SKIP = {"__pycache__", ".ruff_cache", ".pytest_cache", "node_modules", "dist", "target", "test-results",
        "playwright-report", "coverage"}
FRAGMENTS = {"testing.md": os.path.join("docs", "testing", "README.md"),
             "threat-model.md": os.path.join("docs", "threat-model.md"),
             "tech-stack.md": os.path.join("product", "tech-stack.md")}
STACK_ONLY = {".github", *FRAGMENTS}
SHARED = "_shared"
# combined/NAME/: added when the project has every type of the first set and, if the second isn't empty, one of it.
COMBINED = {"contract": ({"backend"}, {"frontend", "cli"}),
            "backend-frontend": ({"backend", "frontend"}, set()),
            "backend-cli": ({"backend", "cli"}, set())}
PLACEHOLDER = re.compile(r"\{\{[A-Z][A-Z0-9_]*\}\}")
FILL_IN = re.compile(r"<[^<>`|]+>")
THREAT_ID = re.compile(r"T-(\d+)")
REPO = re.compile(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+")
GITHUB_REMOTE = re.compile(r"^(?:https://github\.com/|git@github\.com:|ssh://git@github\.com/)"
                           r"([A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+?)(?:\.git)?/?$")
TITLES = {"backend": "Backend", "frontend": "Frontend", "cli": "CLI"}
CHECKS = {"backend": "backend/check.sh", "frontend": "frontend/check.sh", "cli": "cli/check.sh"}
LICENSES = ("LICENSE", "COPYING")
# --into: the paths that may already exist, and what happens to them.
REPLACED, MERGED = "README.md", ".gitignore"


class Refused(Exception):
    pass


def slugify(name):
    return re.sub(r"-+", "-", re.sub(r"[^a-z0-9]+", "-", name.lower())).strip("-")


def stacks(kind):
    folder = os.path.join(ROOT, kind)
    if not os.path.isdir(folder):
        return []
    return sorted(d for d in os.listdir(folder) if os.path.isfile(os.path.join(folder, d, "README.md")))


def display_name(kind, stack):
    """The parenthesis of the stack README's first line (`# X — Backend (Go, net/http)`), else the stack's folder."""
    with open(os.path.join(ROOT, kind, stack, "README.md"), encoding="utf-8") as f:
        m = re.search(r"\(([^()]+)\)\s*$", f.readline())
    return m.group(1) if m else stack


def combinations(kinds):
    """The combined/ folders a project with these types gets, in COMBINED's order."""
    kinds = set(kinds)
    return [name for name, (every, one_of) in COMBINED.items() if every <= kinds and (not one_of or one_of & kinds)]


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


def add_action_folder(name, target):
    """Lists .github/actions/NAME under the project's github-actions entry, so Dependabot updates its pins too."""
    path = os.path.join(target, ".github", "dependabot.yml")
    text = read(path)
    anchor = "  - package-ecosystem: github-actions\n    directories:\n      - /\n"
    if anchor not in text:
        raise Refused("common/.github/dependabot.yml has no github-actions entry with `directories: - /`")
    with open(path, "w", encoding="utf-8") as f:
        f.write(text.replace(anchor, f"{anchor}      - /.github/actions/{name}\n", 1))


def cells(row):
    return [c.strip() for c in row.strip().strip("|").split("|")]


def is_placeholder_row(row):
    """A row the project is meant to fill in: its first cell, or every other cell, is a `<...>` placeholder."""
    c = cells(row)
    return bool(FILL_IN.fullmatch(c[0])) or (len(c) > 1 and all(FILL_IN.fullmatch(x) for x in c[1:]))


def merge_rows(src, target, dest):
    """Merges each table row of a stack's fragment into the table under the same ## heading of TARGET/dest (see
    "Rows" in the module docstring). Each table's header row must match the project's, so the columns line up."""
    path = os.path.join(target, dest)
    lines = read(path).split("\n")
    name = os.path.relpath(src, ROOT)
    heading, header, cleared = None, None, set()
    for row in read(src).splitlines():
        if row.startswith("## "):
            heading, header = row, None
            continue
        if not row.startswith("|") or set(row) <= set("|-: ") or heading is None:
            continue
        if heading not in lines:
            raise Refused(f"{name}: {dest} has no {heading!r}")
        start = lines.index(heading) + 1
        while start < len(lines) and not lines[start].startswith(("|", "## ")):
            start += 1
        end = start
        while end < len(lines) and lines[end].startswith("|"):
            end += 1
        if start == end or lines[start].startswith("## "):
            raise Refused(f"{name}: {dest} has no table under {heading!r}")
        if header is None:
            header = row
            if row != lines[start]:
                raise Refused(f"{name}: the table under {heading!r} has header {row!r}, not {lines[start]!r}")
            continue
        if heading not in cleared:
            cleared.add(heading)
            keep = [line for line in lines[start + 2:end] if not is_placeholder_row(line)]
            lines[start + 2:end] = keep
            end = start + 2 + len(keep)
        if cells(row)[0] == "T-NN":
            used = [int(m.group(1)) for line in lines[start + 2:end] if (m := THREAT_ID.fullmatch(cells(line)[0]))]
            row = row.replace("T-NN", f"T-{max(used, default=0) + 1:02d}", 1)
        lines.insert(end, row)
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))


def merge_testing_rows(src, target):
    merge_rows(src, target, FRAGMENTS["testing.md"])


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def copy_part(kind, stack, target):
    """Copies one stack: its files to TARGET/TYPE/, its workflows, Dependabot entries and rows to the root."""
    src = os.path.join(ROOT, kind, stack)
    dst = os.path.join(target, kind)
    if sorted(n for n in os.listdir(src) if n not in SKIP) == ["README.md"]:
        os.makedirs(dst, exist_ok=True)
        with open(os.path.join(dst, "README.md"), "w", encoding="utf-8") as f:
            f.write(f"# {{{{PROJECT_NAME}}}} — {TITLES[kind]} ({stack})\n\n"
                    f"The `{kind}/{stack}` template has no files yet. Its README in the templates repository says"
                    " what it will contain.\n")
        return
    add_folder(src, dst, target, f"{kind}/{stack}")


def add_folder(src, dst, target, label):
    """Adds a stack or combined/ folder: its files to dst, its workflows, actions, Dependabot entries, required checks
    and fragment rows to the project's (see the module docstring)."""
    copy_tree(src, dst, skip_top=STACK_ONLY)
    workflows = os.path.join(src, ".github", "workflows")
    if os.path.isdir(workflows):
        for name in sorted(os.listdir(workflows)):
            out = os.path.join(target, ".github", "workflows", name)
            if os.path.exists(out):
                raise Refused(f"{label} and another part both have .github/workflows/{name}")
            shutil.copy2(os.path.join(workflows, name), out)
    actions = os.path.join(src, ".github", "actions")
    if os.path.isdir(actions):
        for name in sorted(os.listdir(actions)):
            out = os.path.join(target, ".github", "actions", name)
            if os.path.exists(out):
                raise Refused(f"{label} and another part both have .github/actions/{name}")
            copy_tree(os.path.join(actions, name), out)
            add_action_folder(name, target)
    if os.path.isfile(os.path.join(src, ".github", "dependabot.yml")):
        append_dependabot(os.path.join(src, ".github", "dependabot.yml"), target)
    checks = os.path.join(src, ".github", "required-checks")
    if os.path.isfile(checks):
        with open(os.path.join(target, ".github", "required-checks"), "a", encoding="utf-8") as f:
            f.write(read(checks))
    for fragment, dest in FRAGMENTS.items():
        if os.path.isfile(os.path.join(src, fragment)):
            merge_rows(os.path.join(src, fragment), target, dest)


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


def git_out(repo, *args):
    p = subprocess.run(["git", "-C", repo, *args], capture_output=True, text=True, check=False)
    return p.stdout.strip() if p.returncode == 0 else None


def existing_repo(path):
    """Checks an --into target: the top folder of a git repository with a clean work tree. Returns its current
    branch and the OWNER/NAME of its GitHub origin remote (None when there is none)."""
    if not os.path.isdir(path):
        raise Refused(f"--into {path}: no such folder")
    top = git_out(path, "rev-parse", "--show-toplevel")
    if top is None or os.path.realpath(top) != os.path.realpath(path):
        raise Refused(f"--into {path}: not the top folder of a git repository")
    if git_out(path, "status", "--porcelain") != "":
        raise Refused(f"--into {path}: the work tree has uncommitted changes; commit or stash them first")
    branch = git_out(path, "symbolic-ref", "--short", "HEAD")
    m = GITHUB_REMOTE.match(git_out(path, "remote", "get-url", "origin") or "")
    return branch, (m.group(1) if m else None)


def merge_gitignore(old, new):
    """The existing lines first, then the template's patterns (not its comments) that the file lacks."""
    have = {line.strip() for line in old.splitlines()}
    extra = [line for line in new.splitlines()
             if line.strip() and not line.startswith("#") and line.strip() not in have]
    if not extra:
        return old
    return old.rstrip("\n") + "\n\n# From the project templates\n" + "\n".join(extra) + "\n"


def has_license(folder):
    return any(n.upper().startswith(LICENSES) for n in os.listdir(folder))


def apply_into(generated, target):
    """Copies a generated tree into an existing repository by the --into rules. Refuses before writing anything if a
    path clashes. Returns one line per decision."""
    plan, clashes = [], []
    for folder, dirs, names in os.walk(generated):
        dirs.sort()
        for name in sorted(names):
            rel = os.path.relpath(os.path.join(folder, name), generated)
            dest = os.path.join(target, rel)
            parent = os.path.dirname(rel)
            while parent:
                if os.path.lexists(os.path.join(target, parent)) and not os.path.isdir(os.path.join(target, parent)):
                    clashes.append(parent)
                parent = os.path.dirname(parent)
            if not os.path.lexists(dest):
                plan.append((rel, "add"))
            elif rel == REPLACED:
                plan.append((rel, "replace"))
            elif rel == MERGED:
                plan.append((rel, "merge"))
            else:
                clashes.append(rel)
    if clashes:
        raise Refused("these paths are in the repository and the templates write them too; nothing was written:\n  "
                      + "\n  ".join(sorted(set(clashes))))
    decisions = []
    for rel, how in plan:
        src, dest = os.path.join(generated, rel), os.path.join(target, rel)
        if how == "merge":
            merged = merge_gitignore(read(dest), read(src))
            with open(dest, "w", encoding="utf-8") as f:
                f.write(merged)
            decisions.append(f"{rel}: merged (its lines kept, the template's missing lines appended)")
            continue
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        shutil.copy2(src, dest)
        if how == "replace":
            decisions.append(f"{rel}: replaced by the template's (the old one is in git history)")
    decisions.append(f"{sum(1 for _, how in plan if how == 'add')} files added")
    decisions += [f"{n}: kept" for n in sorted(os.listdir(target)) if n.upper().startswith(LICENSES)]
    return decisions


def make(args):
    into = args.into is not None
    target = os.path.abspath(args.into if into else args.target)
    if target == ROOT or target.startswith(ROOT + os.sep):
        raise Refused(f"{target} is inside the templates repository; pick a folder outside it")
    if not into and os.path.exists(target) and (not os.path.isdir(target) or os.listdir(target)):
        raise Refused(f"{args.target} exists and is not an empty folder; nothing was written (--into applies the"
                      " templates to an existing repository)")
    if not args.name.strip():
        raise Refused("--name is empty")
    slug = args.slug or slugify(args.name)
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", slug):
        raise Refused(f"slug {slug!r} must be lower case letters, digits and single dashes")
    cli_name = args.cli_name or slug.replace("-", "")
    if not re.fullmatch(r"[a-z][a-z0-9]*(?:-[a-z0-9]+)*", cli_name):
        raise Refused(f"--cli-name {cli_name!r} must start with a letter and hold lower case letters, digits and"
                      " single dashes")
    if args.repo is not None and not REPO.fullmatch(args.repo):
        raise Refused(f"--repo {args.repo!r} is not OWNER/NAME")
    parts = parse_parts(args.part)
    branch, remote = existing_repo(target) if into else (None, None)
    default_branch = args.default_branch or branch or "master"
    if not re.fullmatch(r"[A-Za-z0-9._/-]+", default_branch):
        raise Refused(f"default branch {default_branch!r} is not a plain branch name")
    repo = args.repo or remote or f"OWNER/{slug}"

    out = tempfile.mkdtemp(prefix="new-project-") if into else target
    try:
        os.makedirs(out, exist_ok=True)
        copy_tree(os.path.join(ROOT, "common"), out)
        for kind, stack in parts.items():
            if os.path.isdir(os.path.join(ROOT, kind, SHARED)):
                copy_part(kind, SHARED, out)
            copy_part(kind, stack, out)
        for name in combinations(parts):
            add_folder(os.path.join(ROOT, "combined", name), out, out, f"combined/{name}")

        rows = [f"| `{k}/` | {TITLES[k]}: {display_name(k, s)} |" for k, s in parts.items()]
        stack_rows = [f"| {TITLES[k]} | {display_name(k, s)} (`{k}/{s}`) | `{k}/` |" for k, s in parts.items()]
        check_rows = [f"| `{k}/` | `{CHECKS[k]}` |" for k in parts]
        values = {
            "PROJECT_NAME": args.name.strip(),
            "PROJECT_SLUG": slug,
            "PROJECT_DESCRIPTION": args.description.strip(),
            "DEFAULT_BRANCH": default_branch,
            "MERGE": args.merge,
            "REPO": repo,
            "CLI_NAME": cli_name,
            "DATE": args.date or datetime.date.today().isoformat(),
            "PARTS_LIST": ", ".join(f"{k}/{s}" for k, s in parts.items()) or "no parts yet",
            "PARTS_TABLE": "\n".join(stack_rows) or "| — | — | — |",
            "PARTS_CHECKS": "\n".join(check_rows) or "| — | No parts yet |",
        }
        # The README's layout table lists the parts' folders before the common ones; with no parts the row goes.
        readme = os.path.join(out, "README.md")
        text = read(readme)
        with open(readme, "w", encoding="utf-8") as f:
            f.write(text.replace("{{PARTS_TABLE}}\n", "".join(r + "\n" for r in rows)))
        left = fill(out, values)
        if left:
            raise Refused("placeholders left unfilled (a template bug):\n  " + "\n  ".join(left))
        decisions = apply_into(out, target) if into else []
    finally:
        if into:
            shutil.rmtree(out, ignore_errors=True)

    if args.git:
        if not into:
            subprocess.run(["git", "init", "-q", "-b", default_branch, target], check=True)
        subprocess.run(["git", "-C", target, "config", "core.hooksPath", ".githooks"], check=True)
    return target, parts, decisions, values


def next_steps(args, target, values):
    branch, steps = values["DEFAULT_BRANCH"], []
    if args.into:
        if not args.git:
            steps.append("git config core.hooksPath .githooks")
        steps.append("review the change (git status, git diff), commit it on a branch and open a pull request")
    elif not args.git:
        steps.append(f"git init -b {branch} && git config core.hooksPath .githooks")
    if values["REPO"].startswith("OWNER/"):
        steps.append("no --repo given: replace OWNER in install URLs and Go module paths, or generate again with"
                     " --repo OWNER/NAME")
    if not has_license(target):
        steps.append("add a LICENSE: the templates choose none")
    steps.append("a developer copies scripts/agent-settings.json into the coding agent's own project settings (it"
                 " isn't committed there), if the agent runs pre-tool hooks")
    steps.append(f"push to GitHub, then a developer (never an agent) runs scripts/protect_branch.py to protect"
                 f" {branch}")
    steps.append("fill in product/mission.md, product/user-stories.md and Phase 1 of product/roadmap.md")
    return steps


def main(argv):
    p = argparse.ArgumentParser(prog="new-project.sh", description=__doc__.split("\n")[0])
    p.add_argument("--name", required=True)
    p.add_argument("--slug")
    p.add_argument("--description", default="<One sentence: what it is and for whom.>")
    p.add_argument("--default-branch")
    p.add_argument("--merge", choices=("agent", "person"), default="agent")
    p.add_argument("--repo", metavar="OWNER/NAME")
    p.add_argument("--cli-name")
    p.add_argument("--part", action="append", default=[], metavar="TYPE/STACK")
    p.add_argument("--git", action="store_true")
    p.add_argument("--into", metavar="EXISTING")
    p.add_argument("--date", help=argparse.SUPPRESS)
    p.add_argument("target", nargs="?")
    args = p.parse_args(argv[1:])
    if (args.target is None) == (args.into is None):
        p.error("give either a TARGET folder or --into EXISTING")
    try:
        target, parts, decisions, values = make(args)
    except Refused as e:
        print(f"new-project: {e}", file=sys.stderr)
        return 1
    print(f"new-project: wrote {target}" + (" (an existing repository)" if args.into else ""))
    for kind, stack in parts.items():
        print(f"  {kind}/  from {kind}/{stack}")
    for line in decisions:
        print(f"  {line}")
    print(f"  default branch {values['DEFAULT_BRANCH']}, repository {values['REPO']}"
          + (f", CLI command {values['CLI_NAME']}" if "cli" in parts else ""))
    print("Next:")
    for step in next_steps(args, target, values):
        print(f"  {step}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
