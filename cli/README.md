# CLI templates

A command-line program shipped as one binary. `scripts/new-project.sh --part cli/STACK` adds what every CLI stack
shares (`_shared/`), then the stack's own folder, both by the generator's placement rule (`.github/` to the project
root, `testing.md` rows into `docs/testing/README.md`, the rest to `cli/`). A stack's `README.md` is the project's
`cli/README.md`. Linux only for now (linux-amd64,
linux-arm64); macOS comes later.

## What every CLI stack gets

From the inventory's **type: cli** rows (`../docs/inventory.md`).

| Item | Where | Check that enforces it |
| --- | --- | --- |
| `hello --name X [--json]`, `--help`, `--version` from the build, exit codes 0, 1 and 2 | The stack's code | The stack's tests; `cli/scripts/smoke.sh` on the built binary |
| Golden help texts | `cli/testdata/golden/` | The stack's tests and `smoke.sh` |
| One place for the version; a tag must match it | `scripts/version.sh` (stack), `_shared/scripts/release-version.sh` | `cli-release` check job |
| `package.sh` (archive with README and LICENSE, reproducible), `SHA256SUMS`, `install.sh` | `_shared/scripts/` | `release-check.sh` on every PR |
| `install.sh`: https only, SHA-256 first, `gh attestation verify` when `gh` is logged in, `--require-attestation` | `_shared/scripts/install.sh` | `release-check.sh` with a stand-in `gh`, a tampered archive and a missing checksum line |
| CI on both Linux targets through `cli/check.sh`, a `cli` summary job (the required check); CodeQL on PRs and weekly | `_shared/check.sh`, `_shared/.github/workflows/cli.yml`, `cli-codeql.yml`, `_shared/.github/required-checks` | `check_required_checks.py` |
| An `apiclient` package or module, the one place the architecture rule lets open connections (a client for the project's API) | The stack's code | The stack's architecture test or lints |
| The command name from `--cli-name` (default: the slug without dashes); install URLs from `--repo` | `{{CLI_NAME}}`, `{{REPO}}` | `scripts/tests/test_new_project.py` |
| A tag-triggered release: build per target, smoke run, `SHA256SUMS`, build provenance attestation, `gh release create --verify-tag` | `_shared/.github/workflows/cli-release.yml` | — |
| Nightly heavier checks | `_shared/.github/workflows/cli-nightly.yml`, the stack's `scripts/nightly.sh` | — |
| `cli/docs/releasing.md`, `cli/docs/releases/` | `_shared/docs/` | `release-version.sh` refuses a tag without notes |
| License notices of what the binary is built from, in every archive and installed by `install.sh` in `share/doc/NAME` | The stack's `THIRD-PARTY-NOTICES.md`, `third-party-licenses/` and `third-party-notices.json`; `_shared/scripts/` | `scripts/third_party_notices.py check cli` in `check.sh` and before a release; `release-check.sh` |

Each stack supplies `.github/actions/cli-setup/` (its toolchain, and its CodeQL language as outputs) and
`scripts/{version,build,check,nightly}.sh`; the shared workflows and scripts call only those.

## Stacks

| Stack | Folder | Parser | Static checks | Vulnerability scan | Nightly |
| --- | --- | --- | --- | --- | --- |
| Java on GraalVM Native Image | `java-graalvm/` | picocli (codegen for native config) | `-Xlint:all -Werror`, Error Prone, Spotless, enforcer, ArchUnit | osv-scanner on the CycloneDX list (nightly) | PIT, osv-scanner, `--future-defaults=all` |
| Go, one static binary | `go/` | cobra | gofmt, vet, staticcheck, architecture test | govulncheck | Fuzzing |
| Rust | `rust/` | clap (derive) | fmt, clippy pedantic `-D warnings`, disallowed methods | cargo-deny | cargo-mutants |

## Left out, per stack

| Stack | Item | Why |
| --- | --- | --- |
| Go | Mutation testing | No maintained Go mutation tool fits a nightly job yet |
| Go | Version by `-ldflags` | The embedded `VERSION` file is the one place, readable by scripts |
| Rust | cargo-fuzz, proptest | cargo-fuzz needs a nightly Rust; one small escaper is covered by unit tests |
| Java | Jazzer, Checkstyle | One small escaper; Spotless and Error Prone cover the sample |
| Java | A Maven checksum lockfile (trusted checksums) | Maven 3 keeps it under the local repository, not the project |
| Java | A static (musl) native image | Needs a musl toolchain; the binary links glibc |
| All | macOS builds, Homebrew, signing | Linux only for now (D-005) |
