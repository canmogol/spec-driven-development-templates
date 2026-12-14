# Testing rows of the Rust CLI

## Tests

| Layer | What | Where | Runs |
| --- | --- | --- | --- |
| Unit (CLI) | Greeting, JSON escaping, every usage error, a failed write (`src/lib.rs` tests) | `cli/src/` | CI `cli` jobs, every PR |
| Binary (CLI) | `cargo test` runs the built binary: help against the golden files, `--version` against `Cargo.toml`, exit codes | `cli/tests/cli.rs` | Every PR |
| Mutation (CLI) | cargo-mutants: every mutant of the code is caught by a test | `cli/scripts/nightly.sh` | Nightly (`cli-nightly`) |

## Checks

| Check | Where | Fails on |
| --- | --- | --- |
| `cargo fmt --check` | CI `cli` jobs | An unformatted file |
| clippy `--all-targets -D warnings`, pedantic | CI `cli` jobs | Any finding |
| Architecture lints (`clippy.toml` disallowed methods) | CI `cli` jobs, with clippy | `std::process::exit`, `Command::new`, sockets outside `src/apiclient.rs` (which opts in with `allow`) |
| cargo-deny (`deny.toml`) | CI `cli` jobs | A RustSec advisory, a license not allowed, duplicate crates, an unknown source |
| `--locked` on every cargo command | CI `cli` jobs | `Cargo.lock` out of date |
| Static binary | CI `cli` jobs | The musl build isn't statically linked |

## Not done and why

| Not done | Why | Instead |
| --- | --- | --- |
| Fuzzing (CLI) | cargo-fuzz needs a nightly Rust; the sample has one small escaper, covered by unit tests | Add cargo-fuzz with the first parser |
| Reproducible build check (CLI) | Not checked yet | `package.sh` archives are reproducible for one binary |
