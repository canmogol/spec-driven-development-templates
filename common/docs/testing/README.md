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
| `scripts/guard.py check-review` | CI `common`, pull requests (opened, edited, reopened, synchronize) | A PR that changes more than docs (non-executable `*.md` files but `AGENTS.md`, `CLAUDE.md`, `SKILL.md`, `.claude/` and `.github/`) whose one `## Review` section isn't plain, has no `Reviewed at <sha>, depth <deep or normal>` line for a commit of the PR, has the PR's code changed after the newest one, or has a table row whose Status isn't `fixed in <sha>` or `stands: <reason>` (`docs/review.md`) |
| `scripts/third_party_notices.py check` | Each part's CI job (its `check.sh`); the CLI release, before building | A part's `THIRD-PARTY-NOTICES.md` or `third-party-licenses/` that differs from its build; a license outside `config/license-allowlist.json` and the part's exceptions, a license name with no mapping, a package with no license; an exception for a package the part no longer has, or whose license files changed since it was reviewed; a CLI release target the notices weren't read for |
| `scripts/check_no_retries.py` | CI `common` | A test runner set to retry: Playwright `retries`, Vitest `retry`, Jest `retryTimes`, Surefire and Failsafe `rerunFailingTestsCount`, Gradle `maxRetries`, nextest `retries`, above 0 |
| `scripts/guard.py` git hooks and agent hook | Locally | Commits and pushes to `{{DEFAULT_BRANCH}}`, force pushes, `--no-verify`, attribution; an agent running `protect_branch.py` or changing branch protection; `gh pr merge` under `merge: person` |
| Branch protection (`scripts/protect_branch.py`, run once by a developer) | GitHub | A merge without a PR or without the required checks, a force push, deleting `{{DEFAULT_BRANCH}}` |

## Flaky tests

A test that fails now and then, on the same code, is a bug: in the test or in the code.

1. The day it's seen, fix it at its cause, or add its row to `Known flaky` below with what is known.
2. Never rerun CI to get past it, and never set a test runner to retry (`scripts/check_no_retries.py` fails on it).
3. A recorded flaky test is fixed by a spec or a bug fix with its regression test; the row goes when it lands.
4. Don't skip or delete it to make CI green; a skipped test goes under `Not done and why` with the reason.

`check_no_retries.py` reads the runners' own settings and command lines; `go test` has none, and a retry loop written
in a script is out of its reach: review catches those (`docs/review.md`).

### Known flaky

| Test | How it fails | Since | Cause, or the spec that fixes it |
| --- | --- | --- | --- |

## Other kinds of tests

Added when its risk is real, not up front. Each one, once added, gets its row in `Tests` or `Checks` above.

| Kind | Finds | Worth adding when | Its row goes |
| --- | --- | --- | --- |
| Contract | Two parts that disagree on a request or response | Parts are built or released apart, or another team calls the API | `Tests`, every PR |
| Load | Latency and errors at the traffic you expect | A latency or throughput target is in a spec, or users wait on it | `Tests`, nightly or before a release |
| Chaos | What breaks when a dependency is slow, down or wrong | A part depends on a network service, a disk or another process | `Tests`, nightly |
| Soak | Leaks and slow growth: memory, handles, connections | A process runs for days, or a leak was seen once | `Tests`, before a release |
| Differential | Two implementations that should agree but don't | A rewrite, a port, or a second implementation of one rule | `Tests`, every PR |
| Benchmarks in CI | A change that makes a measured path slower | A performance target, with a machine stable enough to compare | `Checks`, with the threshold that fails |
| Model-based | Sequences of actions that reach a bad state | State with many transitions: sessions, queues, sync, undo | `Tests`, every PR |

## Manual checks

Checks that need a person or a real device, run on request, after the changes named here and before each release.

| Check | When | How |
| --- | --- | --- |
| <Browser check of the frontend at three widths> | <After a frontend change> | <Steps or script> |

## Not done and why

| Not done | Why | Instead |
| --- | --- | --- |
| <Fuzzing of the request parser> | <No parser yet> | <Property tests on the validator> |
