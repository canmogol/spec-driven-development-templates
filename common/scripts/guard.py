#!/usr/bin/env python3
"""Project guard rules, checked by tools instead of by reviewers.

| Rule | Where it runs |
| --- | --- |
| No commit on a protected branch (a new repository's first commit may land) | `pre-commit` hook, `agent-hook` |
| No push to a protected branch, no force push, no `--no-verify`, no `--admin` merge | `pre-push` hook, `agent-hook` |
| No attribution lines in commit messages and PRs | `commit-msg`, `pre-push`, `agent-hook`, CI |
| Every manifest has its lockfile and fixed versions | `pre-commit` git hook (through check_lockfiles.py), CI |
| Git hooks stay on (`core.hooksPath` stays `.githooks`) | `agent-hook` |
| Branch protection is set by a developer: no `protect_branch.py` (but `--dry-run`, `--verify`) | `agent-hook` |
| No `gh pr merge` when `AGENTS.md` says `merge: person` | `agent-hook` |
| A code PR records an independent review with every finding answered (`docs/review.md`) | CI (`check-review`) |

Protected branches: `$GUARD_PROTECTED` (space-separated), else `git config --get-all guard.protected`, else main
and master. Attribution: a `Co-Authored-By:` trailer (unless listed in `.guard/co-authors`, one `Name <email>` per
line), a line that starts with "Generated with/by/using", "...-assisted" phrases, a robot emoji, and every regular
expression in `.guard/attribution-patterns` (one per line, `#` for comments).

Usage:
  guard.py commit-msg FILE         git commit-msg hook
  guard.py pre-commit              git pre-commit hook
  guard.py pre-push REMOTE [URL]   git pre-push hook (reads git's ref lines on stdin)
  guard.py agent-hook              a coding agent's pre-tool hook: JSON on stdin, exit 2 blocks the command
  guard.py check-commits BASE HEAD CI: the messages of the commits in BASE..HEAD
  guard.py check-text FILE|-       CI: a PR title and body, or any text
  guard.py check-review BASE HEAD FILE|-
                                   CI: a PR body's `## Review` record, for the PR's commits BASE..HEAD

check-review reads the PR's diff from the merge base to HEAD, renames as a deletion and an addition. Docs are regular,
non-executable `*.md` files and files under `docs/`, but never `AGENTS.md` or `CLAUDE.md` (agents and the guard read
them). A PR that changes docs only passes. Any other PR needs, in its `## Review` section (to the next `#` or `##`
heading; `###` sub-headings stay in; HTML comments, an unclosed one too, and fenced code blocks left out):

| What | Rule |
| --- | --- |
| `Reviewed at <sha>, depth <deep|normal>` | At least one; each names one commit of BASE..HEAD, a known depth |
| The newest of them (nearest HEAD) | No code changed between it and HEAD: the review covers the head's code |
| A findings table (`ID`, `Severity`, `Problem` or `Finding` in the header) | Has a `Status` column; none not done |

Not done: empty, `open`, `todo`, `TBD`, `pending`, `-`, `?`, `n/a` and the like (`NOT_DONE`), after code ticks,
emphasis, surrounding punctuation and case are removed.

Table rows may leave out the outer pipes; `\\|` is a pipe inside a cell. Exit 1 names each problem; 2 when the range
can't be read.
"""
import json
import os
import re
import shlex
import string
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ZERO = "0" * 40
CO_AUTHOR = re.compile(r"^\s*co-authored-by\s*:\s*(.*)$", re.IGNORECASE)
ATTRIBUTION = [
    re.compile(r"^\W*generated (with|by|using)\b", re.IGNORECASE),
    re.compile(r"\b(ai|llm|assistant|bot)[- ](generated|assisted|authored|written)\b", re.IGNORECASE),
    re.compile(r"\b(written|created|authored|made|co-written) (with|by|using) (an? )?"
               r"(ai|llm|(ai |coding )?assistant|coding agent)\b", re.IGNORECASE),
    re.compile("\U0001F916"),
]
SEPARATORS = {"&&", "||", ";", "|", "&", "(", ")", ";;", "|&", "\n"}
GIT_VALUE_OPTIONS = {"-C", "-c", "--git-dir", "--work-tree", "--namespace", "--config-env", "--exec-path"}
HEREDOC = re.compile(r"(?<!<)<<-?(?!<)\s*(['\"]?)([A-Za-z_][A-Za-z0-9_]*)\1")
PUSH_VALUE_OPTIONS = {"--repo", "-o", "--push-option", "--receive-pack", "--exec"}
MERGE_SETTING = re.compile(r"^merge:\s*(agent|person)\s*$", re.MULTILINE)
API_WRITE_OPTIONS = {"-f", "-F", "--field", "--raw-field", "--input"}
REVIEWED = re.compile(r"^\W*Reviewed at\b(.*)$", re.IGNORECASE)
REVIEWED_LINE = re.compile(r"^\s*`?([0-9a-fA-F]{7,40})`?\s*,\s*depth\s+`?([A-Za-z-]+)`?\W*$")
DEPTHS = ("deep", "normal")
NOT_DOCS = {"AGENTS.md", "CLAUDE.md"}
COMMENT_OR_CODE = re.compile(r"(`+)[^`\n]*?\1|<!--.*?(?:-->|\Z)", re.DOTALL)
FINDING_COLUMNS = {"id", "severity", "problem", "finding"}
NOT_DONE = {"open", "todo", "to do", "tbd", "pending", "wip", "n/a", "na", "none", "unfixed", "not fixed",
            "not done", "later"}


