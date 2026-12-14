# Plan 009 — CodeQL database upload

Spec: `spec.md` · Status: In progress · Created: 2026-12-14

## Approach

- Fix the finding at its source, the Rust test, rather than excluding tests from analysis: a generated project's
  own CodeQL workflow would raise the same alert.
- Make the templates' gate see what master sees: diff-informed analysis off in the `codeql` job only, by the
  action's documented environment override.
- `upload-database: false` because the job uploads nothing by design; giving it `security-events: write` instead
  would upload the generated projects' databases into this repository's code scanning.
- Cache the wrapper's Maven release where the setup actions already cache Maven's repository; keep the retry, with
  a longer back-off.

## Constitution check

| Article | Answer | Pass |
| --- | --- | --- |
| I Every item has a source | Inventory section 15, one row for the wrapper cache | Yes |
| II Nothing private | No addresses, paths or attribution | Yes |
| III Neutral process | Workflow settings and shell | Yes |
| IV Tested and linted | shellcheck and actionlint on the changed files; the Rust test runs in `generate (backend-rust)` | Yes |
| V Generated projects work | `generate`, `cli`, `codeql` and `combined` jobs | Yes |
| VI Pinned | The cache steps reuse the pinned `actions/cache` SHA | Yes |
| VII Spec and green PR | This spec; branch `009-codeql-upload` | Yes |

## Design

| Piece | Where |
| --- | --- |
| Rust test messages | `backend/rust/tests/http.rs` |
| Full analysis, no database upload | `.github/workflows/ci.yml` (`codeql` job) |
| Wrapper cache | `backend/java/.github/actions/backend-setup/action.yml`, `cli/java-graalvm/.github/actions/cli-setup/action.yml`, `ci.yml` (`generate`) |
| Wrapper retry | `backend/java/check.sh`, `cli/java-graalvm/scripts/check.sh`, `cli/java-graalvm/scripts/nightly.sh` |
| Docs | `product/decisions.md` (D-033), `product/roadmap.md`, `docs/inventory.md` |

## Checks

- [x] Both script test suites, shellcheck, actionlint, action pins, specs, inventory totals
- [ ] A `workflow_dispatch` run of `ci` on the branch, every `codeql` job green
- [ ] CI green on the pull request

## Risks

| Risk | Response |
| --- | --- |
| Full analysis on PRs is slower | Same queries as master's push run, which already ran them; minutes at most |
| A stale wrapper cache | Keyed on the properties file, which holds the version and SHA-256 |
