# {{PROJECT_NAME}} — CLI

`{{PROJECT_SLUG}}`, the command-line program: Rust with [clap](https://docs.rs/clap) (derive), built as one static
(musl) binary for linux-amd64 and linux-arm64.

## Use

```sh
{{PROJECT_SLUG}} hello --name Ada          # Hello, Ada!
{{PROJECT_SLUG}} hello --name Ada --json   # {"greeting":"Hello, Ada!"}
{{PROJECT_SLUG}} --version                 # {{PROJECT_SLUG}} 0.1.0
{{PROJECT_SLUG}} --help
```

### Exit codes

| Code | Meaning |
| --- | --- |
| 0 | Done |
| 1 | The command ran and failed, for example writing its output |
| 2 | Bad usage: no command, an unknown command or flag, a missing or empty `--name`, extra arguments |

Errors go to stderr, results to stdout. `scripts/smoke.sh` and the tests check every code.

## Layout

| Path | What |
| --- | --- |
| `src/main.rs` | Connects the commands to the process: arguments, streams, exit code |
| `src/lib.rs` | The command line (clap) and the commands, with their unit tests |
| `tests/cli.rs` | Runs the built binary: help against `testdata/golden/`, version, exit codes |
| `Cargo.toml` | The one place the version lives; a release tag must match it |
| `rust-toolchain.toml` | The Rust release, rustfmt, clippy and the musl targets |
| `clippy.toml` | The architecture rule as lints: no process exits, child processes or sockets |
| `deny.toml` | cargo-deny: advisories, licenses, duplicate crates, sources |
| `scripts/` | `check.sh` (every CI check), `build.sh`, `smoke.sh`, `tools.sh`, `nightly.sh` and the release scripts |

## Build and test

rustup installs the release `rust-toolchain.toml` names. `scripts/tools.sh` puts the pinned cargo-deny in `.tools/`
after checking its SHA-256.

```sh
scripts/check.sh           # fmt, clippy -D warnings, cargo-deny, tests, static build, smoke run
scripts/build.sh           # target/<arch>-unknown-linux-musl/release/{{PROJECT_SLUG}}
scripts/release-check.sh   # the archive, SHA256SUMS and install.sh against the local build
scripts/nightly.sh         # cargo-mutants, as the nightly job runs it
UPDATE_GOLDEN=1 cargo test --test cli   # rewrite the golden help texts
```

## Install a release

```sh
curl -fsSLO https://github.com/OWNER/REPO/releases/latest/download/install.sh
sh install.sh --require-attestation
```

`install.sh` checks the archive's SHA-256 and, with `gh` logged in, its build provenance attestation; see
`cli/docs/releasing.md`.
