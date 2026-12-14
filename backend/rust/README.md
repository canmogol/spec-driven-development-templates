# Backend: Rust

Status: phase 2. This folder holds only this README; `new-project.sh` writes a stub `backend/README.md`.

## Will contain

| Item | From the inventory |
| --- | --- |
| A Cargo project with `Cargo.lock` committed and `rust-toolchain.toml` pinning the toolchain; builds with `--locked` | stack: rust |
| `cargo fmt --check`, `cargo clippy -- -D warnings` | stack: rust (build checks) |
| `cargo test`; proptest property tests; cargo-fuzz targets nightly | stack: rust |
| cargo-deny (advisories, licenses, sources) on lockfile changes and nightly | stack: rust |
| cargo-mutants nightly | stack: rust |
| CodeQL `rust` | stack: rust |
| Dependabot `cargo` | stack: rust |

## TODO (phase 2)

1. Pick the HTTP framework (none chosen yet).
2. A sample endpoint with its OpenAPI contract, contract test and integration test.
3. The `backend` CI job with the cargo cache.
