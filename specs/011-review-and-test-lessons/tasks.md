# Tasks 011 — Independent review and testing lessons

Spec: `spec.md` · Plan: `plan.md` · Created: 2026-12-18

Format: `- [ ] T### [P] description (AC-xx)`. `[P]` = can run in parallel with other `[P]` tasks in the same group.

## Group 1 — Records first
- [x] T001 Inventory section 17, one row per item, and the totals (AC-08)

## Group 2 — The review
- [x] T002 [P] `common/docs/review.md`: who, depth table with the placeholder deep row, order, verification, report, after, redesign rule; a test that `check_placeholders.py` reports the deep row (AC-01)
- [x] T003 [P] The PR template's `## Review` section, here and in `common/` (AC-03)
- [x] T004 Tests for `guard.py check-review` against real git repositories, then the command (AC-04)
- [x] T005 The `review` step in the generated `common` job; the `review` job in this repository's `ci` `needs:` (AC-05)
- [x] T006 `common/AGENTS.md` steps 6 and 7 and the rules table, `common/CONTRIBUTING.md`; this repository's `AGENTS.md` and `CONTRIBUTING.md` (AC-02, AC-08)

## Group 3 — Tests
- [x] T007 Tests for `check_no_retries.py`, then the script; run in the generated `common` job, here and on generated projects (AC-06)
- [x] T008 `docs/testing/README.md`: Checks rows, flaky-test rule, `Known flaky`, `Other kinds of tests` (AC-07)

## Group 4 — Finish
- [x] T009 Every script test, lint and the generated projects' checks locally; roadmap ticked (AC-01 to AC-08)
- [ ] T010 CI green (AC-01 to AC-08)

## Traceability

| AC | Tasks |
| --- | --- |
| AC-01 | T002, T009, T010 |
| AC-02 | T006, T009, T010 |
| AC-03 | T003, T004, T010 |
| AC-04 | T004, T009, T010 |
| AC-05 | T005, T010 |
| AC-06 | T007, T009, T010 |
| AC-07 | T008, T010 |
| AC-08 | T001, T006, T009, T010 |
