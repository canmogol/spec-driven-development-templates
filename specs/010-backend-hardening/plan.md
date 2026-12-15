# Plan 010 — Backend hardening

Spec: `spec.md` · Status: Done · Created: 2026-12-15

## Approach

- One rule for the `Host` check, written in each stack's own idiom: Go's outermost handler, a Hono middleware
  registered first (so it runs on every runtime, not only Node), an axum `Router::layer`, a servlet filter at the
  highest precedence. Each parses the header itself (brackets, port, case) so the four agree on the same inputs.
- One contract example proves the four agree on the wire; the stack tests cover the cases a replay can't send.
- Timeouts follow what each server can bound, not a common list of names: Go and Node have read, write and idle
  knobs; hyper has a header timer that also covers idle waits, so Rust adds a handling deadline and a write
  deadline of its own; Tomcat has one connection timeout for both directions and a keep-alive timeout.
- Settings stay in each stack's style: plain variables in Go, TypeScript and Rust; `backend.*` properties
  (`BACKEND_*`) in Java.

## Constitution check

| Article | Answer | Pass |
| --- | --- | --- |
| I Every item has a source | Inventory section 16, one row per item, the left-out drift check included | Yes |
| II Nothing private | Names are `*.example.invalid`; no addresses, home paths or attribution | Yes |
| III Neutral process | Code and docs only | Yes |
| IV Tested and linted | New and changed tests in every backend stack; no script changes; the repository's tests, ruff, shellcheck and actionlint pass | Yes |
| V Generated projects work | Each backend stack's `check.sh` and the contract replay run locally on its generated project; `generate`, `combined` and `codeql` in CI | Yes |
| VI Pinned | Rust's new direct dependencies (`hyper`, `hyper-util`, `tower`) pinned with `=` at the versions already in `Cargo.lock`; no new action or tool | Yes |
| VII Spec and green PR | This spec; branch `010-backend-hardening` | Yes |

## Design

| Piece | Where |
| --- | --- |
| Go | `backend/go/internal/config/config.go`, `internal/api/api.go`, `cmd/server/main.go`, their tests |
| TypeScript | `backend/typescript/src/config.ts`, `src/app.ts`, `src/node-server.ts`, `src/node.ts`, `eslint.config.js`, `stryker.config.json`, `test/` |
| Rust | `backend/rust/src/config.rs`, `src/lib.rs`, `src/server.rs`, `src/main.rs`, `Cargo.toml`, `Cargo.lock`, `tests/http.rs` |
| Java | `backend/java/.../config/BackendProperties.java`, `config/HostNames.java`, `api/HostCheck.java`, `application.properties`, `src/test/java/` |
| Contract | `combined/contract/contract/examples/host-not-allowed.json` |
| Docs | Each stack's README, `testing.md`, `threat-model.md`, `tech-stack.md`; `backend/README.md`; `product/`; `docs/inventory.md` |

## Checks

- [x] `backend/check.sh` on a generated project for Go, TypeScript, Rust and Java
- [x] `scripts/backend.py replay` against each of the four backends
- [x] Nightly mutation runs that the new code could break: cargo-mutants (Rust) and PIT (Java) locally
- [x] The Go CLI against the Go backend (`smoke-backend.sh`)
- [x] Both script test suites, the contract script tests, ruff, shellcheck, actionlint, action pins, inventory totals, specs
- [ ] CI green

## Risks

| Risk | Response |
| --- | --- |
| Timing tests are flaky on a busy runner | Short limits (200–300 ms; Java 1 s) with generous upper bounds (3–10 s) and lower bounds well under the limit |
| A proxy in front of the backend sends its own `Host` | The README of each stack says to set `ALLOWED_HOSTS` behind a proxy; the Vite proxy keeps the browser's `Host` (`changeOrigin: false`), which is `127.0.0.1` |
| Tomcat refuses a malformed `Host` with 400 before the filter | Still refused; the Java tests send only well-formed foreign names to the server and test the parser directly |
