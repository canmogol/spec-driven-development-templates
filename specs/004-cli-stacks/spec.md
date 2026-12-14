# Spec 004 — CLI stack templates

Status: Done · Phase: P2 · Created: 2026-12-14

## Summary

Three CLI templates, each a working program a project gets as `cli/`: Java on GraalVM Native Image with picocli, Go
with cobra (one static binary) and Rust with clap. Each has `hello --name X`, `--version` from the build, `--help`,
documented and tested exit codes, strict format, lint and vulnerability checks, tests that run the built binary
against golden help texts, its CI job, a nightly job and a tag-triggered release with checksums, build provenance
attestations and an `install.sh` that checks both. Linux only (linux-amd64, linux-arm64); macOS later.

## Roadmap items

- `cli/java-graalvm`, `cli/go`, `cli/rust`: build, tests, checks, CI job and release workflow each

## User stories

| ID | Story | From |
| --- | --- | --- |
| — | A project with a CLI starts with one that builds, is checked by tools and can be released and installed safely | User, 2026-12-14 |

## Acceptance criteria

| ID | Criterion |
| --- | --- |
| AC-01 | Each stack's generated `cli/` builds a binary that prints `hello --name X` as text and with `--json`, prints `NAME VERSION` for `--version` with the version from its one source, prints `--help` equal to its golden files, and exits 0, 1 (output can't be written) and 2 (bad usage); the stack's tests check this on the built binary (Go, Rust) or in-process (Java), and `cli/scripts/smoke.sh` on the built binary. |
| AC-02 | Strict checks, warnings as errors: Java `-Xlint:all -Werror`, Error Prone, Spotless, enforcer, ArchUnit; Go gofmt, vet, staticcheck, `go mod tidy -diff`, `-race`, an import architecture test; Rust fmt, clippy pedantic `-D warnings`, disallowed methods. `cli/scripts/check.sh` runs them all and stops at the first failure. |
| AC-03 | Pinned: Maven versions fixed with the wrapper's distribution SHA-256 and `--strict-checksums`; `go.sum` with the tools as module tools; `Cargo.lock` with `--locked`; downloaded tools (cargo-deny, rustup-init) checked by SHA-256; `check_lockfiles.py` and `check_action_pins.py` pass on each generated project. |
| AC-04 | Vulnerability scans: govulncheck and cargo-deny on every PR; OWASP dependency-check nightly (with `NVD_API_KEY`); CodeQL on the CLI's language on pushes, PRs and weekly; Dependabot entries for the stack's ecosystem and the setup action. |
| AC-05 | `cli/scripts/release-check.sh` builds (or takes) the binary, checks the archive layout and modes and that packing is reproducible, checks `SHA256SUMS`, and runs `install.sh` from a `file://` folder: installs with no `gh` (warning), refuses with `--require-attestation`, installs when a stand-in `gh` verifies and passes it the repository and the release workflow, refuses when `gh` refuses, warns when `gh` is logged out, refuses a tampered archive and a missing checksum line, refuses `http://`. |
| AC-06 | `cli-release.yml` on a `vX.Y.Z` tag refuses a tag that doesn't match the version or lacks `cli/docs/releases/vX.Y.Z.md`, builds and smoke-runs both Linux targets, writes `SHA256SUMS`, writes the repository into `install.sh`, attests the archives, sums and installer, and publishes with `gh release create --verify-tag`; only that job has `contents`, `id-token` and `attestations: write`. |
| AC-07 | Nightly only: Go fuzzing, cargo-mutants, PIT (80%), dependency-check and a `--future-defaults=all` native report. |
| AC-08 | `new-project.sh --part cli/STACK` adds `cli/_shared/` and the stack, placing `.github/actions/NAME/` at the root (a clash is an error); `check_generated.py` expects the shared files and the action; tests cover each stack. |
| AC-09 | The templates' CI lints and pins the CLI scripts and workflows, and a `cli` job per stack generates the project and runs its `check.sh` and `release-check.sh` with the project's own setup action. |
| AC-10 | Each check has a row in the generated `docs/testing/README.md`; the inventory's CLI rows are marked; D-012 records the choices. |

## Out of scope

- macOS and Windows builds, Homebrew, signing (D-005).
- Branch protection and the merge switch (spec 002).
- Running CodeQL and the release workflow in the templates' CI (actionlint checks them; a project's first tag runs the release).

## Dependencies and assumptions

- `ubuntu-24.04-arm` runners for linux-arm64; a repository without them removes those matrix rows (`cli/docs/releasing.md`).
- The generator's stack placement rule from spec 003.

## Open questions

- Should the templates repository run CodeQL with `upload: never` on the generated CLIs to prove the job works?
- cargo-mutants (Rust nightly) wasn't run locally for lack of disk space; its first nightly run will show whether the sample passes. The Go and Java nightly checks were run.