def git_out(cwd, *args):
    p = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, check=False)
    return p.stdout.strip() if p.returncode == 0 else None


def top(cwd):
    return git_out(cwd, "rev-parse", "--show-toplevel") or cwd


def protected(cwd):
    env = os.environ.get("GUARD_PROTECTED", "").split()
    if env:
        return set(env)
    configured = git_out(cwd, "config", "--get-all", "guard.protected")
    return set(configured.split()) if configured else {"main", "master"}


def branch(cwd):
    return git_out(cwd, "symbolic-ref", "--short", "-q", "HEAD")


def guarded_branch(cwd):
    """The current branch if it is protected and already has commits; the root commit of a new repository may land."""
    b = branch(cwd)
    if b in protected(cwd) and git_out(cwd, "rev-parse", "-q", "--verify", "HEAD") is not None:
        return b
    return None


def lines_of(path):
    try:
        with open(path, encoding="utf-8") as f:
            return [s.strip() for s in f if s.strip() and not s.lstrip().startswith("#")]
    except OSError:
        return []


def attribution(text, root):
    """The lines of text that credit the work to a tool."""
    allowed = {s.lower() for s in lines_of(os.path.join(root, ".guard", "co-authors"))}
    extra = [re.compile(p, re.IGNORECASE) for p in lines_of(os.path.join(root, ".guard", "attribution-patterns"))]
    found = []
    for line in text.splitlines():
        m = CO_AUTHOR.match(line)
        listed = m is not None and m.group(1).strip().lower() in allowed
        if (m and not listed) or any(p.search(line) for p in ATTRIBUTION + extra):
            found.append(line.strip())
    return found


def strip_comments(text):
    return "\n".join(s for s in text.splitlines() if not s.startswith("#"))


# --- git hooks ---------------------------------------------------------------------------------------------------

def commit_msg(path):
    with open(path, encoding="utf-8") as f:
        found = attribution(strip_comments(f.read()), top(os.getcwd()))
    for line in found:
        print(f"guard: attribution line in the commit message: {line}", file=sys.stderr)
    return 1 if found else 0


def pre_commit():
    cwd = os.getcwd()
    b = guarded_branch(cwd)
    if b:
        print(f"guard: no commits on {b}; make a branch (NNN-<slug>) and open a pull request", file=sys.stderr)
        return 1
    script = os.path.join(HERE, "check_lockfiles.py")
    p = subprocess.run([sys.executable, "-I", script, top(cwd)], capture_output=True, text=True, check=False)
    if p.returncode:
        sys.stderr.write(p.stdout + p.stderr)
    return p.returncode


