# Tasks 007 — More lessons from the To Do app

Spec: `spec.md` · Plan: `plan.md` · Created: 2026-12-14

Format: `- [ ] T### [P] description (AC-xx)`. `[P]` = can run in parallel with other `[P]` tasks in the same group.

## Group 1 — Go
- [x] T001 [P] Backend `route` type, JSON 404, clean paths, tests (AC-01)
- [x] T002 [P] Backend bans and the "fires" tests; CLI module-wide architecture test with a violation table (AC-02)
- [x] T003 [P] Backend settings through a lookup; CLI `Run` with a lookup (AC-04)

## Group 2 — CLI
- [x] T004 Failed writes exit 1 and usage after usage errors, in Go and Rust, tests and `smoke.sh` (AC-07)
- [x] T005 The name in one place per stack, `scripts/name.sh`, the shared scripts and the release job (AC-08)

## Group 3 — Frontend
- [x] T006 [P] CI build for its own origin, `connect-src` check, pinned servers and their test (AC-09)
- [x] T007 [P] Form handler, `test-fetch.ts`, click-then-expect notes (AC-10)

## Group 4 — Parts together
- [x] T008 `serve.sh` and `backend-setup` in every backend stack (AC-06)
- [x] T009 `combined/contract` with `backend.py` and its tests; `combined/backend-frontend`, `combined/backend-cli`; the generator and `check_generated.py` (AC-06)
- [x] T010 Templates CI: `combined` job, lint over `combined/` (AC-06)

## Group 5 — Docs and checks
- [x] T011 [P] `Ready` status in `check_specs.py`, tests, template, AGENTS (AC-03)
- [x] T012 [P] "Remove the sample" tables and their test (AC-05)
- [x] T013 [P] Source project named once; `Source-only`; `check_source_name.py` with tests, in lint (AC-11)
- [x] T014 D-024 to D-031, inventory section 14, roadmap, READMEs, testing rows (AC-12)
- [x] T015 Every stack's generated project checked locally (AC-01, AC-02, AC-04, AC-06, AC-07, AC-08, AC-09, AC-12)

## Group 6 — Finish
- [x] T016 CI green (AC-01 to AC-12)

## Traceability

| AC | Tasks |
| --- | --- |
| AC-01 | T001, T015, T016 |
| AC-02 | T002, T015, T016 |
| AC-03 | T011, T016 |
| AC-04 | T003, T015, T016 |
| AC-05 | T012, T016 |
| AC-06 | T008, T009, T010, T015, T016 |
| AC-07 | T004, T015, T016 |
| AC-08 | T005, T015, T016 |
| AC-09 | T006, T015, T016 |
| AC-10 | T007, T016 |
| AC-11 | T013, T016 |
| AC-12 | T014, T015, T016 |
