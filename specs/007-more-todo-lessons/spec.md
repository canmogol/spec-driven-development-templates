# Spec 007 — More lessons from the To Do app

Status: In progress · Phase: P3 · Created: 2026-12-14

## Summary

The To Do app's template feedback grew by items 24 to 42 while its specs 002 to 004 were built. This spec triages
them against the templates after spec 006 and fixes the ones marked "now": a Go backend that answers every request
in JSON, architecture tests that cover the module and prove they fire, a `Ready` spec status, settings that tell
unset from empty, a list of where each sample lives, CLIs that report every failed write and print their usage, the
CLI's name in one place, a frontend build and policy fit for CI, and checks of the parts together: the contract
examples, the page and the CLI against the real backend, whatever backend stack was chosen. It also keeps the
source project's name out of the templates, as the user decided.

## Roadmap items

- The later lessons (the To Do app's template feedback, items 24 to 42) folded back into the templates, with checks of
  the parts together

## User stories

| ID | Story | From |
| --- | --- | --- |
| — | A developer who builds the first real endpoint, command and page keeps the templates' error shapes, checks and docs, and sees the parts work together on every pull request | The To Do app's template feedback, 2026-12-14 |

## Triage

The feedback's items 24 to 42 as they stood on 2026-12-14. Severity is the feedback's.

| # | Sev | Item | Verdict | How, or why |
| --- | --- | --- | --- | --- |
| 24 | Med | Go `ServeMux` method patterns answer 405, 404 and redirects in plain text | Now, Go only | `route` type with JSON 405 and `Allow`, a JSON 404 catch-all, a clean-path check (AC-01, D-024). The other backends' frameworks answer their own way; not changed |
| 25 | Low | Go backend architecture test has only "only in X" rules | Now | Bans ("X imports none of Y") with a test per kind that proves it fires (AC-02, D-025) |
| 26 | Low | No status between the spec round and the plan; any status text passes | Now | `Ready`, checked like `Draft`; unknown statuses fail (AC-03, D-026) |
| 27 | Low | Frontend default API URL `localhost` vs a backend on `127.0.0.1` | Already fixed by 006 | The page calls its own origin and the proxy goes to `http://127.0.0.1:8080` (D-018, D-019); AC-09's test pins it |
| 28 | Low | Go `getenv` can't tell unset from empty | Now, Go only | `Load(os.LookupEnv)`; set but empty is refused (AC-04, D-027). TypeScript, Rust and Java already tell them apart |
| 29 | Low | Nothing lists where the sample lives | Now | A "Remove the sample" table in every stack README, each path checked by a test (AC-05). Rejected: `// sample:` markers in code (they drift; the table is checked) |
| 30 | Low | No place or format for an API contract | Now | `combined/contract/`: example steps and a standard-library replay against the real backend, any backend stack (AC-06, D-028). OpenAPI and generated clients left out: they come with the first real endpoint |
| 31 | Med | cobra: failed writes of `--help` (0) and `--version` (2) | Now | A recording writer, exit 1; `/dev/full` checks for `--help` and `--version` in Go, Rust and `smoke.sh` (AC-07, D-029) |
| 32 | Med | Go CLI architecture test reads only its own folder | Now | Module-wide walk, per-folder rules, a violation table (AC-02, D-025) |
| 33 | Low | Go CLI `Run` takes no environment | Now, Go only | `Run` takes a lookup; only `main.go` reads the environment (AC-04, D-027). clap and picocli read it themselves |
| 34 | Low | Renaming the CLI touched nine places | Now | One place per stack, read by `scripts/name.sh`; the release job writes it into `install.sh` (AC-08, D-029) |
| 35 | Low | Go usage errors print only "Run 'x --help'" | Now | `UsageString()` from `ExecuteC`; Rust and Java already printed it, now checked by `smoke.sh` (AC-07, D-029) |
| 36 | Low | No slot for the CLI against the real backend | Now | `combined/backend-cli/`: `smoke-backend.sh` and the `e2e-cli` job (AC-06, D-028) |
| 37 | Med | Browser checks only use a stubbed API | Now | `combined/backend-frontend/`: `E2E_BACKEND` and the `e2e-frontend` job; the frontend job keeps its stand-in (AC-06, D-028) |
| 38 | Med | The CI build takes `VITE_API_URL` from a repository variable | Now | CI builds for its own origin; no `vars.` in a pull-request workflow (AC-09, D-030) |
| 39 | Low | `connect-src` isn't checked | Now | `'self'` or exactly one http(s) origin, with entity decoding (AC-09, D-030) |
| 40 | Low | Dev port not pinned; two host names | Now | `127.0.0.1`, pinned ports, `strictPort`; a test that the docs name no other host (AC-09, D-030) |
| 41 | Low | `check()` fails on a server-driven control | Now | README section and test comments: `click()` then `expect(...)` (AC-10) |
| 42 | Low | `FormEvent` deprecated; `String(input)` on a fetch mock | Now | A form typed with `SyntheticEvent<HTMLFormElement>`; `src/test-fetch.ts` with `requestUrl` and `stubFetch` (AC-10) |

## Acceptance criteria

| ID | Criterion |
| --- | --- |
| AC-01 | The Go backend answers a method a path doesn't take with 405, `Allow` and the JSON error shape, an unknown path and an unclean one (`/api//hello`) with the JSON 404; the routing is a `route` type used by both sample paths (`TestAMethodARouteDoesNotTakeIs405WithAllow`, `TestUnknownAndUncleanPathsAre404InJSON`). |
| AC-02 | The Go backend's architecture test has bans (`internal/config` imports no `net/http`) and a test that each rule kind fires; the Go CLI's walks every Go file of the module with per-folder rules (network only in `internal/apiclient`, `os.Exit` and the environment only in `main.go`) and a table of violations it catches. |
| AC-03 | `check_specs.py` accepts `Draft`, `Ready`, `In progress` and `Done`, checks `Ready` like `Draft`, and fails any other status even when files are missing (`test_check_specs.py`); the spec template and `common/AGENTS.md` describe `Ready`. |
| AC-04 | The Go backend's settings come from a lookup: unset is the default, set and empty is refused with a message naming the setting (`TestAnEmptySettingIsNotAnUnsetOne`); the Go CLI's `Run` takes a lookup and `main.go` passes `os.LookupEnv`. |
| AC-05 | Every stack README has a "Remove the sample" table, and every path it names exists in a generated project (`RemoveTheSampleTest`). |
| AC-06 | With a backend and a frontend or a CLI, the project gets `contract/` (examples and `scripts/backend.py`, which builds, starts, polls and stops the backend and replays every example; `contract` job); with a frontend, `frontend/e2e-backend.sh` and the `e2e-frontend` job; with a CLI, `cli/scripts/smoke-backend.sh` and the `e2e-cli` job. Each backend stack has `backend/serve.sh build` and `run` and a `backend-setup` action. The templates' `combined` job runs all three for every backend stack (`CombinedTest`, `test_backend.py`). |
| AC-07 | Every CLI exits 1 when stdout can't be written, for a command, `--help` and `--version`, and prints its usage after a usage error; `smoke.sh` checks both on the built binary, and the Go, Rust and Java tests check them. |
| AC-08 | Each CLI stack keeps its name in one place (`main.go`'s `const name`, Cargo's package name, pom.xml's `cli.name`); `scripts/name.sh` prints it and every script reads it; the release job writes it into `install.sh`, which refuses to run without one; Java's `Main.NAME` is checked against the pom by a test. |
| AC-09 | The frontend job builds with an empty `VITE_API_URL` and no pull-request workflow reads `vars.`; `check-dist` requires `connect-src` to be `'self'` or one http(s) origin; dev and preview run on `127.0.0.1:5173` and `:4173` with `strictPort`, and a test checks them and that the docs and Playwright name no other host. |
| AC-10 | The sample page is a form typed with `SyntheticEvent<HTMLFormElement>`; `src/test-fetch.ts` serves the unit tests; the README says to `click()` then `expect(...)` for controls a server drives. |
| AC-11 | `docs/inventory.md` names the source project once, as a link, and its bucket is `Source-only`; `scripts/check_source_name.py` (lint job, with tests) fails when the name appears under `common/`, `backend/`, `frontend/`, `cli/` or `combined/`. |
| AC-12 | D-024 to D-031 record the choices; inventory section 14 lists the new items; the roadmap item is ticked; every generated project passes its own checks in CI. |

## Out of scope

- Items added to the feedback after 2026-12-14.
- An OpenAPI file and generated clients (the first real endpoint brings them; the backends' testing row says so).
- JSON 404 and 405 in the Java, TypeScript and Rust backends (their frameworks' own answers stay).

## Dependencies and assumptions

- Specs 001 to 006 merged.
- The To Do app's feedback file as it stood when this spec started.

## Open questions

- None left open.
