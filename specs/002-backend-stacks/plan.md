# Plan 002 — Backend stack templates

Spec: `spec.md` · Status: Done · Created: 2026-12-14

## Approach

- Each `backend/STACK/` is a working project that builds in place; spec 003's placement rule copies it to the
  project's `backend/`, its workflows to `.github/workflows/`, its Dependabot entries and testing rows into the
  common files. This spec adds one rule: `.github/required-checks` names are appended.
- One `check.sh` per stack holds every PR check; the project's `backend.yml` and the templates' CI both run it, so they
  can't drift.
- Heavier checks (vulnerability scans, fuzzing, mutation) live in `backend-nightly.yml`; the scan also runs on PRs
  that change the manifests. CodeQL is its own workflow, not required (private repositories may lack code scanning).
- Branch protection is a Python script driving `gh api` with the body on stdin; `{owner}/{repo}` is left to `gh`.
  The agent hook keeps it a developer's job.

## Constitution check

| Article | Answer | Pass |
| --- | --- | --- |
| I Every item has a source | Inventory rows marked done, new ones in section 10 | Yes |
| II Nothing private | No addresses but `example.invalid`, no paths, no tokens, no attribution | Yes |
| III Neutral process | `merge:` and branch protection are plain text and scripts; no plugin | Yes |
| IV Tested and linted | `protect_branch.py`, `check_required_checks.py`, guard and generator changes have tests; shellcheck, actionlint, ruff clean | Yes |
| V Generated projects work | CI generates each backend and runs its `check.sh` | Yes |
| VI Pinned | Actions by SHA; Maven by SHA-256; lockfiles; exact versions; osv-scanner by SHA-256; install-action checks its tools | Yes |
| VII Spec and green PR | This spec; branch `002-backend-stacks`; the lead merges | Yes |

## Design

| Piece | Where |
| --- | --- |
| Java | `backend/java/`: `pom.xml`, `mvnw`, `.mvn/`, `src/` |
| Go | `backend/go/`: `go.mod`, `cmd/server`, `internal/{api,config,archtest}` |
| TypeScript | `backend/typescript/`: `src/{app,config,node}.ts`, `test/`, `eslint.config.js` |
| Rust | `backend/rust/`: `src/{lib,config,main}.rs`, `tests/http.rs`, `clippy.toml`, `deny.toml` |
| Workflows | `backend/*/.github/workflows/backend{,-nightly,-codeql}.yml` |
| Branch protection | `common/scripts/protect_branch.py`, `common/.github/required-checks`, `common/scripts/check_required_checks.py` |
| Merge setting | `common/AGENTS.md` Settings, `common/product/decisions.md` D-002, `common/scripts/guard.py` |
| Generator | `scripts/new_project.py` (`--merge`, `master`, required checks) |

## Checks

1. Each stack's `check.sh` in a generated project, locally.
2. `govulncheck`, `npm audit`, `cargo deny`, osv-scanner, Stryker, cargo-mutants and PIT once, locally.
3. Script tests, shellcheck, actionlint, ruff, pins, lockfiles, specs, inventory totals.
4. CI green.

## Risks

- Toolchain releases move fast; Dependabot keeps the manifests current but not `rust-toolchain.toml`, `.nvmrc`, the
  Go directive or the Maven wrapper's version.