def pre_push(remote, stdin):
    cwd = os.getcwd()
    names = protected(cwd)
    root = top(cwd)
    problems = []
    for line in stdin.splitlines():
        parts = line.split()
        if len(parts) != 4:
            continue
        _, local_sha, remote_ref, remote_sha = parts
        target = remote_ref.removeprefix("refs/heads/")
        if target in names and (remote_sha != ZERO or local_sha == ZERO):
            # Creating the default branch on a new remote is the one push it may take.
            problems.append(f"no pushes to {target}; open a pull request")
            continue
        if local_sha == ZERO:
            continue
        if remote_sha != ZERO:
            if git_out(cwd, "cat-file", "-e", remote_sha + "^{commit}") is None:
                problems.append(f"{target} on {remote} has commits you don't have; fetch and merge, don't force")
                continue
            if git_out(cwd, "merge-base", "--is-ancestor", remote_sha, local_sha) is None:
                problems.append(f"pushing {target} would rewrite its history; merge instead of force-pushing")
                continue
            span = [f"{remote_sha}..{local_sha}"]
        else:
            span = [local_sha, "--not", f"--remotes={remote}"]
        log = git_out(cwd, "log", "--format=%h %s%n%b%x00", *span) or ""
        for entry in log.split("\x00"):
            for found in attribution(entry, root):
                problems.append(f"commit {entry.split()[0] if entry.split() else '?'} has an attribution line: {found}")
    for p in problems:
        print(f"guard: {p}", file=sys.stderr)
    return 1 if problems else 0


# --- agent hook ----------------------------------------------------------------------------------------------------

def split_heredocs(command):
    """The command without its here-document bodies, and the bodies."""
    out, body, waiting = [], [], []
    for line in command.split("\n"):
        if waiting:
            if line.strip() == waiting[0]:
                waiting.pop(0)
            else:
                body.append(line)
            continue
        out.append(line)
        waiting += [m.group(2) for m in HEREDOC.finditer(line)]
    return "\n".join(out), "\n".join(body)


def segments(command):
    """The simple commands in a shell command line, as token lists. Raises ValueError on unbalanced quotes."""
    lexer = shlex.shlex(command.replace("\n", " ; "), posix=True, punctuation_chars=True)
    lexer.whitespace_split = True
    lexer.commenters = ""
    out, cur = [], []
    for tok in lexer:
        if tok in SEPARATORS:
            if cur:
                out.append(cur)
            cur = []
        else:
            cur.append(tok)
    if cur:
        out.append(cur)
    return out


def option_values(args, short, long):
    """Values of an option given as `-x V`, `-xV`, `--long V` or `--long=V` (a short option may end a cluster)."""
    values = []
    for i, a in enumerate(args):
        nxt = args[i + 1] if i + 1 < len(args) else None
        if a == long or (short and a == short):
            if nxt is not None:
                values.append(nxt)
        elif a.startswith(long + "="):
            values.append(a[len(long) + 1:])
        elif short and re.fullmatch(r"-[a-zA-Z]+", a) and short[1] in a:
            at = a.index(short[1])
            if at == len(a) - 1:
                if nxt is not None:
                    values.append(nxt)
            else:
                values.append(a[at + 1:])
    return values


def has_flag(args, short, long):
    for a in args:
        if a == long or (short and a == short):
            return True
        if short and re.fullmatch(r"-[a-zA-Z]+", a) and short[1] in a.split("m")[0]:
            return True
    return False


def file_text(cwd, path):
    if path == "-":
        return ""
    try:
        with open(os.path.join(cwd, path), encoding="utf-8") as f:
            return f.read()
    except OSError:
        return ""


def check_git(args, cwd, problems):
    i = 0
    while i < len(args) and args[i].startswith("-"):
        if args[i] in GIT_VALUE_OPTIONS and i + 1 < len(args):
            if args[i] == "-C":
                cwd = os.path.join(cwd, os.path.expanduser(args[i + 1]))
            if args[i] == "-c" and args[i + 1].lower().startswith("core.hookspath"):
                problems.append("no -c core.hooksPath: the git hooks are the guard")
            i += 2
        else:
            i += 1
    if i >= len(args):
        return False
    sub, rest = args[i], args[i + 1:]
    names = protected(cwd)
    root = top(cwd)
    if sub == "commit":
        b = guarded_branch(cwd)
        if b:
            problems.append(f"no commits on {b}; make a branch (NNN-<slug>) first")
        if has_flag(rest, "-n", "--no-verify"):
            problems.append("no --no-verify: the git hooks are the guard")
        text = "\n".join(option_values(rest, "-m", "--message"))
        text += "\n" + "\n".join(file_text(cwd, f) for f in option_values(rest, "-F", "--file"))
        text += "\n" + "\n".join(option_values(rest, "", "--trailer"))
        for line in attribution(text, root):
            problems.append(f"attribution line in the commit message: {line}")
        return True
    if sub == "push":
        check_push(rest, cwd, names, problems)
    elif sub == "config":
        keys = [a.lower() for a in rest]
        if "core.hookspath" in keys:
            at = keys.index("core.hookspath")
            value = rest[at + 1] if at + 1 < len(rest) else None
            if any(a.startswith("--unset") for a in rest) or value not in (None, ".githooks"):
                problems.append("core.hooksPath stays .githooks: the git hooks are the guard")
    return False


