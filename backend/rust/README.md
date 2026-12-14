# {{PROJECT_NAME}} — Backend (Rust, axum)

An HTTP API on [axum](https://github.com/tokio-rs/axum) and tokio.

## Layout

| Path | What it is |
| --- | --- |
| `src/lib.rs` | The router: `GET /health`, `GET /api/hello?name=X` |
| `src/config.rs` | Settings and their limits; the one module that reads the environment |
| `src/main.rs` | Binds the port, serves, stops cleanly on Ctrl-C or SIGTERM |
| `tests/http.rs` | The API through the router and through a real socket |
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

## Rules clippy enforces

| Only in | What |
| --- | --- |
| `src/config.rs` | `std::env::var`, `var_os`, `vars` |
| One process module (none yet) | `std::process::Command::new` |
| One outbound module (none yet) | `TcpStream::connect` |

The owner allows its use with `#[allow(clippy::disallowed_methods)]` and a comment that says why.
