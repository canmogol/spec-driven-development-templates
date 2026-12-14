# Rows for product/tech-stack.md

new-project.sh appends each table row below to the table under the same heading of that file in the project;
when it adds rows to a table, that table's placeholder rows go first. This file is not copied.

## Tools of the parts

| Part | Tool | Use | Version in |
| --- | --- | --- | --- |
| Backend | Rust, axum, tokio | Server | `backend/rust-toolchain.toml`, `backend/Cargo.lock` |
| Backend | rustfmt, clippy, cargo-deny, cargo-mutants | Checks and tests | `backend/rust-toolchain.toml`, the CI install steps |

## Limits

| Limit | Default | Where it is set |
| --- | --- | --- |
| Name length on `/api/hello` | 64 characters (1 to 1024) | `MAX_NAME_LENGTH` |
