# Tasks 008 — CI summary check

Spec: `spec.md` · Plan: `plan.md` · Created: 2026-12-14

Format: `- [ ] T### [P] description (AC-xx)`. `[P]` = can run in parallel with other `[P]` tasks in the same group.

## Group 1 — Gate
- [x] T001 `scripts/check_ci_gate.py` `results` and `lint`, with tests (AC-01, AC-02)
- [x] T002 The `ci` job and the `ci gate` lint step in `ci.yml` (AC-01, AC-02)

## Group 2 — Protection
- [x] T003 `.github/required-checks`; `protect_branch.py` unfilled from the templates; its test; the dry run (AC-03)

## Group 3 — Docs
- [x] T004 D-032, Q32, roadmap item, `CONTRIBUTING.md` and `AGENTS.md` (AC-04)

## Group 4 — Finish
- [ ] T005 CI green (AC-01 to AC-04)

## Traceability

| AC | Tasks |
| --- | --- |
| AC-01 | T001, T002, T005 |
| AC-02 | T001, T002, T005 |
| AC-03 | T003, T005 |
| AC-04 | T004, T005 |
