# CLI: Rust

Status: phase 2. This folder holds only this README; `new-project.sh` writes a stub `cli/README.md`.

## Will contain

| Item | From the inventory |
| --- | --- |
| Everything in `backend/rust/` that applies: `Cargo.lock`, pinned toolchain, fmt, clippy, proptest, cargo-fuzz, cargo-deny, cargo-mutants, CodeQL | stack: rust |
| `cargo build --release --locked` for linux-amd64 and linux-aarch64 (musl, static) | stack: rust |
| The version only in `Cargo.toml`; the tag must match it | stack: rust |

## TODO (phase 2)

1. Pick the argument parser (none chosen yet).
2. A sample command with its tests.
3. The `cli` CI job per Linux target and the release workflow.
