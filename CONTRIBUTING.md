# Contributing

Thanks for helping. This repository is planned with spec-driven development, like the projects it generates.

## Before you start

1. Read `product/constitution.md` and `product/decisions.md`.
2. Find the item in `product/roadmap.md`, or open an issue to propose one.
3. Turn the guards on in your clone: `git config core.hooksPath common/.githooks`.

## How a change is made

1. A spec folder `specs/NNN-<slug>/` with `spec.md`, `plan.md` and `tasks.md`, copied from
   `common/specs/000-template/`. Typos and docs fixes don't need one.
2. A branch named after the spec and a pull request to `master`.
3. A new template item gets its row in `docs/inventory.md` first.
4. Every script change comes with tests.
5. A pull request that changes more than docs (`*.md` files, but not `AGENTS.md`, `CLAUDE.md`, `SKILL.md` or files
   under `.claude/` and `.github/`) is reviewed by someone who didn't write it, as `common/docs/review.md` says
   (D-037). The reviewer fills in the description's one `## Review` section, plain (no HTML, comments, code blocks
   or quotes): `Reviewed at <sha>, depth <deep or normal>` and a findings table; each status becomes
   `fixed in <sha>` or `stands: <reason>` before the merge. Findings never go in review comments.

## Build and test

Python 3.12+, git and a POSIX shell.

```sh
python3 -m unittest discover -s common/scripts/tests -t common/scripts/tests   # the common checks and guards
python3 -m unittest discover -s scripts/tests -t scripts/tests                 # new-project and check_generated
python3 -I common/scripts/check_specs.py .                                     # this repository's own specs
python3 -I common/scripts/check_action_pins.py .                               # this repository's workflows
python3 -I common/scripts/check_no_retries.py .                                # no test runner set to retry
scripts/new-project.sh --name Demo --part backend/go --part cli/rust /tmp/demo && python3 -I scripts/check_generated.py /tmp/demo --part backend/go --part cli/rust
```

Linters, as CI runs them:

```sh
shellcheck -S warning scripts/*.sh common/.githooks/*
SHELLCHECK_OPTS="-S warning" actionlint .github/workflows/*.yml common/.github/workflows/*.yml
ruff check scripts common/scripts
```

## What CI checks

| Job | Fails on |
| --- | --- |
| `lint` | shellcheck, actionlint and ruff findings; an unpinned action here or in `common/` |
| `test` | A failing test of the common scripts or of `new-project.sh`; a spec here that doesn't trace its ACs; a test runner in the templates set to retry |
| `generate` | A generated project with a missing file, an unfilled placeholder, or a failing check or test of its own (its parts' license notices included) |
| `cli` | A generated CLI (per stack) whose `cli/check.sh` (its checks, tests, build, smoke run and release pieces) fails |
| `fullstack` | The templates applied with `--into` to a repository with a README, LICENSE and `.gitignore`, then the Go backend and the built frontend run together: `/health` and `/api` through `vite preview`'s proxy to `127.0.0.1:8080` |
| `codeql` | A stack's CodeQL job (per stack, settings read by `scripts/codeql_job.py`) that can't analyze its generated project, or finds anything in it; nothing is uploaded |
| `combined` | A generated project's contract replay, browser checks or CLI run against the real backend, per backend stack |
| `attribution` | An attribution line in the PR's commits, title or body; skipped on pushes and Dependabot's pull requests |
| `review` | A code pull request whose description has no `Reviewed at <sha>, depth <deep or normal>` line at the head's code (none of its code changed after it), a Review section that isn't plain, or a status other than `fixed in <sha>` or `stands: <reason>`; docs-only PRs pass; skipped on pushes and on Dependabot's pull requests while only Dependabot pushed to them (D-038); editing the description reruns it |
| `ci` | Any job above that didn't pass (`attribution` and `review` may be skipped); the lint job fails when a job is missing from its `needs:` (`scripts/check_ci_gate.py`, D-032) |

Branch protection requires `ci` alone (`.github/required-checks`), so a new job counts once `ci` needs it.

The `toolchains` workflow runs nightly, never on pull requests: `common/scripts/check_toolchains.py` on every stack.

Pinned actions: see `common/CONTRIBUTING.md` (Pinned actions) for how to find a release's commit SHA.

## Branch protection

A developer turns it on for `master`, never an agent (D-011), with the same script generated projects get. From an
up-to-date clone, with `gh` signed in as a repository admin:

1. `git pull --ff-only` on `master`.
2. `python3 -I common/scripts/protect_branch.py --dry-run`: prints the `gh api` calls; the body must require `ci`
   alone, a pull request, admins held to the rules, no force pushes and no deletion.
3. `python3 -I common/scripts/protect_branch.py`: sets it and prints what GitHub now has.
4. `python3 -I common/scripts/protect_branch.py --verify`: exits 0 with `master is protected; checks: ci`.

## Keeping the stacks current

| What | Who updates it |
| --- | --- |
| Actions in the workflows here, in `cli/_shared/` and in the CLI setup actions | Dependabot (`.github/dependabot.yml`) |
| Backend and frontend manifests (`backend/*/`, `frontend/react-vite/`) | Dependabot, one entry per stack |
| CLI manifests: `cli/go/go.mod`, `cli/rust/Cargo.toml`, `cli/java-graalvm/pom.xml`, and `backend/go/go.mod` | By hand: they hold `{{REPO}}`, `{{CLI_NAME}}` or `{{PROJECT_SLUG}}` placeholders, so Dependabot can't read them |
| Actions in `common/` and the stacks' own workflows (same pins as here) | By hand, in step with this repository's |
| Toolchains: `rust-toolchain.toml`, `.nvmrc`, the `go` line of `go.mod`, the Maven wrapper | By hand; Dependabot moves none of them |
| Each stack's license notices: `THIRD-PARTY-NOTICES.md` and `third-party-licenses/` | By hand, with every manifest change, a Dependabot pull request's too: the `generate` and `cli` jobs fail until they match the build (see License notices below) |

The signal for the hand-kept ones is the nightly `toolchains` workflow: it fails when a pinned toolchain is older than
its newest stable release (newest LTS for Node) and prints what to bump. To update by hand:

1. Run `python3 -I common/scripts/check_toolchains.py .` (it reads the official release feeds over https).
2. Bump each file it names, in every stack that pins the same toolchain, in one pull request.
3. For a CLI manifest, generate the stack (`scripts/new-project.sh --part cli/STACK`), update its dependencies there
   (`go get -u ./...`, `cargo update`, the pom's versions), and copy the manifest and lockfile changes back, keeping
   the placeholders.
4. Let the `generate`, `cli` and `codeql` jobs prove the stacks still build.

### License notices

A stack carries the notices its build writes, so a generated project passes `third_party_notices.py check` on day
one. Its `third-party-notices.json` holds the targets, the built-in rows and the license exceptions, each with a
reason. After a manifest change in a stack:

1. Generate a project with the stack: `scripts/new-project.sh --name Demo --part TYPE/STACK "$tmp/demo"`.
2. In it, install the part's dependencies where the reader needs them (`npm ci` in `TYPE/` for npm stacks), then run
   `python3 -I scripts/third_party_notices.py update TYPE`.
3. Replace the stack's `THIRD-PARTY-NOTICES.md` and `third-party-licenses/` with the generated ones, and commit them
   with the manifest change.

## License

By contributing you agree that your contribution is licensed under the MIT License in `LICENSE`.
