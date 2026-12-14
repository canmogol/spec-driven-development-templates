# Rows for product/tech-stack.md

new-project.sh appends each table row below to the table under the same heading of that file in the project;
when it adds rows to a table, that table's placeholder rows go first. This file is not copied.

## Tools of the parts

| Part | Tool | Use | Version in |
| --- | --- | --- | --- |
| CLI | Rust, clap | The command, one static binary (musl) | `cli/rust-toolchain.toml`, `cli/Cargo.lock` |
| CLI | rustfmt, clippy, cargo-deny, cargo-mutants | Checks and tests | `cli/rust-toolchain.toml`, `cli/scripts/tools.sh` |
