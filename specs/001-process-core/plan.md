# Plan 001 — Process core

Spec: `spec.md` · Status: Done · Created: 2026-12-14

## Approach

- Read the source project's `product/`, `specs/`, agent instructions, `CONTRIBUTING.md`, `.github/`, `scripts/`
  and `docs/`; one inventory row per item, with the bucket and where it goes.
- `common/` is copied as-is into every project; placeholders are `{{UPPER_CASE}}` and the generator fails on any left.
- Checks and guards are Python 3 standard-library scripts in `common/scripts/`, each tested by running it as a process
  on small trees or real git repositories (`common/scripts/tests/`).
- One guard script with subcommands serves three callers: git hooks, an agent's pre-tool hook (JSON on stdin, exit 2
  blocks) and CI. The agent hook reads the shell command with `shlex`, follows `cd` and `git -C`, and checks
  here-documents and multi-line messages line by line.
- Stack folders hold only a README in this phase; the generator writes a stub README into each chosen part's folder.

## Constitution check

| Article | Answer | Pass |
| --- | --- | --- |
| I Every item has a source | `docs/inventory.md` lists every item `common/` and the stack READMEs contain | Yes |
| II Nothing private | No addresses but `example.invalid`, no home paths, no tokens; `CLAUDE.md` is the one line | Yes |
| III Neutral process | The flow is written in `common/AGENTS.md`; guards are scripts; the agent settings file is optional | Yes |
| IV Tested and linted | Every script has tests in CI; shellcheck, actionlint and ruff clean | Yes |
| V Generated projects work | CI generates five projects covering every stack and runs their checks | Yes |
| VI Pinned | `actions/checkout` pinned by SHA; linters checked by SHA-256; no Python dependencies | Yes |
| VII Spec and green PR | This spec; branch `001-process-core`; the lead merges | Yes |

## Design

| Piece | Where |
| --- | --- |
| Inventory and its counter | `docs/inventory.md`, `scripts/count_inventory.py` |
| This repository's process | `AGENTS.md`, `CLAUDE.md`, `CONTRIBUTING.md`, `README.md`, `product/` |
| Process core | `common/AGENTS.md`, `common/product/`, `common/specs/000-template/`, `common/docs/` |
| Checks | `common/scripts/check_action_pins.py`, `check_lockfiles.py`, `check_specs.py` |
| Guards | `common/scripts/guard.py`, `common/.githooks/`, `common/scripts/agent-settings.json` |
| Project CI | `common/.github/workflows/ci.yml`, `common/.github/dependabot.yml` |
| Layout | `backend/`, `frontend/`, `cli/` READMEs |
| Generator | `scripts/new-project.sh`, `scripts/new_project.py`, `scripts/check_generated.py` |
| Template CI | `.github/workflows/ci.yml`, `.github/actions/linters/action.yml`, `.github/dependabot.yml` |

## Checks

- [x] `python3 -m unittest discover -s common/scripts/tests -t common/scripts/tests`
- [x] `python3 -m unittest discover -s scripts/tests -t scripts/tests`
- [x] `shellcheck -S warning`, `actionlint`, `ruff check` on the scripts and workflows
- [x] A search of the tree for addresses, home paths and vendor names finds none
- [ ] CI green

## Risks

| Risk | Response |
| --- | --- |
| The agent hook misreads a command and blocks valid work | It blocks only git and gh commands it can read; unreadable quoting with git asks for a simpler command; tests cover common shapes |
| The pins in `common/` drift from this repository's | Same versions in both; Dependabot updates this repository's; `CONTRIBUTING.md` says to keep them in step |
| Placeholders left unfilled in a new file | `new-project.sh` and `check_generated.py` fail on any `{{UPPER_CASE}}` left |
