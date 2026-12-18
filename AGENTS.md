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
5. A pull request that changes more than docs is reviewed before it merges, as `common/docs/review.md` says, by an
   agent or person that didn't write it (D-037). The record (`Reviewed at <sha>, depth <deep or normal>`) and the
   findings go in the description's `## Review` section, never as review comments, in the plain format of
   `common/docs/review.md` (The report): every Status `fixed in <sha>` or `stands: <reason>`; the `review` job
   (`common/scripts/guard.py check-review`) fails until it is there with every finding answered. Dependabot's pull
   requests skip it while only Dependabot has pushed to them (D-038). The deep areas here
   (D-039) are the guards (`common/scripts/guard.py`, `.githooks/`, `agent-settings.json`), `protect_branch.py`, the
   workflows' permissions and anything that downloads or runs a tool.
6. Branch protection requires the `ci` job, which needs every other CI job (D-032): a new job goes into its `needs:`.
   A developer turns protection on (`CONTRIBUTING.md`, Branch protection); an agent runs `protect_branch.py` only
   with `--dry-run` or `--verify`.

## Placeholders

Files under `common/` and the stacks may use these; `new-project.sh` fills them and fails on any other `{{UPPER}}`.

| Placeholder | Filled with |
| --- | --- |
| `{{PROJECT_NAME}}` | `--name` |
| `{{PROJECT_SLUG}}` | `--slug`, or the name in lower case joined by `-` |
| `{{PROJECT_DESCRIPTION}}` | `--description` |
| `{{DEFAULT_BRANCH}}` | `--default-branch` (`master` unless given; with `--into`, the repository's current branch) |
| `{{MERGE}}` | `--merge`: `agent` (default) or `person`, who merges green PRs |
| `{{REPO}}` | `--repo OWNER/NAME`; with `--into`, the GitHub `origin` remote; else `OWNER/<slug>` (install URLs, Go module paths) |
| `{{CLI_NAME}}` | `--cli-name`, or the slug without dashes: the CLI's command and binary |
| `{{DATE}}` | Today, `YYYY-MM-DD` |
| `{{PARTS_LIST}}` | `backend/java, cli/go`, or "no parts yet" |
| `{{PARTS_TABLE}}` | Table rows, one per part, with the stack's display name (README layout and tech stack) |
| `{{PARTS_CHECKS}}` | Table rows, one per part: its `TYPE/check.sh` (`CONTRIBUTING.md`) |

`new-project.sh --into EXISTING` applies the templates to a repository that already exists (made on GitHub with a
README, LICENSE and `.gitignore`, then cloned): LICENSE and other files are kept, `README.md` is replaced (the old one
stays in git history), `.gitignore` lines are merged, and any other path that both have refuses the run before
anything is written. The rules are in `scripts/new_project.py`'s docstring.

## Stack folders

`combined/NAME/` holds files for parts that work together (the contract and its replay, the browser checks and the
CLI against the real backend); the generator adds them when the project has those parts (`combined/README.md`).

`scripts/new_project.py` places a stack's files (its docstring has the table): workflows to the project's
`.github/workflows/`, `.github/dependabot.yml` entries and `.github/required-checks` names appended to the project's,
`testing.md`, `threat-model.md` and `tech-stack.md` rows merged into the project's testing index, threat model and
tech stack, the rest (its `README.md` included) to `TYPE/`. Every stack keeps these conventions:

| What | Convention |
| --- | --- |
| Workflows | `TYPE.yml` (pull-request checks), `TYPE-codeql.yml` (CodeQL), `TYPE-nightly.yml` (scheduled checks); `cli-release.yml` too for a CLI |
| Required check | The PR job is named after its type (`backend`) and listed in the stack's `.github/required-checks`, so `scripts/protect_branch.py` requires it |
| One check script | `TYPE/check.sh` runs everything the PR job runs; the job and this repository's CI both call it |
| Default address | A backend listens on `127.0.0.1:8080`, set by `HOST` and `PORT`; the frontend's dev and preview servers (pinned to `127.0.0.1:5173` and `:4173`) proxy `/health` and `/api` there |
| Starting a backend | `backend/serve.sh build`, then `backend/serve.sh run` in the foreground on `HOST` and `PORT`; `.github/actions/backend-setup` installs its toolchain in a workflow (`cli-setup` for a CLI) |
| Remove the sample | Each stack README's `## Remove the sample` table lists every place the sample lives; a test checks each path exists |
| License notices | `third-party-notices.json` (how the part is read, built-in rows, exceptions), and the `THIRD-PARTY-NOTICES.md` and `third-party-licenses/` its build writes; `check.sh` runs `scripts/third_party_notices.py check TYPE` (`CONTRIBUTING.md`, License notices) |
| Display name | The parenthesis at the end of the README's first line, `# {{PROJECT_NAME}} — Backend (Go, net/http)` |
| Dependabot groups | Named after the part: `backend-go`, `frontend-npm`, `cli-cargo` |
| Testing rows | Tests rows are `Layer (part)`: `Unit (backend)`, `Binary (CLI)`; rows shared by a type's stacks say nothing stack-specific |
| Threat rows | `T-NN` as the ID; the generator numbers them after the common ones |

## Rules

- Public repository: no email addresses, machine names, home folder paths, tokens or account details (Article II).
- No attribution lines in files, commits or PRs; `CLAUDE.md` stays one line (Article II).
- Scripts: POSIX sh or the Python 3 standard library; shellcheck `-S warning` and ruff clean (Article IV).
- New `uses:` lines pinned to a full commit SHA with `# vX.Y.Z`; downloaded tools checked by SHA-256 (Article VI).
- Stage files by name; short imperative commit subjects; spec-finishing commits `Finish NNN: <Title>`.
- Post nothing outside this repository's own pull requests.

## Writing docs

Short and specific: tables for comparisons, numbered lists for steps, one idea per bullet.
