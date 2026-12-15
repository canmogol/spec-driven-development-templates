# Rows the generator adds to the project's docs/testing/README.md

## Tests

| Layer | What | Where | Runs |
| --- | --- | --- | --- |
| Unit (backend) | Settings and their limits (set and empty is refused), `ALLOWED_HOSTS` and its default from `HOST`, the greeting rule, the write deadline on a connection | `backend/src/` (`#[cfg(test)]`) | CI `backend`, every PR |
| Property (backend) | The greeting rule on generated strings (proptest; failures kept in `proptest-regressions/`) | `backend/src/lib.rs` | CI `backend`, every PR |
| HTTP (backend) | `GET /health` and `GET /api/hello` through the router, and once through a real socket; 421 for a `Host` not allowed, on every path and method | `backend/tests/http.rs` | CI `backend`, every PR |
| Server limits (backend) | Through the real server: a slow request, a slow answer and an idle connection are cut off | `backend/tests/http.rs` | CI `backend`, every PR |
| Mutation (backend) | cargo-mutants on `src/` (but `main.rs`); fails on a missed mutant | `.github/workflows/backend-nightly.yml` | Nightly |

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
| Fuzzing with cargo-fuzz (backend) | Needs a nightly Rust toolchain | proptest on every PR |
| Coverage report (backend) | Needs another tool (cargo-llvm-cov) | cargo-mutants nightly |
| OpenAPI file and generated clients (backend) | The sample has two endpoints; add `contract/openapi.yaml` with the first real one and generate the frontend's and CLI's clients from it | HTTP tests on the responses; with a frontend or CLI part, `contract/examples/` replayed against the running backend in CI `contract` |