def check_push(rest, cwd, names, problems):
    for a in rest:
        forced = a in ("--force", "--mirror", "--force-if-includes") or a.startswith("--force-with-lease")
        if forced or (re.fullmatch(r"-[a-zA-Z]+", a) and "f" in a):
            problems.append(f"no force push ({a}); merge instead")
        elif a == "--no-verify":
            problems.append("no --no-verify: the git hooks are the guard")
        elif a in ("--all", "--branches"):
            problems.append(f"no {a}: it pushes the protected branches too")
    positional, skip = [], False
    for a in rest:
        if skip:
            skip = False
        elif a in PUSH_VALUE_OPTIONS:
            skip = True
        elif not a.startswith("-"):
            positional.append(a)
    current = branch(cwd)
    if len(positional) < 2:
        if current in names:
            problems.append(f"no pushes to {current}; push a branch and open a pull request")
        return
    for spec in positional[1:]:
        if spec.startswith("+"):
            problems.append(f"no force push ({spec}); merge instead")
            spec = spec[1:]
        src, _, dst = spec.partition(":")
        dst = dst or src
        if dst == "HEAD":
            dst = current or "HEAD"
        dst = dst.removeprefix("refs/heads/")
        if dst in names:
            problems.append(f"no pushes to {dst}; open a pull request")


def merge_setting(cwd):
    """`agent` or `person`, from the `merge:` line of the project's AGENTS.md; `agent` when there is none."""
    m = MERGE_SETTING.search(file_text(top(cwd), "AGENTS.md"))
    return m.group(1) if m else "agent"


def check_gh_api(rest, problems):
    if not any("/protection" in a or "rulesets" in a for a in rest if not a.startswith("-")):
        return
    methods = [m.upper() for m in option_values(rest, "-X", "--method")]
    writes = any(a in API_WRITE_OPTIONS or a.split("=")[0] in API_WRITE_OPTIONS for a in rest)
    if writes or any(m != "GET" for m in methods):
        problems.append("branch protection is changed by a developer, not an agent: ask them to run "
                        "scripts/protect_branch.py")


def check_gh(args, cwd, problems):
    if args and args[0] == "api":
        check_gh_api(args[1:], problems)
        return False
    if len(args) < 2 or args[0] != "pr":
        return False
    sub, rest = args[1], args[2:]
    if sub == "merge" and "--admin" in rest:
        problems.append("no --admin merge: every check must pass")
    if sub == "merge" and merge_setting(cwd) == "person":
        problems.append("AGENTS.md says merge: person; say the PR is ready and leave the merge to a person")
    if sub in ("create", "edit", "comment", "review"):
        text = "\n".join(option_values(rest, "-t", "--title") + option_values(rest, "-b", "--body"))
        text += "\n" + "\n".join(file_text(cwd, f) for f in option_values(rest, "-F", "--body-file"))
        for line in attribution(text, top(cwd)):
            problems.append(f"attribution line in the pull request: {line}")
        return True
    return False


def agent_hook(stdin):
    try:
        data = json.loads(stdin or "{}")
    except json.JSONDecodeError:
        return 0
    command = (data.get("tool_input") or {}).get("command")
    if data.get("tool_name") != "Bash" or not isinstance(command, str):
        return 0
    cwd = data.get("cwd") or os.getcwd()
    problems, wrote = [], False
    line_part, _ = split_heredocs(command)
    try:
        parts = segments(line_part)
    except ValueError:
        if re.search(r"\b(git|gh)\b", command):
            print("guard: can't read this command's quoting; write it more simply", file=sys.stderr)
            return 2
        return 0
    for seg in parts:
        if seg[0] == "cd" and len(seg) == 2:
            cwd = os.path.join(cwd, os.path.expanduser(seg[1]))
            continue
        for i, tok in enumerate(seg):
            name = os.path.basename(tok)
            if name == "git":
                wrote |= check_git(seg[i + 1:], cwd, problems)
            elif name == "gh":
                wrote |= check_gh(seg[i + 1:], cwd, problems)
            elif name == "protect_branch.py" and not {"--dry-run", "--verify"} & set(seg[i + 1:]):
                problems.append("scripts/protect_branch.py is run by a developer, not an agent; --dry-run shows "
                                "what it would do, --verify what is missing")
    if wrote:
        # Multi-line -m values and here-documents: check every line of the command as written.
        problems += [f"attribution line in the command: {line}" for line in attribution(command, top(cwd))]
    for p in dict.fromkeys(problems):
        print(f"guard: {p}", file=sys.stderr)
    return 2 if problems else 0


