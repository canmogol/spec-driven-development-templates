# Tasks 010 — Backend hardening

Spec: `spec.md` · Plan: `plan.md` · Created: 2026-12-15

Format: `- [ ] T### [P] description (AC-xx)`. `[P]` = can run in parallel with other `[P]` tasks in the same group.

## Group 1 — Timeouts
- [x] T001 [P] Go: write and idle settings, `newServer`, real-server tests (AC-01)
- [x] T002 [P] TypeScript: read, write and idle settings, `src/node-server.ts`, real-server tests, lint and Stryker globs (AC-02)
- [x] T003 [P] Rust: read and write settings, `server::serve` on hyper, the write deadline, tests (AC-03)
- [x] T004 [P] Java: connection and idle settings handed to Tomcat, `ServerLimitsTest` (AC-04)

## Group 2 — The `Host` check
- [x] T005 [P] Go, TypeScript, Rust and Java: `ALLOWED_HOSTS` with its default and refusals, the 421 check first, tests (AC-05, AC-06)
- [x] T006 The contract example, replayed against every backend (AC-07)

## Group 3 — Small items and docs
- [x] T007 [P] Go "Persisting" note, `DefaultHost` and `DefaultPort` (AC-08)
- [x] T008 READMEs, testing, threat-model and tech-stack rows, D-034 and D-035, inventory section 16, roadmap (AC-04, AC-09)
- [x] T009 Every backend stack's checks and the repository's tests and lints, locally (AC-01 to AC-07, AC-09)

## Group 4 — Finish
- [x] T010 CI green (AC-01 to AC-09)

## Traceability

| AC | Tasks |
| --- | --- |
| AC-01 | T001, T009, T010 |
| AC-02 | T002, T009, T010 |
| AC-03 | T003, T009, T010 |
| AC-04 | T004, T008, T009, T010 |
| AC-05 | T005, T009, T010 |
| AC-06 | T005, T009, T010 |
| AC-07 | T006, T009, T010 |
| AC-08 | T007, T010 |
| AC-09 | T008, T009, T010 |
