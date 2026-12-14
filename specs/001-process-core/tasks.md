# Tasks 001 — Process core

Spec: `spec.md` · Plan: `plan.md` · Created: 2026-12-14

Format: `- [ ] T### [P] description (AC-xx)`. `[P]` = can run in parallel with other `[P]` tasks in the same group.

## Group 1 — Inventory
- [x] T001 `docs/inventory.md`: eight areas, one row per item, bucket and destination (AC-01)
- [x] T002 `scripts/count_inventory.py` and its tests, the real inventory included (AC-01)

## Group 2 — This repository's process
- [x] T003 `AGENTS.md`, `CLAUDE.md`, `CONTRIBUTING.md`, `README.md` (AC-02)
- [x] T004 `product/constitution.md`, `product/roadmap.md`, `product/decisions.md` (AC-02)

## Group 3 — Common core
- [x] T005 `common/AGENTS.md` with the spec flow written out, `common/CLAUDE.md` (AC-03)
- [x] T006 [P] `common/product/` skeletons and `common/specs/000-template/` (AC-03)
- [x] T007 [P] `common/docs/testing/README.md`, `common/docs/threat-model.md`, `CONTRIBUTING.md`, `SECURITY.md`, `CHANGELOG.md`, PR template, Dependabot (AC-03)
- [x] T008 [P] `check_action_pins.py` and its tests (AC-04)
- [x] T009 [P] `guard.py`, `.githooks/`, `agent-settings.json` and their tests (AC-05)
- [x] T010 [P] `check_lockfiles.py`, `check_specs.py` and their tests (AC-06)
- [x] T011 `common/.github/workflows/ci.yml` (AC-07)

## Group 4 — Layout and generator
- [x] T012 Type and stack READMEs (AC-08)
- [x] T013 `scripts/new-project.sh`, `new_project.py`, `check_generated.py` and their tests (AC-09)

## Group 5 — Template CI and checks
- [x] T014 `.github/workflows/ci.yml`, the linters action, Dependabot (AC-10)
- [x] T015 Search the tree for addresses, home paths, machine names, tokens, assistant and model vendor names (AC-11)
- [ ] T016 CI green (AC-04 to AC-10)

## Traceability

| AC | Tasks |
| --- | --- |
| AC-01 | T001, T002 |
| AC-02 | T003, T004 |
| AC-03 | T005, T006, T007 |
| AC-04 | T008, T016 |
| AC-05 | T009, T016 |
| AC-06 | T010, T016 |
| AC-07 | T011, T016 |
| AC-08 | T012, T016 |
| AC-09 | T013, T016 |
| AC-10 | T014, T016 |
| AC-11 | T015 |
