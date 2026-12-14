# Plan 008 — CI summary check

Spec: `spec.md` · Status: Done · Created: 2026-12-14

## Approach

- One gate job, `ci`, last in `ci.yml`: `if: always()` so it runs (and fails) when a job it needs fails, instead of
  being skipped, which branch protection would count as a pass.
- The pass rule lives in a tested script, not inline shell: `check_ci_gate.py results` reads `toJSON(needs)`.
- Skips by design are listed, not inferred: `MAY_SKIP: attribution` in the job's `env:`; the lint refuses a name
  there that has no `if:` of its own, so a job can't be waved through by accident.
- The same script's `lint` keeps `needs:` complete; it runs in the `lint` job, with `check_required_checks.py` on the
  root's `.github/required-checks`.
- `protect_branch.py` already reads `.github/required-checks`; unfilled and run as `common/scripts/protect_branch.py`
  it now uses the root's file and `master`, so the templates repository is protected with the same script.

## Constitution check

| Article | Answer | Pass |
| --- | --- | --- |
| I Every item has a source | No template item: the gate is this repository's own CI; the `protect_branch.py` change only applies when it runs unfilled from the templates | — |
| II Nothing private | No addresses, paths or attribution | Yes |
| III Neutral process | A plain script and a workflow job | Yes |
| IV Tested and linted | `scripts/tests/test_check_ci_gate.py`, a new case in `test_protect_branch.py`; ruff, actionlint | Yes |
| V Generated projects work | `generate` and the other jobs unchanged; a generated `protect_branch.py` is filled, so the new branch is dead there and its tests still pass | Yes |
| VI Pinned | The `ci` job's checkout reuses the pinned SHA | Yes |
| VII Spec and green PR | This spec; branch `008-ci-summary-check` | Yes |

## Design

| Piece | Where |
| --- | --- |
| Gate job | `.github/workflows/ci.yml` (`ci`), lint step `ci gate` |
| Gate script and tests | `scripts/check_ci_gate.py`, `scripts/tests/test_check_ci_gate.py` |
| Required check | `.github/required-checks` |
| Templates' own protection | `common/scripts/protect_branch.py`, `common/scripts/tests/test_protect_branch.py` |
| Docs | `CONTRIBUTING.md`, `AGENTS.md`, `product/decisions.md` (D-032), `product/roadmap.md` |

## Checks

- [x] Both script test suites, ruff, actionlint, specs, `check_ci_gate.py lint`, `check_required_checks.py .`
- [x] `python3 -I common/scripts/protect_branch.py --dry-run` requires `ci` on `master`
- [x] CI green, with the `ci` job passing

## Risks

| Risk | Response |
| --- | --- |
| A job added without updating `needs:` escapes the gate | `check_ci_gate.py lint` fails the `lint` job, so `ci` fails too |
| `ci` skipped (and so passing) when a job fails | `if: always()`, checked by the lint |
| A cancelled run (a newer push) shows `ci` red | Expected: the newer run reports its own `ci` |
| The line-based reader misreads an unusual `needs:` form | Inline lists, single names and block lists are tested; anything else fails the lint, never passes it |
