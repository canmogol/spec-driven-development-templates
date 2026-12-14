#!/usr/bin/env python3
"""Reads a generated project's CodeQL job and prints its settings as GitHub step outputs.

The templates' CI `codeql` job runs each generated project's CodeQL analysis with these settings (and `upload:
never`), so a CodeQL job that a stack ships is proven to work, not only to lint. The job's steps must be ones the CI
knows; anything else is an error, so a new step in a stack's CodeQL job can't be skipped without notice.

| Step in the job | Output |
| --- | --- |
| `actions/checkout` | Nothing (the CI checks the project out itself) |
| `actions/setup-go` | `setup=go`, `go-version-file` |
| `./.github/actions/cli-setup` | `setup=cli`; a later `${{ steps.ID.outputs.NAME }}` is read from its action.yml |
| `github/codeql-action/init` | `languages`, `build-mode`, `source-root`, `queries`, `config` (multi-line) |
| A `run:` step | `build` (its command), when its `if:` is the build-mode test and the build mode is `manual` |
| `github/codeql-action/analyze` | `category` |

Usage: python3 -I scripts/codeql_job.py PROJECT WORKFLOW JOB >> "$GITHUB_OUTPUT"
"""
import os
import re
import sys

STEP = "      - "
EXPR = re.compile(r"^\$\{\{\s*steps\.([A-Za-z0-9_-]+)\.outputs\.([A-Za-z0-9_-]+)\s*\}\}$")
MANUAL = re.compile(r"^steps\.([A-Za-z0-9_-]+)\.outputs\.codeql-build-mode\s*==\s*'manual'$")
DELIMITER = "CODEQL_JOB_EOF"


class Refused(Exception):
    pass


def job_lines(text, job):
    lines, inside, in_jobs = [], False, False
    for line in text.splitlines():
        if re.match(r"^\S", line):
            in_jobs, inside = line.rstrip() == "jobs:", False
            continue
        if in_jobs and re.match(r"^  \S", line):
            inside = line.rstrip() == f"  {job}:"
            continue
        if inside:
            lines.append(line)
    if not lines:
        raise Refused(f"no job {job!r}")
    return lines


def scalar(value):
    """A plain or quoted YAML scalar; a trailing `# comment` of a plain one is dropped."""
    value = value.strip()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
        return value[1:-1]
    return re.sub(r"\s+#.*$", "", value)


def steps(lines):
    """Each step as a dict of its keys; `with:` as a dict, a `|` block as its text."""
    found, current = [], None
    for line in lines:
        if line.startswith(STEP):
            current = []
            found.append(current)
            line = "        " + line[len(STEP):]
        if current is not None:
            current.append(line)
    return [parse_step(s) for s in found]


def parse_step(lines):
    step, key, block, block_target, indent = {}, None, None, None, 0

    def close():
        target, name = block_target
        target[name] = "\n".join(block).strip("\n") + "\n"

    for line in lines:
        if not line.strip() or line.strip().startswith("#"):
            if block is not None:
                block.append("")
            continue
        depth = len(line) - len(line.lstrip())
        if block is not None and depth > indent:
            block.append(line[indent + 2:])
            continue
        if block is not None:
            close()
            block = None
        m = re.match(r"^(\s*)([A-Za-z0-9_-]+):\s*(.*)$", line)
        if not m:
            raise Refused(f"can't read step line {line.strip()!r}")
        depth, name, value = len(m.group(1)), m.group(2), m.group(3)
        target = step if depth == 8 else step.setdefault(key, {}) if depth == 10 and key else None
        if target is None:
            raise Refused(f"can't read step line {line.strip()!r}")
        if depth == 8:
            key = name
        if value in ("|", "|-", ">"):
            block, block_target, indent = [], (target, name), depth
        elif value == "" and depth == 8:
            step[name] = {}
        else:
            target[name] = scalar(value)
    if block is not None:
        close()
    return step


def action_outputs(project, uses):
    path = os.path.join(project, uses, "action.yml")
    with open(path, encoding="utf-8") as f:
        text = f.read()
    section = re.search(r"^outputs:\n(.*?)(?=^\S|\Z)", text, re.MULTILINE | re.DOTALL)
    found = {}
    for m in re.finditer(r"^  ([A-Za-z0-9_-]+):\n(?:    (?!value:).*\n)*    value:\s*(.+)$",
                         section.group(1) if section else "", re.MULTILINE):
        found[m.group(1)] = scalar(m.group(2))
    return found


def settings(project, workflow, job):
    with open(os.path.join(project, ".github", "workflows", workflow), encoding="utf-8") as f:
        text = f.read()
    out = {"setup": "none", "source-root": "", "queries": "", "config": "", "build": "", "category": ""}
    ids, init = {}, None
    for step in steps(job_lines(text, job)):
        uses, ref = step.get("uses", "").partition("@")[::2]
        resolved = {k: resolve(v, ids) for k, v in step.get("with", {}).items()}
        if uses == "actions/checkout":
            continue
        if uses == "actions/setup-go":
            out["setup"], out["go-version-file"] = "go", resolved.get("go-version-file", "")
        elif uses.startswith("./"):
            if uses != "./.github/actions/cli-setup":
                raise Refused(f"unknown local action {uses}")
            out["setup"] = "cli"
            ids[step.get("id", "")] = action_outputs(project, uses)
        elif uses == "github/codeql-action/init":
            init = resolved
            out["init-ref"] = ref
            for key in ("languages", "build-mode", "source-root", "queries", "config"):
                out[key] = resolved.get(key, out.get(key, ""))
        elif uses == "github/codeql-action/analyze":
            out["category"] = resolved.get("category", "")
            out["analyze-ref"] = ref
        elif "run" in step and not uses:
            m = MANUAL.match(step.get("if", ""))
            if not m:
                raise Refused(f"a run step without the build-mode test: {step.get('name', step['run'])!r}")
            if out["build-mode"] == "manual":
                out["build"] = step["run"].strip()
        else:
            raise Refused(f"a step the templates' CI can't run: {uses or step}")
    if init is None or not out.get("languages"):
        raise Refused("no github/codeql-action/init step with languages")
    if out["build-mode"] == "manual" and not out["build"]:
        raise Refused("build-mode manual but no build step")
    return out


def resolve(value, ids):
    m = EXPR.match(value) if isinstance(value, str) else None
    if not m:
        return value
    try:
        return ids[m.group(1)][m.group(2)]
    except KeyError as e:
        raise Refused(f"can't resolve {value}") from e


def main(argv):
    if len(argv) != 4:
        print(__doc__.strip().splitlines()[-1], file=sys.stderr)
        return 2
    try:
        out = settings(*argv[1:])
    except (Refused, OSError) as e:
        print(f"codeql_job: {argv[2]} {argv[3]}: {e}", file=sys.stderr)
        return 1
    for key, value in out.items():
        if "\n" in value:
            print(f"{key}<<{DELIMITER}\n{value.rstrip()}\n{DELIMITER}")
        else:
            print(f"{key}={value}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