# --- CI ------------------------------------------------------------------------------------------------------------

def check_commits(base, head):
    cwd = os.getcwd()
    log = git_out(cwd, "log", "--format=%h%x1f%B%x00", f"{base}..{head}")
    if log is None:
        print(f"guard: can't read {base}..{head}; fetch the full history", file=sys.stderr)
        return 2
    bad = 0
    for entry in log.split("\x00"):
        sha, _, body = entry.strip().partition("\x1f")
        for line in attribution(body, top(cwd)):
            print(f"{sha}: attribution line: {line}")
            bad += 1
    return 1 if bad else 0


def check_text(path):
    text = sys.stdin.read() if path == "-" else file_text(os.getcwd(), path)
    found = attribution(text, top(os.getcwd()))
    for line in found:
        print(f"attribution line: {line}")
    return 1 if found else 0


def is_docs(mode, path):
    """Docs: a regular, non-executable file that is `*.md`, under `docs/` or `CHANGELOG.md`, and isn't one an agent or
    a guard reads for instructions or settings (`AGENTS.md`, `CLAUDE.md`, anywhere)."""
    if mode != "100644" or os.path.basename(path) in NOT_DOCS:
        return False
    return path.endswith(".md") or path.startswith("docs/")


def changed_code(cwd, a, b):
    """The files in the diff a..b that aren't docs; None when git can't read it. Renames count as a deletion and an
    addition, so a deleted code file counts; a file counts when either side of it isn't docs."""
    raw = git_out(cwd, "diff", "--raw", "--no-renames", "-z", a, b)
    if raw is None:
        return None
    fields, code = raw.split("\0"), []
    for i in range(0, len(fields) - 1, 2):
        meta, path = fields[i].split(), fields[i + 1]
        if len(meta) < 2:
            continue
        old, new = meta[0].lstrip(":"), meta[1]
        sides = [m for m in (old, new) if m != "000000"]
        if not all(is_docs(m, path) for m in sides):
            code.append(path)
    return code


def body_lines(body):
    """The body's lines without HTML comments (an unclosed one runs to the end) and fenced code blocks."""
    out, fence = [], None
    # A comment runs to its `-->` or the end; `<!--` inside an inline code span opens none.
    text = COMMENT_OR_CODE.sub(lambda m: "" if m.group(0).startswith("<!--") else m.group(0), body)
    for line in text.splitlines():
        m = re.match(r"\s*(```+|~~~+)", line)
        if fence:
            if m and m.group(1)[0] == fence[0] and len(m.group(1)) >= len(fence):
                fence = None
        elif m:
            fence = m.group(1)
        else:
            out.append(line)
    return out


def review_section(body):
    """The lines of the body's `## Review` section (to the next `#` or `##` heading; `###` sub-headings stay in);
    None when it has none."""
    lines = body_lines(body)
    for i, line in enumerate(lines):
        if re.fullmatch(r"##\s+Review\s*#*\s*", line.strip()):
            rest = lines[i + 1:]
            end = next((j for j, s in enumerate(rest) if re.match(r"#{1,2}\s", s.strip())), len(rest))
            return rest[:end]
    return None


def cells_of(line):
    """A table row's cells: split on `|` but not on `\\|`, leading and trailing pipes optional."""
    s = line.strip()
    s = s[1:] if s.startswith("|") else s
    s = s[:-1] if s.endswith("|") and not s.endswith("\\|") else s
    return [c.strip().replace("\\|", "|") for c in re.split(r"(?<!\\)\|", s)]


def is_separator(line):
    return "-" in line and bool(re.fullmatch(r"\|?\s*:?-+:?\s*(\|\s*:?-+:?\s*)*\|?", line.strip()))


def tables(lines):
    """(header cells in lower case, [row cells]) for each Markdown table: a row with a `|`, then a separator row."""
    i = 0
    while i < len(lines) - 1:
        if re.search(r"(?<!\\)\|", lines[i]) and is_separator(lines[i + 1]):
            header, rows, i = [c.lower() for c in cells_of(lines[i])], [], i + 2
            while i < len(lines) and lines[i].strip() and re.search(r"(?<!\\)\|", lines[i]):
                rows.append(cells_of(lines[i]))
                i += 1
            yield header, rows
        else:
            i += 1


