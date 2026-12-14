# Tasks 002 — Backend stack templates

Spec: `spec.md` · Plan: `plan.md` · Created: 2026-12-14

Format: `- [ ] T### [P] description (AC-xx)`. `[P]` = can run in parallel with other `[P]` tasks in the same group.

## Group 1 — Stacks
- [x] T001 [P] `backend/java`: Spring Boot app, tests, ArchUnit, pom checks, `check.sh` (AC-01)
- [x] T002 [P] `backend/go`: server, tests, fuzz, architecture test, tools, `check.sh` (AC-02)
- [x] T003 [P] `backend/typescript`: Hono app, Node entry, lint rules, tests, `check.sh` (AC-03)
- [x] T004 [P] `backend/rust`: axum app, tests, clippy rules, `deny.toml`, `check.sh` (AC-04)
- [x] T005 Workflows, Dependabot entries, required checks and testing rows for each stack (AC-05)

## Group 2 — Branch protection and merging
- [x] T006 `protect_branch.py`, `required-checks`, `check_required_checks.py` and their tests; AGENTS.md section (AC-06)
- [x] T007 Guard rules for branch protection and `merge: person`, with tests (AC-07)
- [x] T008 Generator: `master` default, `--merge`, required-checks rule; tests for every backend (AC-08)

## Group 3 — Docs and template CI
- [x] T009 Template CI lint, pins and `generate (backend-STACK)` entries; Dependabot for the templates (AC-09)
- [x] T010 Decisions D-008 to D-011, inventory, READMEs, roadmap (AC-09)
- [x] T011 CI green (AC-01 to AC-09)

## Traceability

| AC | Tasks |
| --- | --- |
| AC-01 | T001, T011 |
| AC-02 | T002, T011 |
| AC-03 | T003, T011 |
| AC-04 | T004, T011 |
| AC-05 | T005, T011 |
| AC-06 | T006, T011 |
| AC-07 | T007, T011 |
| AC-08 | T008, T011 |
| AC-09 | T009, T010, T011 |
