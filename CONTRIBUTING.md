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
| `cli` | A generated CLI (per stack) whose `cli/scripts/check.sh` or `release-check.sh` fails |
| `attribution` | An attribution line in the PR's commits, title or body |

Pinned actions: see `common/CONTRIBUTING.md` (Pinned actions) for how to find a release's commit SHA.

## License

By contributing you agree that your contribution is licensed under the MIT License in `LICENSE`.
