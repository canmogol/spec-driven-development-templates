# Spec 010 — Backend hardening

Status: Done · Phase: P3 · Created: 2026-12-15

## Summary

The To Do app's hardening spec added write and idle timeouts and a `Host` allow-list to its Go backend, and its
template feedback (items 43 to 47) asks for them in the templates. This spec gives every backend stack a `Host` check
against DNS rebinding (421 in the stack's JSON error shape, before routing, with a default of the loopback names plus
`HOST`), replayed from one contract example against every backend, and gives each stack the server timeouts its
framework lacked, as range-checked settings tested through a real server. Two small items come along: a note on
keeping a Go store free of files, and the Go backend's default host and port as constants.

## Roadmap items

- The hardening lessons (the To Do app's template feedback, items 43 to 47) folded back into the templates

## User stories

| ID | Story | From |
| --- | --- | --- |
| — | A developer whose backend listens on loopback isn't reachable from a hostile web page through DNS rebinding, and slow or idle clients can't hold its connections, whatever backend stack was chosen | The To Do app's template feedback, 2026-12-15 |

## Triage

The feedback's items 43 to 47. Severity is the feedback's.

| # | Sev | Item | Verdict | How, or why |
| --- | --- | --- | --- | --- |
| 43 | Med | A generated project doesn't know which common scripts are behind the templates' | Out of scope | A drift check needs a version stamp or a manifest in every generated project and a decision on how a project fetches the templates' current files; a spec of its own |
| 44 | Med | The Go server sets only a read timeout | Now | `WRITE_TIMEOUT_SECONDS`, `IDLE_TIMEOUT_SECONDS` and `newServer` in Go; equivalent settings where the other frameworks lack them (AC-01 to AC-04, D-035) |
| 45 | Med | No `Host` allow-list in the backends | Now | `ALLOWED_HOSTS` in every stack, 421, a contract example replayed against every backend (AC-05 to AC-07, D-034) |
| 46 | Low | No obvious place for a file store under the Go bans | Now | A "Persisting" note in the Go backend README: a save hook, the file in a package of its own (AC-08) |
| 47 | Low | A cross-part test read the Go backend's code with a regex | Now, small | `config.DefaultHost` and `DefaultPort` constants; no template test reads another part's code today (AC-08) |

## Settings

| Stack | Setting | Default | Range |
| --- | --- | --- | --- |
| Go, TypeScript | `READ_TIMEOUT_SECONDS` | 10 | 1–300 (TypeScript: new) |
| Go, TypeScript, Rust | `WRITE_TIMEOUT_SECONDS` | 10 | 1–300 |
| Go, TypeScript | `IDLE_TIMEOUT_SECONDS` | 60 | 1–3600 |
| Rust | `READ_TIMEOUT_SECONDS` | 10 | 1–300: headers, and the wait for the next request |
| Java | `backend.connection-timeout-seconds` | 10 | 1–300: every wait on the client, reading or writing |
| Java | `backend.idle-timeout-seconds` | 60 | 1–3600 |
| Every stack | `ALLOWED_HOSTS` (Java: `backend.allowed-hosts`) | `localhost`, `127.0.0.1`, `::1`, plus `HOST` unless it is `0.0.0.0` or `::` | 1–16 host names or IP addresses, no ports; `*`, `0.0.0.0` and `::` refused; set but empty refused |

## Acceptance criteria

| ID | Criterion |
| --- | --- |
| AC-01 | The Go backend's `newServer(cfg, handler)` sets read, write and idle timeouts and the 16 KB header limit from the settings; through a real server a request that never ends, an answer slower than the write timeout and an idle kept-alive connection are cut off, and headers over 16 KB are 431 (`cmd/server/main_test.go`). |
| AC-02 | The TypeScript backend's `listen` (`src/node-server.ts`) sets Node's `headersTimeout` and `requestTimeout` (read), the server `timeout` (write: nothing moving) and `keepAliveTimeout` (idle) and a 16 KB header limit; through the real Node server a slow request, a slow answer and an idle connection are cut off and big headers are 431 (`test/node-server.test.ts`); ESLint lets only the two Node files use Node. |
| AC-03 | The Rust backend serves through `server::serve` on hyper with a header read timeout (`READ_TIMEOUT_SECONDS`, which also closes idle connections), a deadline on handling and a write deadline on the connection (`WRITE_TIMEOUT_SECONDS`); through a real server a slow request, a slow answer and an idle connection are cut off (`tests/http.rs`), and a write the client never takes fails (`src/server.rs` tests). |
| AC-04 | The Java backend hands `backend.connection-timeout-seconds` and `backend.idle-timeout-seconds`, range-checked by `BackendProperties`, to Tomcat's connection and keep-alive timeouts; through the real server a slow request and an idle connection are cut off (`ServerLimitsTest`). Each stack's README says what its timeouts bound and what its framework can't. |
| AC-05 | Every backend stack answers a request whose `Host` (port dropped, any case, IPv6 in brackets) isn't allowed with 421 and its JSON error shape, on every path and method, unknown paths included, before routing; allowed names are answered; an empty list refuses everything. Tests: Go `TestHostHeader`, TypeScript `test/app.test.ts`, Rust `tests/http.rs`, Java `HostCheckTest`. |
| AC-06 | The allowed hosts default to `localhost`, `127.0.0.1`, `::1` plus `HOST` unless it is every interface; a set value replaces the default, takes 1 to 16 host names or IP addresses, and refuses ports, `*`, `0.0.0.0`, `::`, bad names and a set but empty value at start, with a message naming the setting (each stack's settings tests). TypeScript and Rust refuse every set but empty setting, as Go does. |
| AC-07 | `combined/contract/contract/examples/host-not-allowed.json` (loopback names answered, foreign names 421 on several paths and methods) passes `scripts/backend.py replay` against every backend stack, in the `combined` job. |
| AC-08 | The Go backend README has a "Persisting" note (a save hook, the file in its own package) and the Go config exports `DefaultHost` and `DefaultPort`. |
| AC-09 | D-034 and D-035 record the choices; the testing, threat-model and tech-stack rows of each stack, the backend README, inventory section 16 and the roadmap are updated; every backend stack's `check.sh` and the repository's tests and lints pass; CI is green. |

## Out of scope

- Item 43, the template drift check: see the triage table.
- A deadline for handling a whole request in Java: Tomcat has none for a blocking servlet; its connection timeout
  bounds each wait for the client instead (the README says so).
- A request body read timeout in Rust: hyper has none and the sample reads no body; the README names
  `RequestBodyTimeoutLayer` for the first endpoint that does.
- An idle timeout setting in Rust: hyper's header read timeout already covers the wait for the next request.
- CORS: the backends have none (D-018); the `Host` check comes first, so it will stay ahead of CORS when it's added.

## Dependencies and assumptions

- Specs 001 to 009 merged.
- The To Do app's hardening spec, decisions D-014 and D-015, show the Go version this follows.

## Open questions

- None left open.
