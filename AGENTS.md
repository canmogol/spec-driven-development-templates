# AGENTS.md

Guidance for coding agents and people working in this repository.

## What this repo is

Templates for starting a project with spec-driven development already in place: the docs, checks, guards and CI that
let an agent write the code, verify it, and have tools (not people) find the problems. `common/` is the process core
every project gets; `backend/`, `frontend/` and `cli/` hold one folder per stack; `scripts/new-project.sh` puts a
project together. **The docs in this repo are the source of truth.**

## Read first

| File | Why |
| --- | --- |
| `product/constitution.md` | Rules every change here must follow. |
| `product/decisions.md` | Accepted decisions (`D-NNN`). Don't contradict them. |
| `product/roadmap.md` | Phases, items and gates. |
| `docs/inventory.md` | Where each template item comes from, and what was left out and why. |
| `common/AGENTS.md` | The spec flow every generated project follows; this repository follows it too. |
| `specs/NNN-<slug>/` | The change being worked on. |

## How work is done

1. Follow the spec flow in `common/AGENTS.md` (start, ask, write the three files, record decisions, implement,
   finish), with this repository's constitution and roadmap.
2. A template item starts as a row in `docs/inventory.md` (Article I).
3. A script change comes with its tests (Article IV); a change to `common/` or a stack keeps `new-project.sh`'s
   output passing `scripts/check_generated.py` and the generated project's own checks (Article V).
4. Work on a branch `NNN-<slug>`; open a pull request to `master`. The lead merges it once every check passes and it
   is conflict-free (D-006). Never commit on `master`, never push to it, never force-push.

## Placeholders

Files under `common/` and the stacks may use these; `new-project.sh` fills them and fails on any other `{{UPPER}}`.

| Placeholder | Filled with |
| --- | --- |
| `{{PROJECT_NAME}}` | `--name` |
| `{{PROJECT_SLUG}}` | `--slug`, or the name in lower case joined by `-` |
| `{{PROJECT_DESCRIPTION}}` | `--description` |
| `{{DEFAULT_BRANCH}}` | `--default-branch` (`master` unless given) |
| `{{MERGE}}` | `--merge`: `agent` (default) or `person`, who merges green PRs |
| `{{DATE}}` | Today, `YYYY-MM-DD` |
| `{{PARTS_LIST}}` | `backend/java, cli/go`, or "no parts yet" |
| `{{PARTS_TABLE}}` | Table rows, one per part (README layout and tech stack) |

## Stack folders

`scripts/new_project.py` places a stack's files (its docstring has the table): workflows to the project's
`.github/workflows/`, `.github/dependabot.yml` entries and `.github/required-checks` names appended to the project's,
`testing.md` rows merged into `docs/testing/README.md`, the rest (its `README.md` included) to `TYPE/`. A part's CI job
is named after its type (`backend`) and listed in its `.github/required-checks`, so `scripts/protect_branch.py`
requires it. A backend's checks run from one script, `check.sh`, which the project's workflow and this repository's CI
both call.

## Rules

- Public repository: no email addresses, machine names, home folder paths, tokens or account details (Article II).
- No attribution lines in files, commits or PRs; `CLAUDE.md` stays one line (Article II).
- Scripts: POSIX sh or the Python 3 standard library; shellcheck `-S warning` and ruff clean (Article IV).
- New `uses:` lines pinned to a full commit SHA with `# vX.Y.Z`; downloaded tools checked by SHA-256 (Article VI).
- Stage files by name; short imperative commit subjects; spec-finishing commits `Finish NNN: <Title>`.
- Post nothing outside this repository's own pull requests.

## Writing docs

Short and specific: tables for comparisons, numbered lists for steps, one idea per bullet.
