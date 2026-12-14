# Tasks 006 — Lessons from the To Do app

Spec: `spec.md` · Plan: `plan.md` · Created: 2026-12-14

Format: `- [ ] T### [P] description (AC-xx)`. `[P]` = can run in parallel with other `[P]` tasks in the same group.

## Group 1 — Checks
- [x] T001 [P] `check_specs.py`: Draft with only `spec.md`, strict Pass past Draft, tests; `common/AGENTS.md` (AC-03)
- [x] T002 [P] `check_toolchains.py`: Maven within its major line, test first (AC-11)
- [x] T003 [P] `protect_branch.py --verify`, the guard allowing it, tests; Phase 0 items and gate, agent settings and changelog wording (AC-10)

## Group 2 — Generator
- [x] T004 `--into` with its merge rules and refusals, the "Next:" output, tests (AC-01)
- [x] T005 `--repo`, `--cli-name`, `{{REPO}}` and `{{CLI_NAME}}` in the stacks, Go module paths, tests (AC-02)
- [x] T006 Row merge for three fragments, placeholder rows dropped, threat IDs, display names, `{{PARTS_CHECKS}}`, Dependabot action folders, tests (AC-07, AC-09)
- [x] T007 Placeholder detection in `check_generated.py`; `check_placeholders.py` with tests, in the common CI job (AC-08)

## Group 3 — Stacks
- [x] T008 [P] Frontend: same origin, dev and preview proxy, CSP `'self'`, browser check through the proxy, budget, README (AC-04)
- [x] T009 [P] Backends: `HOST` with tests in all four stacks (AC-05)
- [x] T010 [P] CLI: `apiclient` in the three architecture rules (AC-06)
- [x] T011 [P] Every stack's `threat-model.md` and `tech-stack.md`; testing rows renamed (AC-07, AC-09)
- [x] T012 Workflow layout, `frontend/check.sh`, `cli/check.sh`, Go backend `tidy -diff` and govulncheck, Dependabot groups (AC-09)

## Group 4 — CI and docs
- [x] T013 Templates CI: `fullstack` job, CodeQL workflow names, `check.sh` calls, placeholders step (AC-01, AC-04, AC-09)
- [x] T014 D-016 to D-023, inventory section 13, roadmap, README, CONTRIBUTING, AGENTS (AC-12)
- [x] T015 Every stack's generated project checked locally (AC-04, AC-05, AC-06, AC-09, AC-12)

## Group 5 — Finish
- [ ] T016 CI green (AC-01 to AC-12)

## Traceability

| AC | Tasks |
| --- | --- |
| AC-01 | T004, T013, T016 |
| AC-02 | T005, T016 |
| AC-03 | T001, T016 |
| AC-04 | T008, T013, T015, T016 |
| AC-05 | T009, T015, T016 |
| AC-06 | T010, T015, T016 |
| AC-07 | T006, T011, T016 |
| AC-08 | T007, T016 |
| AC-09 | T006, T011, T012, T013, T015, T016 |
| AC-10 | T003, T016 |
| AC-11 | T002, T016 |
| AC-12 | T014, T015, T016 |
