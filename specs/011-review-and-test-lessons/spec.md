# Spec 011 — Independent review and testing lessons

Status: Done · Phase: P4 · Created: 2026-12-17

## Summary

The source project added four practices after the templates were built, and each one caught real problems there: an
independent review of every code pull request before it merges, scaled to the risk of what it touches; a rule to
redesign instead of patching when review rounds keep finding new cases in the same area; flaky tests fixed at their
cause, never retried; and more kinds of tests, each added when its risk is real. This spec puts them in `common/` so
every generated project gets them: a review procedure, a merge gate that a tool checks, a check that no test runner is
set to retry, and guidance on when each kind of test is worth adding.

## Roadmap items

- Lessons from the source project after the templates: independent review, redesign over patching, flaky tests, more kinds of tests

## User stories

| ID | Story | From |
| --- | --- | --- |
| — | A developer's agent-written pull request is read by a second agent that didn't write it and tries to show what's wrong, before it merges | The source project, D-224, 2026-12-15 |
| — | When a fix keeps exposing new edge cases, the work stops and the design gets simpler instead of growing another patch | The source project, 2026-12-17 |
| — | A test that fails now and then is fixed or recorded, never hidden by a retry | The source project, 2026-12-16 |
| — | A developer knows when a contract, load, chaos, soak or differential test, or a benchmark, is worth adding | The source project's testing plan, 2026-12-15 |

## Design

| Part | Choice |
| --- | --- |
| Procedure | `common/docs/review.md`: who reviews (a fresh agent or person who didn't write the change and hasn't read the author's notes), the depth table (deep for the areas the threat model names, normal for other code, tests, scripts, CI and the build, none for docs only), what to look for in order (security, correctness, rules, tests, records), every finding verified with quoted lines and a concrete input or sequence, the report table, and what happens after |
| Depth table | Its deep row is `<Areas from docs/threat-model.md>`, a placeholder the project fills in Phase 0, so `check_placeholders.py` catches it |
| Redesign rule | In `review.md`: when two rounds in a row each find a new problem in the same area, the author stops patching, writes a simpler design in the PR description, and the next round reviews that design |
| PR template | A `## Review` section: `Reviewed at <sha>, depth <deep or normal>`, a findings table (ID, severity, file:line, problem, status: `fixed in <sha>` or `stands: <reason>`), and `none (docs only)` for docs-only changes |
| Merge gate | Step 7 of the spec flow gains: the review is done at the head's code (a later change to reviewed code is reviewed again) and every finding is fixed or answered. With `merge: person` the agent still runs the review and reports it with the PR. Findings live in the description, never as review comments |
| Tool check | `scripts/guard.py check-review`, run in CI on pull requests (opened, edited, synchronized): a PR that changes anything but non-executable `*.md` files (`AGENTS.md`, `CLAUDE.md`, `SKILL.md`, `.claude/` and `.github/` count as code) needs one plain `## Review` section with a `Reviewed at` line naming a commit of the PR and a depth, the newest at the head's code, and every finding's status `fixed in <sha>` or `stands: <reason>`. It fails with what's missing; the PR passes once the description is edited. Strict and plain after two review rounds found ways to hide a record in free Markdown (the redesign rule) |
| Flaky tests | `common/docs/testing/README.md` gains a `## Flaky tests` section and a `Known flaky` table (test, how it fails, since, cause or the spec that fixes it). A flaky test is fixed at its cause or recorded there the day it's seen; CI is never rerun to get past it (spec flow step 6 already says so) |
| No retries | `scripts/check_no_retries.py` in the `common` job: fails on test-runner retry settings above 0 in the stacks' files: Playwright `retries`, Vitest and Jest `retry`/`retryTimes`, Maven Surefire and Failsafe `rerunFailingTestsCount`, Gradle `maxRetries`, `cargo nextest` `retries`. `go test` has no retry setting; a retry loop in a script is out of its reach, and the docs say so |
| More test kinds | `docs/testing/README.md` gains `## Other kinds of tests`: one row each for contract, load, chaos, soak, differential, benchmarks in CI, model-based: what it finds, the sign that it's worth adding, and where its row goes once added |
| Inventory | Rows in `docs/inventory.md` section 17 for each item, sourced from the source project's decisions |

## Acceptance criteria

| ID | Criterion |
| --- | --- |
| AC-01 | A generated project has `docs/review.md` with the depth table (its deep row a placeholder), the order of what to look for, the verification rule, the report table, the after-review steps and the redesign rule; `check_placeholders.py` reports the placeholder until it's filled. |
| AC-02 | The generated `AGENTS.md` spec flow sends every code PR through the review before step 7, makes a finished review with every finding answered a merge condition for both `merge: agent` and `merge: person`, and says findings stay in the description. |
| AC-03 | The PR template has a `## Review` section in the shape `check-review` reads. |
| AC-04 | `guard.py check-review` passes a docs-only PR without a review, and a code PR with a `Reviewed at <sha of the PR>, depth normal` line and every finding answered; it fails a code PR with no line, a sha not in the PR, an unknown depth or a finding left open, naming the problem. Tests cover each against a real git repository. |
| AC-05 | The generated `common` workflow runs `check-review` on pull request opened, edited, reopened and synchronize events, so editing the description reruns it; its job is in the `ci` summary's `needs:`. |
| AC-06 | `check_no_retries.py` fails on each retry setting in the design table, set above 0, and passes the templates as they are; it runs in the `common` job and has tests. |
| AC-07 | `docs/testing/README.md` has the flaky-test rule, the `Known flaky` table and the `Other kinds of tests` table; its Checks table lists `check-review` and `check_no_retries.py`. |
| AC-08 | `docs/inventory.md` section 17 has a row per item; this repository's own `AGENTS.md` and CONTRIBUTING follow the same review rule; the roadmap is ticked; every script test, lint and the generated project's checks pass; CI is green. |

## Out of scope

- Who the reviewer is: any agent or person that didn't write the change; no particular tool.
- Posting the review on GitHub as comments: never (it would post from the repository owner's account).
- Proving a review was actually independent: the check sees the record, not who wrote it.
- Template code for load, chaos, soak or differential tests in each stack: guidance only, since what's worth testing depends on the project.
- License notices: spec 012.

## Dependencies and assumptions

- Specs 001 to 010 merged.
- The source project's D-224 and its review procedure are what this follows, made tool-neutral.

## Open questions

- None left open: the user agreed the four items on 2026-12-17 and confirmed the review check as a CI gate (D-037).
