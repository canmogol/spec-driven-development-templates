# Rows the generator adds to the project's docs/testing/README.md

## Tests

| Layer | What | Where | Runs |
| --- | --- | --- | --- |
| Backend unit | Settings and their limits, the greeting rule | `backend/src/` (`#[cfg(test)]`) | CI `backend`, every PR |
| Backend property | The greeting rule on generated strings (proptest; failures kept in `proptest-regressions/`) | `backend/src/lib.rs` | CI `backend`, every PR |
| Backend HTTP | `GET /health` and `GET /api/hello` through the router, and once through a real socket | `backend/tests/http.rs` | CI `backend`, every PR |
| Backend mutation | cargo-mutants on `src/` (but `main.rs`); fails on a missed mutant | `.github/workflows/backend-nightly.yml` | Nightly |

## Checks

| Check | Where | Fails on |
| --- | --- | --- |
| `cargo fmt --check` | CI `backend` (`backend/check.sh`) | A file not in rustfmt's format |
| `cargo clippy --all-targets -- -D warnings`, `pedantic` on | CI `backend` | Any warning |
| Architecture rules (`backend/clippy.toml`, `disallowed-methods`) | CI `backend` | `std::env::var`, `Command::new` or `TcpStream::connect` outside their owner |
| `--locked` on every cargo call | CI `backend` | A `Cargo.lock` that doesn't match `Cargo.toml` |
| `unsafe_code = "forbid"` | CI `backend` | Any `unsafe` |
| cargo-deny (`backend/deny.toml`) | CI `backend dependencies`: nightly and when the Cargo files change | A RustSec advisory, a yanked crate, a license not allowed, an unknown source |
| CodeQL `rust`, `security-extended` | CI `backend codeql`: PRs touching `backend/`, pushes, weekly | Its alerts (code scanning) |

## Not done and why

| Not done | Why | Instead |
| --- | --- | --- |
| Backend fuzzing (cargo-fuzz) | Needs a nightly Rust toolchain | proptest on every PR |
| Backend coverage report | Needs another tool (cargo-llvm-cov) | cargo-mutants nightly |
| Backend OpenAPI contract test | The sample has two endpoints; add the contract with the first real one | HTTP tests on the responses |
