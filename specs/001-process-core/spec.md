# Spec 001 — Process core

Status: Done · Phase: P1 · Created: 2026-12-14

## Summary

Start the templates repository: an inventory of what a real spec-driven project used, sorted into common, type, stack
and project-only; this repository's own process; the `common/` core every generated project gets (the spec flow
written out, product skeletons, spec template, testing index, threat model, PR template, Dependabot, CI, checks and
guards, each script tested); the folder layout for the stacks; `scripts/new-project.sh`; and CI that generates
projects and checks them.

## Roadmap items

- Inventory of a real project's rules, files, jobs and checks, sorted into common, type, stack and project-only (`docs/inventory.md`)
- This repository's own process: `AGENTS.md`, constitution, CONTRIBUTING, README
- `common/`: the spec flow, `product/` skeletons, spec template, testing index, threat model, PR template, Dependabot, CI, checks and guards, each script tested
- Layout for `backend/`, `frontend/` and `cli/` stacks, and `scripts/new-project.sh`
- CI that lints, tests and generates a project and checks it

## User stories

| ID | Story | From |
| --- | --- | --- |
| — | When a new project starts, it begins from a template that already has the spec-driven docs, checks, guards and pipelines | User, 2026-12-14 |
| — | Issues are found by tools, not people | User, 2026-12-14 |

## Acceptance criteria

| ID | Criterion |
| --- | --- |
| AC-01 | `docs/inventory.md` sorts every rule, file, job and check of the source project into common, type, stack or JHarness-only (with the reason), one table per area, one line per item; `scripts/count_inventory.py` fails when its Totals table differs from the tables. |
| AC-02 | The repository has `AGENTS.md`, a one-line `CLAUDE.md` pointing to it, `product/constitution.md` with a check table, `product/roadmap.md`, `product/decisions.md` (the user's decisions of 2026-12-14), `CONTRIBUTING.md` and a `README.md` with the layout and how to start a project. |
| AC-03 | `common/` holds `AGENTS.md` with the spec flow written out (start, ask, write, decide, implement, finish, merge, changelog), a one-line `CLAUDE.md`, `product/` skeletons with `{{PLACEHOLDERS}}`, `specs/000-template/`, `docs/testing/README.md` with a "Not done and why" table, `docs/threat-model.md`, `CONTRIBUTING.md`, `SECURITY.md`, `CHANGELOG.md`, a PR template and `.github/dependabot.yml`. |
| AC-04 | `common/scripts/check_action_pins.py` fails, naming file and line, on any `uses:` in workflows or composite actions not pinned to a 40-hex SHA with `# vX.Y.Z`; its tests cover tags, short and upper-case SHAs, missing comments, composite actions and Docker images. |
| AC-05 | `common/scripts/guard.py` refuses commits on the default branch (but a new repository's first), pushes to it, force pushes, `--no-verify`, turning the hooks off, `--admin` merges and attribution lines, from `.githooks/` (commit-msg, pre-commit, pre-push), from an agent's pre-tool hook wired by `scripts/agent-settings.json`, and in CI (`check-commits`, `check-text`); tests drive real git repositories. |
| AC-06 | `common/scripts/check_lockfiles.py` fails on a manifest without its lockfile (npm, Go, Cargo) and on floating Maven versions; `common/scripts/check_specs.py` fails on an untraced AC or task, an unanswered or failing constitution article, a missing spec file, a bad folder name and a Done spec with open tasks. Both have tests. |
| AC-07 | `common/.github/workflows/ci.yml` runs one `common` job: pinned linters checked by SHA-256, shellcheck, actionlint, ruff, the script tests, action pins, lockfiles, specs and, on pull requests, attribution. |
| AC-08 | `backend/{java,go,typescript,rust}/`, `frontend/react-vite/` and `cli/{java-graalvm,go,rust}/` each hold a README saying what the stack template will contain (from the inventory) and what is TODO; each type folder has a README with the type's items. |
| AC-09 | `scripts/new-project.sh` copies `common/` and one stack per chosen type into a new folder, fills every placeholder, refuses a non-empty target, an unknown or duplicate part and a target inside this repository before writing anything, and with `--git` turns the hooks on; its tests check the result with `scripts/check_generated.py` and run the generated project's own checks. |
| AC-10 | This repository's CI lints its scripts and workflows (and `common/`'s), runs every test, checks its own specs and inventory totals, generates a project per stack group and runs that project's checks and first commit, and checks the PR for attribution lines. |
| AC-11 | Nothing in the repository holds an email address (but `example.invalid` test values), a home folder path, a machine name or a token, and no file but `CLAUDE.md` names an assistant or a model vendor. |

## Out of scope

- The stack templates' files, CI jobs and release workflows (phase 2).
- The To Do app (phase 3).
- macOS and Windows CI.
- Branch protection settings on GitHub: a person turns them on (README, step 5).

## Dependencies and assumptions

- GitHub's `ubuntu-24.04` runners have Python 3.12, git and bash.
- The linter versions and SHA-256 sums are the ones the source project pinned on 2026-12-12.

## Open questions

None.
