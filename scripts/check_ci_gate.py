#!/usr/bin/env python3
"""The `ci` job of this repository's CI: one check that passes only when every other job passed (D-032).

Branch protection requires `ci` alone (`.github/required-checks`), so a job added to the workflow counts only once
`ci` needs it. Two commands:

- `lint [WORKFLOW]` fails when WORKFLOW (default `.github/workflows/ci.yml`) has no `ci` job, when `ci` lacks
  `if: always()`, when a job is missing from `ci`'s `needs:` (or `needs:` names no job), or when a job in `MAY_SKIP`
  is not needed or has no `if:` of its own.
- `results` runs inside the `ci` job: it reads `NEEDS` (`${{ toJSON(needs) }}`) and `MAY_SKIP` from the environment,
  prints each job's result and fails unless each is `success`; `skipped` passes only for a job in `MAY_SKIP`.

`MAY_SKIP` is the `ci` job's own `env:` entry: job ids, separated by spaces or commas, that are skipped by design
(their `if:` is false on some events). Any other `skipped`, and every `failure` or `cancelled`, fails the gate.

The workflow is read line by line (standard library only): job ids two spaces in under `jobs:`, job keys four.

Usage: python3 -I scripts/check_ci_gate.py lint [WORKFLOW] | results
"""
import json
import os
import re
import sys

GATE = "ci"
JOB = re.compile(r"^  ([A-Za-z0-9_-]+):\s*(?:#.*)?$")
KEY = re.compile(r"^    ([A-Za-z0-9_-]+):\s*(.*?)\s*$")
ITEM = re.compile(r"^\s+-\s*(\S+?)\s*$")
MAY_SKIP = re.compile(r"^\s+MAY_SKIP:\s*(.*?)\s*$")
ALWAYS = re.compile(r"^(?:\$\{\{\s*always\(\)\s*\}\}|always\(\))$")


def names(text):
    return [n for n in re.split(r"[\s,]+", text.strip().strip("[]'\"")) if n]


def jobs(text):
    """Job id -> {"lines": the job's lines, "keys": its own keys and their inline values}, in file order."""
    found, in_jobs, job = {}, False, None
    for line in text.splitlines():
        if re.match(r"^\S", line) and not line.startswith("#"):
            in_jobs, job = line.split("#")[0].rstrip() == "jobs:", None
            continue
        if not in_jobs:
            continue
        m = JOB.match(line)
        if m:
            job = found.setdefault(m.group(1), {"lines": [], "keys": {}})
            continue
        if job is None:
            continue
        job["lines"].append(line)
        m = KEY.match(line)
        if m:
            job["keys"][m.group(1)] = m.group(2)
    return found


def needs(job):
    """The ids in a job's `needs:`, inline (`[a, b]`, `a`) or as a block list."""
    if "needs" not in job["keys"]:
        return []
    inline = job["keys"]["needs"]
    if inline:
        return names(inline)
    out, inside = [], False
    for line in job["lines"]:
        if KEY.match(line):
            inside = line.strip().startswith("needs:")
            continue
        m = ITEM.match(line)
        if inside and m:
            out.append(m.group(1).strip("'\""))
    return out


def may_skip_of(job):
    for line in job["lines"]:
        m = MAY_SKIP.match(line)
        if m:
            return names(m.group(1))
    return []


def lint(text):
    found = jobs(text)
    if GATE not in found:
        return [f"no {GATE!r} job"]
    gate = found[GATE]
    problems = []
    if not ALWAYS.match(gate["keys"].get("if", "")):
        problems.append(f"{GATE!r} must run with 'if: always()', so a failed job fails it instead of skipping it")
    needed = needs(gate)
    problems += [f"{GATE!r} needs {n!r}, which is no job" for n in needed if n not in found]
    problems += [f"job {j!r} is missing from {GATE!r}'s needs" for j in found if j != GATE and j not in needed]
    for n in may_skip_of(gate):
        if n not in needed:
            problems.append(f"MAY_SKIP names {n!r}, which {GATE!r} doesn't need")
        elif "if" not in found[n]["keys"]:
            problems.append(f"MAY_SKIP names {n!r}, which has no 'if:' of its own, so it is never skipped by design")
    return problems


def results(needs_json, may_skip):
    """(lines to print, passed) for the `needs` context of the gate job."""
    try:
        context = json.loads(needs_json or "")
    except ValueError:
        return [f"NEEDS is not JSON: {needs_json!r}"], False
    if not isinstance(context, dict) or not context:
        return ["NEEDS names no jobs"], False
    lines, passed = [], True
    for job in sorted(context):
        result = (context[job] or {}).get("result") if isinstance(context[job], dict) else None
        ok = result == "success" or (result == "skipped" and job in may_skip)
        note = "" if ok else "  <- fails the gate"
        if result == "skipped" and ok:
            note = "  (skipped by design)"
        lines.append(f"{job}: {result}{note}")
        passed = passed and ok
    return lines, passed


def main(argv):
    if len(argv) >= 2 and argv[1] == "lint" and len(argv) <= 3:
        path = argv[2] if len(argv) == 3 else os.path.join(".github", "workflows", "ci.yml")
        try:
            with open(path, encoding="utf-8") as f:
                problems = lint(f.read())
        except OSError as e:
            print(f"check_ci_gate: can't read {path}: {e.strerror}", file=sys.stderr)
            return 2
        for p in problems:
            print(f"{path}: {p}")
        if problems:
            print(f"check_ci_gate: {len(problems)} problems", file=sys.stderr)
            return 1
        print(f"check_ci_gate: {GATE!r} needs every job of {path}")
        return 0
    if argv[1:] == ["results"]:
        lines, passed = results(os.environ.get("NEEDS", ""), names(os.environ.get("MAY_SKIP", "")))
        for line in lines:
            print(line)
        print("check_ci_gate: every job passed" if passed else "check_ci_gate: a job did not pass",
              file=sys.stdout if passed else sys.stderr)
        return 0 if passed else 1
    print(__doc__.strip().splitlines()[-1], file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
