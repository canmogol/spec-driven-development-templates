# Tasks 005 — Follow-up fixes

Spec: `spec.md` · Plan: `plan.md` · Created: 2026-12-14

Format: `- [ ] T### [P] description (AC-xx)`. `[P]` = can run in parallel with other `[P]` tasks in the same group.

## Group 1 — Stacks
- [x] T001 [P] Java CLI: osv-scanner on the CycloneDX list, no `NVD_API_KEY`, Maven download retry, docs (AC-01)
- [x] T002 [P] Frontend `.github/required-checks`, the `on:`-only paths filter, tests (AC-02)

## Group 2 — Checks
- [x] T003 `check_toolchains.py` with stand-in feed tests, the common and templates `toolchains` workflows, testing row (AC-03)
- [x] T004 `codeql_job.py` with tests, the `codeql` matrix job (AC-04)

## Group 3 — Docs
- [x] T005 README, CONTRIBUTING, Dependabot folders (AC-05)
- [x] T006 Default branch checked (AC-06)
- [x] T007 D-013 to D-015, inventory section 12, roadmap (AC-07)

## Group 4 — From the To Do app
- [x] T009 `check-dist.ts` end-tag regex, regression tests first; the `codeql` job fails on findings (AC-08, AC-04)
- [x] T010 `check_required_checks.py` reads only `on.pull_request` filters, with a test (AC-02)

## Group 5 — Finish
- [x] T008 CI green, CodeQL times recorded (AC-01 to AC-08)

## Traceability

| AC | Tasks |
| --- | --- |
| AC-01 | T001, T008 |
| AC-02 | T002, T010, T008 |
| AC-03 | T003, T008 |
| AC-04 | T004, T009, T008 |
| AC-05 | T005, T008 |
| AC-06 | T006, T008 |
| AC-07 | T007, T008 |
| AC-08 | T009, T008 |
