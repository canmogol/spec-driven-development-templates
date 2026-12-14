# Tasks 009 — CodeQL database upload

Spec: `spec.md` · Plan: `plan.md` · Created: 2026-12-14

Format: `- [ ] T### [P] description (AC-xx)`. `[P]` = can run in parallel with other `[P]` tasks in the same group.

## Group 1 — CodeQL
- [x] T001 [P] Rust test assert messages without the network reply (AC-01)
- [x] T002 [P] `codeql` job: diff-informed analysis off, `upload-database: false` (AC-02)

## Group 2 — Maven wrapper
- [x] T003 Wrapper cache in both setup actions and the `generate` job; four tries with back-off (AC-04)

## Group 3 — Docs
- [x] T004 D-033, Q33, inventory section 15, roadmap item (AC-05)

## Group 4 — Finish
- [x] T005 A `workflow_dispatch` run of `ci` on the branch, green (AC-01, AC-02, AC-03)
- [x] T006 CI green (AC-01 to AC-05)

## Traceability

| AC | Tasks |
| --- | --- |
| AC-01 | T001, T005, T006 |
| AC-02 | T002, T005, T006 |
| AC-03 | T005, T006 |
| AC-04 | T003, T006 |
| AC-05 | T004, T006 |
