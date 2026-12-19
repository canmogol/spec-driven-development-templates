# {{PROJECT_NAME}} — Backend (Rust, axum)

An HTTP API on [axum](https://github.com/tokio-rs/axum) and tokio.

## Layout

| Path | What it is |
| --- | --- |
| `src/lib.rs` | The router: the `Host` check (421), `GET /health`, `GET /api/hello?name=X` |
| `src/config.rs` | Settings and their limits; the one module that reads the environment |
| `src/server.rs` | The HTTP server with its timeouts (`serve`), on hyper, since `axum::serve` has none |
| `src/main.rs` | Binds the port, serves, stops cleanly on Ctrl-C or SIGTERM |
| `tests/http.rs` | The API through the router, the `Host` check, and the server's limits through a real socket |
| `clippy.toml` | The architecture rules (`disallowed-methods`) |
| `deny.toml` | cargo-deny: advisories, licenses, bans, sources |
| `check.sh` | Every check CI runs on a pull request |

## Run and check

`rust-toolchain.toml` names the Rust release; rustup installs it on first use.

```sh
backend/check.sh                          # cargo fmt --check, clippy -D warnings, test, build
cargo run --manifest-path backend/Cargo.toml   # serves on 127.0.0.1:8080
curl -s '127.0.0.1:8080/api/hello?name=Ada'
(cd backend && cargo deny check)          # as the nightly job runs it
(cd backend && cargo mutants)             # mutation testing, as the nightly job runs it
```

## Settings

| Variable | Default | Range |
| --- | --- | --- |
| `HOST` | 127.0.0.1 (this machine only) | An IP address; `0.0.0.0` or `::` in a container |
| `PORT` | 8080 | 1–65535 |
| `MAX_NAME_LENGTH` | 64 | 1–1024 characters |
| `READ_TIMEOUT_SECONDS` | 10 | 1–300: a request's headers, counted from when the connection waits for them, so an idle kept-alive connection closes after it too (hyper's header read timeout) |
| `WRITE_TIMEOUT_SECONDS` | 10 | 1–300: handling a request (past it the connection closes with no answer), and each write the client takes nothing of |
| `ALLOWED_HOSTS` | `localhost`, `127.0.0.1`, `::1`, plus `HOST` unless it is `0.0.0.0` or `::` | 1–16 host names or IP addresses, comma-separated, no ports; `*`, `0.0.0.0` and `::` refused |

An unset variable takes its default; one that is set but empty is refused. There is no `IDLE_TIMEOUT_SECONDS`:
hyper times the wait for the next request with the header read timeout, so an idle connection already closes after
`READ_TIMEOUT_SECONDS`. A request body has no read deadline of its own (the sample takes none); add
`tower_http::timeout::RequestBodyTimeoutLayer` with the first endpoint that reads one.

## The `Host` check

Every request whose `Host` (without its port, in any case) isn't in `ALLOWED_HOSTS` gets 421 with the JSON error
shape, on every path and method, before routing; a request line with an absolute URL must name an allowed host too.
It stops DNS rebinding: a hostile page whose own name resolves to this machine is same-origin to the browser, but its
requests carry its name. Behind a proxy or on a public name, set `ALLOWED_HOSTS` to the names clients use.

## Rules clippy enforces

| Only in | What |
| --- | --- |
| `src/config.rs` | `std::env::var`, `var_os`, `vars` |
| One process module (none yet) | `std::process::Command::new` |
| One outbound module (none yet) | `TcpStream::connect` |

The owner allows its use with `#[allow(clippy::disallowed_methods)]` and a comment that says why.

## Third-party notices

`THIRD-PARTY-NOTICES.md` lists every third-party crate linked into the server, with Rust's standard library, with its
version, license and copyright, and carries each NOTICE file whole; `third-party-licenses/` holds the packages' other
license files and the text of each license used. Both are written from `cargo metadata` for the Linux targets (normal
dependencies, no proc-macros) by `scripts/third_party_notices.py` (settings: `third-party-notices.json`); `check.sh`
fails when they differ from it or a license isn't allowed.

1. After a dependency change, from the project's top folder: `python3 -I scripts/third_party_notices.py update backend`,
   and commit both with the change.
2. A license the check refuses: read the package's license. If it may ship, add an exception for the package in
   `third-party-notices.json` with `license` (as the check names it), `allow` and `why`; a license every part may use
   goes in `config/license-allowlist.json`. Otherwise drop or replace the dependency.
3. The notices stay in `backend/`; ship them with the server's binary.

## Remove the sample

The sample is `GET /api/hello` and its name limit; `GET /health` stays. Once the first real endpoint exists,
remove the sample from these places (a test in the templates checks that each path exists):

| Where | What |
| --- | --- |
| `backend/src/lib.rs` | `greeting`, `BadName`, `hello`, `HelloQuery`, the `/api/hello` route |
| `backend/src/config.rs` | `max_name_length` and `MAX_NAME_LENGTH` |
| `backend/src/main.rs` | The name limit passed to the router (`backend::app`'s first argument) |
| `backend/tests/http.rs` | The `/api/hello` tests |
| `backend/README.md` | The `MAX_NAME_LENGTH` row and the `curl` line |
| `docs/testing/README.md` | The greeting in the `(backend)` rows |
| `contract/examples/hello.json` (with a client part) | The whole file |
