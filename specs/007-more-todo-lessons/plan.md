# Plan 007 — More lessons from the To Do app

Spec: `spec.md` · Status: In progress · Created: 2026-12-14

## Approach

- Parts together without per-pair code: every backend stack starts the same way (`backend/serve.sh`) and installs
  its toolchain the same way (`backend-setup`), so one set of `combined/` files works with any backend.
- The contract replay is HTTP, so one Python standard-library script covers every backend stack; it also starts the
  backend for the CLI smoke run. Examples match error messages with `"$any"`, since stacks word them differently.
- Go fixes stay in Go where the other stacks' frameworks already behave (unset vs empty, usage text, error shapes).
- The CLI's name stays where each toolchain wants it (Go constant, Cargo package, pom property); a small `name.sh`
  per stack reads it so the shared scripts don't repeat it.
- The sample list is a README table checked by a test, not code markers.

## Constitution check

| Article | Answer | Pass |
| --- | --- | --- |
| I Every item has a source | Inventory section 14, one row per new item, the left-out OpenAPI file included | Yes |
| II Nothing private | No addresses but `example.invalid`, no home paths, no attribution; the source project's name kept out of the templates by a check | Yes |
| III Neutral process | Plain scripts and docs | Yes |
| IV Tested and linted | New cases in the Go, Rust, Java and frontend tests, `test_new_project.py`, `test_check_specs.py`; new `test_backend.py`, `test_check_source_name.py`; ruff, shellcheck, actionlint | Yes |
| V Generated projects work | `generate`, `cli`, `fullstack` and the new `combined` job; every stack's checks run locally on its generated project | Yes |
| VI Pinned | No new action or tool; the new workflows reuse pinned SHAs | Yes |
| VII Spec and green PR | This spec; branch `007-more-todo-lessons` | Yes |

## Design

| Piece | Where |
| --- | --- |
| Go routing, settings, bans | `backend/go/internal/api/`, `internal/config/`, `internal/archtest/` |
| Go CLI | `cli/go/internal/cli/cli.go`, `architecture_test.go`, `main.go` |
| CLI output and name | `cli/*/scripts/name.sh`, `cli/rust/src/main.rs`, `cli/java-graalvm/pom.xml`, `cli/_shared/scripts/`, `cli/_shared/.github/workflows/cli-release.yml` |
| Backends' start and setup | `backend/*/serve.sh`, `backend/*/.github/actions/backend-setup/` |
| Combined folders | `combined/`, `scripts/new_project.py` (`COMBINED`), `scripts/check_generated.py` |
| Frontend | `scripts/servers.ts`, `vite.config.ts`, `playwright.config.ts`, `scripts/check-dist.ts`, `src/App.tsx`, `src/test-fetch.ts`, `frontend.yml` |
| Specs | `common/scripts/check_specs.py`, `common/AGENTS.md`, the spec template |
| Sample tables | Every stack README, `scripts/tests/test_new_project.py` |
| Source name | `docs/inventory.md`, `scripts/count_inventory.py`, `scripts/check_source_name.py` |
| CI | `.github/workflows/ci.yml`: `combined` job, lint over `combined/`, the source-name check |

## Checks

- [x] Both script test suites, the combined script tests, ruff, shellcheck, actionlint, action pins, inventory totals, specs
- [x] Generated projects, locally: `backend/check.sh` for Go, TypeScript, Rust and Java; `cli/check.sh` for Go and
  Rust; `./mvnw verify` for the Java CLI; `frontend/check.sh` with the browser checks
- [x] Contract replay against every backend stack; the page and the Go CLI against the Go backend
- [ ] CI green

## Risks

| Risk | Response |
| --- | --- |
| A backend stack starts slowly (Java) and the replay times out | `backend.py` waits up to 120 s for `/health`; Playwright's `webServer` 300 s |
| A stray backend outlives a failed run | `backend.py` starts it in its own process group and stops the group (TERM, then KILL) |
| A combined file assumes one stack's layout | The `combined` job runs every backend stack |
