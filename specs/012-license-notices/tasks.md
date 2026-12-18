# Tasks 012 — License notices from the build

Spec: `spec.md` · Plan: `plan.md` · Created: 2026-12-18

Format: `- [ ] T### [P] description (AC-xx)`. `[P]` = can run in parallel with other `[P]` tasks in the same group.

## Group 1 — Records first
- [x] T001 Inventory section 18, one row per item, and the totals (AC-05)

## Group 2 — The script
- [x] T002 Tests for license expressions, known texts, the allowlist, exceptions, the output and `main` (`check` on a changed, missing and no longer shipped file; `update` removing stale files), then `common/scripts/third_party_notices.py` (AC-01, AC-02, AC-03)
- [x] T003 Tests of each reader against small real Go, cargo and npm projects and a stand-in Maven, showing a new dependency changes the output (AC-01, AC-03)
- [x] T004 [P] `common/config/license-allowlist.json` and the SPDX texts in `common/config/license-texts/` (AC-02, AC-03)
- [x] T005 [P] `check_placeholders.py` and `check_generated.py` skip the copied third-party texts, with tests (AC-01)

## Group 3 — The stacks
- [x] T006 Each stack's `third-party-notices.json`, and its notices written from a generated project and copied back (AC-01, AC-02)
- [x] T007 Each part's `check.sh` runs `check`; the Java CLI's POM pins the dependency plugin; Prettier skips the copied texts (AC-01, AC-03)
- [x] T008 [P] CLI: `package.sh` packs the notices, `release-check.sh` checks the archive's files and links and the doc folder, `install.sh --doc-dir`, the release workflow checks the notices before building (AC-04)
- [x] T009 [P] Frontend: the Vite plugin, `check-dist` and a browser check serve `/third-party-notices.md` with its linked files (AC-04)

## Group 4 — Docs and finish
- [ ] T010 Stack READMEs, `common/CONTRIBUTING.md`, the testing and tech-stack fragments, this repository's `CONTRIBUTING.md` and `AGENTS.md`, roadmap (AC-05)
- [ ] T011 Every script test, lint, generated project and stack check that has its toolchain here (AC-01 to AC-05)
- [ ] T012 CI green (AC-01 to AC-05)

## Traceability

| AC | Tasks |
| --- | --- |
| AC-01 | T002, T003, T005, T006, T007, T011, T012 |
| AC-02 | T002, T004, T006, T011, T012 |
| AC-03 | T002, T003, T004, T007, T011, T012 |
| AC-04 | T008, T009, T011, T012 |
| AC-05 | T001, T010, T011, T012 |
