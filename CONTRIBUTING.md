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

## Build and test

Python 3.12+, git and a POSIX shell.

```sh
python3 -m unittest discover -s common/scripts/tests -t common/scripts/tests   # the common checks and guards
python3 -m unittest discover -s scripts/tests -t scripts/tests                 # new-project and check_generated
python3 -I common/scripts/check_specs.py .                                     # this repository's own specs
python3 -I common/scripts/check_action_pins.py .                               # this repository's workflows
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
| `test` | A failing test of the common scripts or of `new-project.sh`; a spec here that doesn't trace its ACs |
| `generate` | A generated project with a missing file, an unfilled placeholder, or a failing check or test of its own |
| `cli` | A generated CLI (per stack) whose `cli/check.sh` (its checks, tests, build, smoke run and release pieces) fails |
| `fullstack` | The templates applied with `--into` to a repository with a README, LICENSE and `.gitignore`, then the Go backend and the built frontend run together: `/health` and `/api` through `vite preview`'s proxy to `127.0.0.1:8080` |
| `codeql` | A stack's CodeQL job (per stack, settings read by `scripts/codeql_job.py`) that can't analyze its generated project, or finds anything in it; nothing is uploaded |
| `attribution` | An attribution line in the PR's commits, title or body |

The `toolchains` workflow runs nightly, never on pull requests: `common/scripts/check_toolchains.py` on every stack.

Pinned actions: see `common/CONTRIBUTING.md` (Pinned actions) for how to find a release's commit SHA.

## Keeping the stacks current

| What | Who updates it |
| --- | --- |
| Actions in the workflows here, in `cli/_shared/` and in the CLI setup actions | Dependabot (`.github/dependabot.yml`) |
| Backend and frontend manifests (`backend/*/`, `frontend/react-vite/`) | Dependabot, one entry per stack |
| CLI manifests: `cli/go/go.mod`, `cli/rust/Cargo.toml`, `cli/java-graalvm/pom.xml`, and `backend/go/go.mod` | By hand: they hold `{{REPO}}`, `{{CLI_NAME}}` or `{{PROJECT_SLUG}}` placeholders, so Dependabot can't read them |
| Actions in `common/` and the stacks' own workflows (same pins as here) | By hand, in step with this repository's |
| Toolchains: `rust-toolchain.toml`, `.nvmrc`, the `go` line of `go.mod`, the Maven wrapper | By hand; Dependabot moves none of them |

The signal for the hand-kept ones is the nightly `toolchains` workflow: it fails when a pinned toolchain is older than
its newest stable release (newest LTS for Node) and prints what to bump. To update by hand:

1. Run `python3 -I common/scripts/check_toolchains.py .` (it reads the official release feeds over https).
2. Bump each file it names, in every stack that pins the same toolchain, in one pull request.
3. For a CLI manifest, generate the stack (`scripts/new-project.sh --part cli/STACK`), update its dependencies there
   (`go get -u ./...`, `cargo update`, the pom's versions), and copy the manifest and lockfile changes back, keeping
   the placeholders.
4. Let the `generate`, `cli` and `codeql` jobs prove the stacks still build.

## License

By contributing you agree that your contribution is licensed under the MIT License in `LICENSE`.