def status_word(cell):
    """A Status cell without code ticks, emphasis, surrounding punctuation and case."""
    s = re.sub(r"[`*_]", "", cell).strip().lower()
    return s.strip(string.punctuation + " \u2013\u2014")


def records(lines, commits):
    """([(index in commits, sha, depth)] of the readable `Reviewed at` lines, [problems])."""
    found, problems = [], []
    for line in lines:
        m = REVIEWED.match(line)
        if not m:
            continue
        r = REVIEWED_LINE.match(m.group(1))
        if not r:
            problems.append(f"can't read {line.strip()!r}: write `Reviewed at <sha>, depth <deep|normal>`")
            continue
        sha, depth = r.group(1).lower(), r.group(2).lower()
        matches = [i for i, c in enumerate(commits) if c.startswith(sha)]
        if len(matches) != 1:
            problems.append(f"{sha} is not a commit of this pull request" if not matches else
                            f"{sha} names more than one commit of this pull request; give more of the sha")
        if depth == "none":
            problems.append("depth none is for docs-only pull requests; this one changes code: deep or normal")
        elif depth not in DEPTHS:
            problems.append(f"unknown depth {depth!r}: deep or normal (docs/review.md, Depth)")
        if len(matches) == 1:
            found.append((matches[0], commits[matches[0]], depth))
    return found, problems


def finding_problems(lines):
    problems = []
    for header, rows in tables(lines):
        if not FINDING_COLUMNS & set(header):
            continue
        if "status" not in header:
            problems.append(f"a findings table ({' | '.join(header)}) has no Status column")
            continue
        at = header.index("status")
        for cells in rows:
            name = cells[0] or "a finding"
            word = status_word(cells[at]) if at < len(cells) else ""
            first = word.split()[0].strip(string.punctuation) if word.split() else ""
            if not word:
                problems.append(f"finding {name} has no status: `fixed in <sha>` or why it stands")
            elif word in NOT_DONE or first in NOT_DONE:
                problems.append(f"finding {name} is {word}: fix it (`fixed in <sha>`) or answer why it stands")
    return problems


def check_review(base, head, path):
    cwd = os.getcwd()
    merge_base = git_out(cwd, "merge-base", base, head)
    log = git_out(cwd, "rev-list", f"{base}..{head}")
    code = changed_code(cwd, merge_base, head) if merge_base else None
    if code is None or log is None:
        print(f"guard: can't read {base}..{head}; fetch the full history", file=sys.stderr)
        return 2
    if not code:
        print("check-review: docs only; no review needed")
        return 0
    body = sys.stdin.read() if path == "-" else file_text(cwd, path)
    lines = review_section(body)
    if lines is None:
        problems = ["no `## Review` section in the pull request's description (docs/review.md)"]
    else:
        found, problems = records(lines, log.split())
        if not found and not problems:
            problems.append("no `Reviewed at <sha>, depth <deep|normal>` line in `## Review` (docs/review.md)")
        if found:
            # rev-list lists the newest commit first: the newest review is the one nearest the head.
            newest = min(found)[1]
            after = changed_code(cwd, newest, head) or []
            if after:
                problems.append(f"code changed after the review at {newest[:7]}: {', '.join(after[:5])}; review it "
                                "again at the head and add a `Reviewed at` line for it")
        problems += finding_problems(lines)
    for p in problems:
        print(f"check-review: {p}")
    if problems:
        print(f"check-review: {len(code)} files outside the docs changed (first: {code[0]}); edit the description "
              "to rerun this check")
        return 1
    print("check-review: reviewed at the head's code, every finding answered")
    return 0


def main(argv):
    if len(argv) < 2:
        print(__doc__, file=sys.stderr)
        return 2
    cmd, args = argv[1], argv[2:]
    if cmd == "commit-msg" and len(args) == 1:
        return commit_msg(args[0])
    if cmd == "pre-commit":
        return pre_commit()
    if cmd == "pre-push" and args:
        return pre_push(args[0], sys.stdin.read())
    if cmd == "agent-hook":
        return agent_hook(sys.stdin.read())
    if cmd == "check-commits" and len(args) == 2:
        return check_commits(*args)
    if cmd == "check-text" and len(args) == 1:
        return check_text(args[0])
    if cmd == "check-review" and len(args) == 3:
        return check_review(*args)
    print(__doc__, file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
