# Tasks 003 — Frontend stack template

Spec: `spec.md` · Plan: `plan.md` · Created: 2026-12-14

Format: `- [ ] T### [P] description (AC-xx)`. `[P]` = can run in parallel with other `[P]` tasks in the same group.

## Group 1 — The app
- [x] T001 `package.json` with exact versions, `package-lock.json`, `.npmrc`, `.nvmrc`, tsconfigs, ESLint and Prettier config (AC-01)
- [x] T002 Page, API client and URL setting with Vitest, Testing Library and fast-check tests (AC-02)
- [x] T003 CSP meta tag and preview headers, `check-dist.ts` with its tests, README CSP section (AC-03)
- [x] T004 Playwright config and checks: widths, error state, axe, headers, CSP; README browsers section (AC-04)

## Group 2 — CI
- [x] T005 `frontend.yml`: checks, build, browser checks with cached browsers and failure artifacts, audit, CodeQL; Dependabot entry (AC-05)

## Group 3 — Generator
- [x] T006 Place a stack's workflows, Dependabot entries, testing rows and README; `check_generated.py` stack files; tests (AC-06)

## Group 4 — Docs and template CI
- [x] T007 `testing.md` rows, inventory rows, type and repository READMEs (AC-07)
- [x] T008 Template CI: lint and pin the stack workflow, `frontend` generate entry running the checks and browser checks (AC-07)
- [ ] T009 CI green (AC-01 to AC-07)

## Traceability

| AC | Tasks |
| --- | --- |
| AC-01 | T001, T009 |
| AC-02 | T002, T009 |
| AC-03 | T003, T009 |
| AC-04 | T004, T009 |
| AC-05 | T005, T009 |
| AC-06 | T006, T009 |
| AC-07 | T007, T008, T009 |
