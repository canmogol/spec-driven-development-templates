# {{PROJECT_NAME}} — CLI (Rust, clap)

`{{CLI_NAME}}`, the command-line program: Rust with [clap](https://docs.rs/clap) (derive), built as one static
(musl) binary for linux-amd64 and linux-arm64.

## Use

```sh
{{CLI_NAME}} hello --name Ada          # Hello, Ada!
{{CLI_NAME}} hello --name Ada --json   # {"greeting":"Hello, Ada!"}
{{CLI_NAME}} --version                 # {{CLI_NAME}} 0.1.0
{{CLI_NAME}} --help
```

### Exit codes

| Code | Meaning |
| --- | --- |
| 0 | Done |
| 1 | The command ran and failed, for example writing its output (`--help` and `--version` included) |
| 2 | Bad usage: no command, an unknown command or flag, a missing or empty `--name`, extra arguments |

Errors go to stderr, results to stdout; a usage error prints the message and the command's usage. `scripts/smoke.sh`
and the tests check every code.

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
./check.sh                 # everything the CI job runs: scripts/check.sh, then scripts/release-check.sh
scripts/check.sh           # fmt, clippy -D warnings, cargo-deny, tests, static build, smoke run
scripts/build.sh           # target/<arch>-unknown-linux-musl/release/{{CLI_NAME}}
scripts/release-check.sh   # the archive, SHA256SUMS and install.sh against the local build
scripts/nightly.sh         # cargo-mutants, as the nightly job runs it
UPDATE_GOLDEN=1 cargo test --test cli   # rewrite the golden help texts
```

## Install a release

```sh
curl -fsSLO https://github.com/{{REPO}}/releases/latest/download/install.sh
sh install.sh --require-attestation
```

`install.sh` checks the archive's SHA-256 and, with `gh` logged in, its build provenance attestation; see
`cli/docs/releasing.md`.

## Third-party notices

`THIRD-PARTY-NOTICES.md` lists every third-party crate linked into the binary, with Rust's standard library and musl,
with its version, license and copyright, and carries each NOTICE file whole; `third-party-licenses/` holds the packages'
other license files and the text of each license used. Both are written from `cargo metadata` for the release targets
(normal dependencies, no proc-macros) by `scripts/third_party_notices.py` (settings: `third-party-notices.json`);
`check.sh` fails when they differ from it or a license isn't allowed.

1. After a dependency change, from the project's top folder: `python3 -I scripts/third_party_notices.py update cli`, and
   commit both with the change.
2. A license the check refuses: read the package's license. If it may ship, add an exception for the package in
   `third-party-notices.json` with `license` (as the check names it), `allow` and `why`; a license every part may use
   goes in `config/license-allowlist.json`. Otherwise drop or replace the dependency.
3. Every release archive carries them, and `install.sh` puts them in `share/doc/{{CLI_NAME}}` beside the binary's folder
   (`cli/docs/releasing.md`).

## Remove the sample

The sample is the `hello` command. Once the first real command exists, remove it from these places (a test in
the templates checks that each path exists):

| Where | What |
| --- | --- |
| `cli/src/lib.rs` | `Command::Hello`, `greeting`, `render`, `non_blank` and their tests |
| `cli/tests/cli.rs` | `hello` in the golden-file, exit-code and `/dev/full` cases |
| `cli/testdata/golden/hello-help.txt` | The whole file; `UPDATE_GOLDEN=1 cargo test --test cli` writes the new command's |
| `cli/scripts/smoke.sh` | The `hello` lines |
| `cli/README.md` | The `hello` lines under Use |
| `docs/testing/README.md` | `hello` in the `(CLI)` rows |
