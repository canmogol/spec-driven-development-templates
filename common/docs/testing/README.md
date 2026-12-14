# Testing

Every test and check in {{PROJECT_NAME}}, where it runs and what it fails on, and what isn't tested and why. A spec that
adds a test or a check adds its row here (constitution Articles III and IV).

Last updated: {{DATE}}

## Tests

| Layer | What | Where | Runs |
| --- | --- | --- | --- |
| Script tests | The checks and guards in `scripts/` against small trees and real git repositories | `scripts/tests/` | CI `common` job, every PR |
| <Unit> | <Rules, parsing, pure logic> | <part/folder> | <Every PR> |
| <Integration> | <A part against its real dependencies, started by the test> | <part/folder> | <Every PR> |
| <End to end> | <The parts together, as a user drives them> | <folder> | <Every PR or nightly> |

## Checks

| Check | Where | Fails on |
| --- | --- | --- |
| shellcheck `-S warning` | CI `common` | Warnings in `*.sh` and `.githooks/*` |
| actionlint (with shellcheck on `run:` blocks) | CI `common` | Workflow errors |
| ruff (`ruff.toml`) | CI `common` | Findings in `scripts/` |
| `scripts/check_action_pins.py` | CI `common` | A `uses:` not pinned to a full commit SHA with `# vX.Y.Z` |
| `scripts/check_lockfiles.py` | CI `common`, `pre-commit` hook | A manifest without its lockfile; a floating Maven version |
| `scripts/check_specs.py` | CI `common` | A status other than Draft, Ready, In progress or Done; an untraced AC or task, an unanswered constitution article or a Pass other than `Yes`, `—` or `Exception (...)` past Draft, a Done spec with open tasks |
| `scripts/check_placeholders.py` | CI `common` | A `<Placeholder>` left in the docs, once Phase 0 of `product/roadmap.md` is ticked (a warning before) |
| `scripts/check_required_checks.py` | CI `common` | A name in `.github/required-checks` that no pull-request job has |
| `scripts/check_toolchains.py` | Nightly (`toolchains` workflow), never on PRs | A `rust-toolchain.toml`, `.nvmrc`, `go.mod` go line or Maven wrapper older than the newest stable release (LTS for Node; for Maven, the newest of its major line); a feed it can't read is "unknown", not a failure |
| `scripts/guard.py check-commits`, `check-text` | CI `common`, pull requests | Attribution lines in the PR's commits, title or body |
| `scripts/guard.py` git hooks and agent hook | Locally | Commits and pushes to `{{DEFAULT_BRANCH}}`, force pushes, `--no-verify`, attribution; an agent running `protect_branch.py` or changing branch protection; `gh pr merge` under `merge: person` |
| Branch protection (`scripts/protect_branch.py`, run once by a developer) | GitHub | A merge without a PR or without the required checks, a force push, deleting `{{DEFAULT_BRANCH}}` |

## Manual checks

Checks that need a person or a real device, run on request, after the changes named here and before each release.

| Check | When | How |
| --- | --- | --- |
| <Browser check of the frontend at three widths> | <After a frontend change> | <Steps or script> |

## Not done and why

| Not done | Why | Instead |
| --- | --- | --- |
| <Fuzzing of the request parser> | <No parser yet> | <Property tests on the validator> |
