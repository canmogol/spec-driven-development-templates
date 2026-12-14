# Plan 005 — Follow-up fixes

Spec: `spec.md` · Status: In progress · Created: 2026-12-14

## Approach

- Java CLI: the same scan as `backend/java` (CycloneDX list, osv-scanner), but inside `scripts/nightly.sh` so the
  shared `cli-nightly.yml` stays stack-neutral; the binary is pinned per architecture and checked before it is moved
  into place.
- Frontend: a `required-checks` file like the other types. It exposed a bug: `check_required_checks.py` took the
  CodeQL step's `paths:` config for a trigger filter; it now reads filters under `on.pull_request` only.
- The first `codeql` run found the To Do app's `js/bad-tag-filter` alert in `check-dist.ts`; the job now fails on
  any finding, and the regex ends a script tag as browsers do.
- Toolchains: one stdlib script, one feed per toolchain, fetched at most once per run; feeds can be pointed elsewhere
  with `--feed NAME=URL`, which the tests use with file:// stand-ins. Only a pin that is behind fails; an unknown
  feed is reported. Nightly workflow only, in `common/` and in this repository.
- CodeQL: the job reads the generated workflow rather than copying its settings, so the proof can't drift; a step
  the reader doesn't know fails the row.

## Constitution check

| Article | Answer | Pass |
| --- | --- | --- |
| I Every item has a source | Inventory section 12, and the edited known-vulnerability row | Yes |
| II Nothing private | No addresses but `example.invalid`, no home paths, no attribution | Yes |
| III Neutral process | Plain scripts and workflows | Yes |
| IV Tested and linted | `test_check_toolchains.py`, `test_codeql_job.py`, new cases for the required checks and the generator; ruff, shellcheck, actionlint | Yes |
| V Generated projects work | `generate`, `cli` and the new `codeql` jobs | Yes |
| VI Pinned | osv-scanner by SHA-256 per architecture; actions by SHA | Yes |
| VII Spec and green PR | This spec; branch `005-follow-ups` | Yes |

## Design

| Piece | Where |
| --- | --- |
| Java CLI scan | `cli/java-graalvm/pom.xml`, `scripts/nightly.sh`, `scripts/check.sh`, `cli/_shared/.github/workflows/cli-nightly.yml` |
| Frontend required check | `frontend/react-vite/.github/required-checks`, `common/scripts/check_required_checks.py` |
| Toolchain check | `common/scripts/check_toolchains.py`, `common/.github/workflows/toolchains.yml`, `.github/workflows/toolchains.yml` |
| CodeQL proof | `scripts/codeql_job.py`, `.github/workflows/ci.yml` (`codeql`) |
| Docs | `README.md`, `CONTRIBUTING.md`, `common/CONTRIBUTING.md`, testing rows, inventory, decisions, roadmap |

## Checks

- [x] Both script test suites, ruff, shellcheck, actionlint, action pins, inventory totals, specs
- [x] `check_toolchains.py` against the live feeds: every stack current on 2026-12-14
- [x] The generated Java CLI's `nightly.sh` run locally: PIT, osv-scanner (15 packages, no issues), native report
- [x] CI green

## CodeQL times

First CI run (PR 7), each row from start to finish. The whole run took about 6.5 minutes; the slowest rows of
`cli` and `generate` take 2 to 2.5 minutes, so the `codeql` rows (8 more runners) don't lengthen it and stay on pull
requests.

| Row | Time | Findings |
| --- | --- | --- |
| backend/java | 2:02 | 0 |
| backend/go | 1:12 | 0 |
| backend/typescript | 0:55 | 0 |
| backend/rust | 2:15 | 0 |
| frontend/react-vite | 0:59 | 1 (`js/bad-tag-filter` in `check-dist.ts`, fixed by T009) |
| cli/go | 1:15 | 0 |
| cli/rust | 2:41 | 0 |
| cli/java-graalvm | 1:31 | 0 |

## Risks

| Risk | Response |
| --- | --- |
| A feed changes its format | The toolchain is "unknown", reported nightly; the parser is one function per feed |
| CodeQL rows slow the PR | Times recorded here; move the job off pull requests if it becomes the slowest |
