# Rows for product/tech-stack.md

new-project.sh appends each table row below to the table under the same heading of that file in the project;
when it adds rows to a table, that table's placeholder rows go first. This file is not copied.

## Tools of the parts

| Part | Tool | Use | Version in |
| --- | --- | --- | --- |
| Backend | Rust, axum, hyper, tokio | Server | `backend/rust-toolchain.toml`, `backend/Cargo.lock` |
| Backend | rustfmt, clippy, cargo-deny, cargo-mutants | Checks and tests | `backend/rust-toolchain.toml`, the CI install steps |

## Limits

| Limit | Default | Where it is set |
| --- | --- | --- |
| Name length on `/api/hello` | 64 characters (1 to 1024) | `MAX_NAME_LENGTH` |
| Time for a request's headers, or for an idle connection's next request | 10 s (1 to 300) | `READ_TIMEOUT_SECONDS` |
| Time to handle a request, and for each write the client takes nothing of | 10 s (1 to 300) | `WRITE_TIMEOUT_SECONDS` |
| Host names a request may name | `localhost`, `127.0.0.1`, `::1`, `HOST` (1 to 16) | `ALLOWED_HOSTS` |
