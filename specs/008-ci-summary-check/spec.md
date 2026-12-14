# Spec 008 — CI summary check

Status: Done · Phase: P1 · Created: 2026-12-14

## Summary

The user asked for branch protection on this repository. Its CI has eight jobs, three of them matrices with
expanded names (`generate (java)`, `cli (go)`, ...), and one (`attribution`) skipped by design on pushes and on
Dependabot's pull requests. Requiring each check by name would break whenever a job or matrix entry is added or
renamed. This spec adds one summary job, `ci`, that needs every other job and passes only when each passed; a lint
check that fails when a job is missing from its `needs:`; and `.github/required-checks` naming `ci` alone, so the
existing `protect_branch.py` can require it. A developer turns protection on; no agent does (D-011).

## Roadmap items

- One `ci` check that needs every CI job, required on `master` by branch protection

## User stories

| ID | Story | From |
| --- | --- | --- |
| — | A maintainer protects `master` with one required check that a new CI job can't escape | User request, 2026-12-14 |

## Acceptance criteria

| ID | Criterion |
| --- | --- |
| AC-01 | `.github/workflows/ci.yml` has a job `ci` (name `ci`) with `if: always()` that needs every other job of the workflow and fails unless each needed job's result is `success`; `skipped` passes only for a job in its `MAY_SKIP` list (`attribution`), and `failure`, `cancelled` or any other skip fails it (`scripts/check_ci_gate.py results`, `ResultsTest`). |
| AC-02 | `scripts/check_ci_gate.py lint`, run in the `lint` job, fails when a job is missing from `ci`'s `needs:`, when `needs:` names no job, when `ci` lacks `if: always()`, and when `MAY_SKIP` names a job `ci` doesn't need or one with no `if:` of its own; it passes on this repository's `ci.yml` (`LintTest`). |
| AC-03 | `.github/required-checks` at the root names `ci` only; `common/scripts/check_required_checks.py .` passes on it in the `lint` job; `python3 -I common/scripts/protect_branch.py --dry-run`, run from the templates repository, prints a PUT to `branches/master/protection` requiring `ci` alone (`test_unfilled_in_the_templates_repository_it_protects_master_with_the_root_checks`). A generated project's copy behaves as before. |
| AC-04 | D-032 records the choice; the roadmap has the item; `CONTRIBUTING.md` lists the `ci` job and says how a developer turns protection on: `git pull --ff-only`, `--dry-run`, without flags, then `--verify`. |

## Out of scope

- Turning protection on: the user runs the script (D-011); no agent calls a branch-protection API.
- A summary job in generated projects: their checks are spread over several workflows (`ci.yml`, `backend.yml`,
  ...), each job already listed in their `.github/required-checks`.
- Requiring the branch to be up to date before merging (`strict`): unchanged from `protect_branch.py`'s default.

## Dependencies and assumptions

- Specs 001 to 007 merged.
- GitHub reports a job's check under its `name:`; a job whose `if:` is false reports `skipped`, which branch
  protection counts as passing, so `ci` itself must never be skipped (hence `if: always()`).

## Open questions

- None left open.
