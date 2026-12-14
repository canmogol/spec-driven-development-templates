# Plan 005 — Follow-up fixes

Spec: `spec.md` · Status: In progress · Created: 2026-12-14

## Approach

- Java CLI: the same scan as `backend/java` (CycloneDX list, osv-scanner), but inside `scripts/nightly.sh` so the
  shared `cli-nightly.yml` stays stack-neutral; the binary is pinned per architecture and checked before it is moved
  into place.
- Frontend: a `required-checks` file like the other types. It exposed a bug: `check_required_checks.py` took the
  CodeQL step's `paths:` config for a trigger filter; it now reads filters from the `on:` block only.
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
- [ ] CI green

## CodeQL times

| Row | Time |
| --- | --- |
| (recorded from the first CI run) | |

## Risks

| Risk | Response |
| --- | --- |
| A feed changes its format | The toolchain is "unknown", reported nightly; the parser is one function per feed |
| CodeQL rows slow the PR | Times recorded here; move the job off pull requests if it becomes the slowest |
