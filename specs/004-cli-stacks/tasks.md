# Tasks 004 — CLI stack templates

Spec: `spec.md` · Plan: `plan.md` · Created: 2026-12-14

Format: `- [ ] T### [P] description (AC-xx)`. `[P]` = can run in parallel with other `[P]` tasks in the same group.

## Group 1 — Shared pieces
- [x] T001 `smoke.sh` with the command-line contract (AC-01)
- [x] T002 `install.sh`, `package.sh`, `release-version.sh`, `release-check.sh` with the stand-in `gh` (AC-05)
- [x] T003 `cli.yml`, `cli-release.yml`, `cli-nightly.yml`, release docs (AC-04, AC-06, AC-07)

## Group 2 — Stacks
- [x] T004 [P] Go: cobra, tests, fuzz, architecture test, scripts, setup action, Dependabot (AC-01, AC-02, AC-03, AC-04, AC-07)
- [x] T005 [P] Rust: clap, tests, clippy and cargo-deny config, scripts, setup action, Dependabot (AC-01, AC-02, AC-03, AC-04, AC-07)
- [x] T006 [P] Java: picocli, JUnit and ArchUnit, Maven wrapper and checks, native build, scripts, setup action, Dependabot (AC-01, AC-02, AC-03, AC-04, AC-07)

## Group 3 — Generator and CI
- [x] T007 `_shared/` and `.github/actions/` placement, `check_generated.py`, tests (AC-08)
- [x] T008 Templates CI: lint and pins of the CLI files, `cli` job per stack, Dependabot directories (AC-09)

## Group 4 — Docs
- [x] T009 `testing.md` rows, inventory, D-008, roadmap, CLI READMEs (AC-10)
- [ ] T010 CI green (AC-01 to AC-10)

## Traceability

| AC | Tasks |
| --- | --- |
| AC-01 | T001, T004, T005, T006, T010 |
| AC-02 | T004, T005, T006, T010 |
| AC-03 | T004, T005, T006, T010 |
| AC-04 | T003, T004, T005, T006, T010 |
| AC-05 | T002, T010 |
| AC-06 | T003, T010 |
| AC-07 | T003, T004, T005, T006, T010 |
| AC-08 | T007, T010 |
| AC-09 | T008, T010 |
| AC-10 | T009, T010 |
