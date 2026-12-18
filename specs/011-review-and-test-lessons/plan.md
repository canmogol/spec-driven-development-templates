# Plan 011 — Independent review and testing lessons

Spec: `spec.md` · Status: Done · Created: 2026-12-18

## Approach

- The review is a procedure in `common/docs/review.md` plus one check, `guard.py check-review`, that reads only what
  the PR description records. The check can't prove who reviewed; it proves the record is there, names a commit of
  the PR, has a known depth and leaves no finding open (D-037).
- `check-review` takes the PR's base and head commits and its body on stdin, like `check-commits` and `check-text`:
  the changed files come from `git diff --raw --no-renames` between the merge base and the head, the PR's commits
  from `git rev-list BASE..HEAD`.
- The Review section has one strict, plain format (`common/docs/review.md`, The report), and anything ambiguous
  fails. Two review rounds in a row found new ways to hide or fake a record in free Markdown (comments, fences,
  emphasis, statuses that read as done), so by the redesign rule this spec adds, the check stopped parsing Markdown
  the way GitHub does and accepts only plain lines and pipe tables, with an allowlist of statuses.
- Docs only means every changed file is a regular, non-executable `*.md` file, and none is `AGENTS.md`, `CLAUDE.md`,
  `SKILL.md` or under `.claude/` or `.github/` (agents and the guards read those); renames count as a deletion plus
  an addition. Such a PR passes.
- In a generated project the check is a step of the `common` job, which already runs on `edited` and is the required
  check (generated projects have no `ci` summary job, spec 008). Here it is a `review` job in `ci`'s `needs:`,
  skipped by design on pushes (`MAY_SKIP`), so this repository's own code PRs need the record too (AC-08).
- `check_no_retries.py` reads only the places a retry is set: the test runners' config files and test files, the
  `nextest.toml` profiles, Maven's `rerunFailingTestsCount` anywhere, Gradle's `maxRetries`, and runner command lines (`playwright`,
  `vitest`, `jest`, `nextest` with `--retries`/`--retry`) in package scripts, shell scripts and workflows. A value
  passes only when it is a literal `0`, so `process.env.CI ? 2 : 0` fails. `curl --retry` and Maven's resolver retries
  are not test retries and pass.
- Dependabot's pull requests are not exempt: a dependency or action bump changes code (D-037 says more than docs).

## Constitution check

| Article | Answer | Pass |
| --- | --- | --- |
| I Every item has a source | Inventory section 17, one row per item (review procedure, depth table, redesign rule, PR template, merge gate, check, flaky tests, no retries, more test kinds) | Yes |
| II Nothing private | Example shas and paths only; no addresses, machine names, home paths or attribution; the source project stays unnamed under the template folders (`check_source_name.py`) | Yes |
| III Neutral process | `review.md` names no tool: any agent or person who didn't write the change; the check is a stdlib Python script in CI | Yes |
| IV Tested and linted | `check-review` tests against real git repositories; `check_no_retries.py` tests per setting and against a generated project; ruff, shellcheck and actionlint clean | Yes |
| V Generated projects work | `check_generated.py` and the generated project's own checks (its script tests, `check_no_retries.py`, placeholders) pass for every type; `generate` in CI | Yes |
| VI Pinned | No new action, tool or dependency; the new job reuses the pinned checkout | Yes |
| VII Spec and green PR | This spec; branch `011-review-and-test-lessons-build`; the PR's own `## Review` record is filled in by the reviewer | Yes |

## Design

| Piece | Where |
| --- | --- |
| Review procedure | `common/docs/review.md` |
| PR template | `common/.github/pull_request_template.md`, `## Review`; this repository's own `.github/pull_request_template.md` |
| Spec flow | `common/AGENTS.md` steps 6 and 7, Rules the tools enforce; `common/CONTRIBUTING.md` |
| Review check | `common/scripts/guard.py check-review BASE HEAD -`, `common/scripts/tests/test_guard.py` (`ReviewTest`) |
| Generated CI | `common/.github/workflows/ci.yml`: `review` and `no retries` steps of `common` |
| This repository's CI | `.github/workflows/ci.yml`: `review` job in `ci`'s `needs:` and `MAY_SKIP`; `check_no_retries.py` in `test` and in `generate`'s project checks |
| Retry check | `common/scripts/check_no_retries.py`, `common/scripts/tests/test_check_no_retries.py` |
| Testing docs | `common/docs/testing/README.md`: Checks rows, `## Flaky tests`, `Known flaky`, `## Other kinds of tests` |
| Records | `docs/inventory.md` section 17 and totals, `AGENTS.md`, `CONTRIBUTING.md`, `product/roadmap.md` |

### What `check-review` reads

| In the description | Rule |
| --- | --- |
| `## Review` | Exactly one heading; nothing opened above it (a comment, a fence) left open |
| The section | Plain: no `<!--`, `-->`, fences, HTML tags, `>` quotes, lines indented four spaces or a tab |
| `Reviewed at <sha>, depth <deep or normal>` | At least one, at the start of its line; each names a commit of BASE..HEAD (7 to 40 hex digits) |
| The newest `Reviewed at` commit | None of the PR's code changed between it and the head; code merged in from the base doesn't count |
| Every table in the section | Rows start and end with `\|`, a `\| --- \|` row second, a `Status` header cell, the header's cell count |
| Every Status | `fixed in <sha>` (commits of the PR) or `stands: <reason>`; anything else fails |
| `none (docs only)` | Only for a docs-only PR, which passes with or without it |

## Checks

- [x] Both script test suites, the combined script tests, ruff, shellcheck, actionlint, action pins, source name, ci gate, inventory totals, specs
- [x] `check_generated.py` and the generated project's own checks for a project with every type and one with none
- [x] `check_no_retries.py` on this repository and on generated projects
- [ ] CI green, with this PR's `## Review` record filled in by its reviewer

## Risks

| Risk | Response |
| --- | --- |
| A record is written without a real review | Out of scope (spec): the check sees the record; `review.md` says who may review |
| A later commit changes reviewed code | The check fails while the PR's code changed after the newest `Reviewed at` commit |
| A record hidden or faked with Markdown GitHub renders differently | Only a plain section is accepted; statuses come from an allowlist (redesign after review rounds 1 and 2) |
| A description edit reruns the whole workflow | Kept: a run that skipped jobs on `edited` would report the required check green for the head over a failed run; edits run in their own concurrency group, so they never cancel a run for new commits |
| A retry set in a way the check doesn't read (a loop in a script, a plugin) | Named in `docs/testing/README.md` as out of its reach |
| Dependabot PRs wait for a review | Intended (D-037); the reviewer edits the description |
