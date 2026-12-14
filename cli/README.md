# CLI templates

A command-line program shipped as one binary. `scripts/new-project.sh --part cli/STACK` copies one stack's files to
the new project's `cli/`. Status: phase 2. Linux only for now (linux-amd64, linux-aarch64).

## What every CLI stack gets

From the inventory's **type: cli** rows (`../docs/inventory.md`).

| Item | Check that enforces it |
| --- | --- |
| `--help`, `--version`, exit codes and machine-readable (JSON) output | Tests on each |
| A smoke run of the built binary in CI | CI cli job |
| A pseudo-terminal check for interactive screens, with recorded input | CI cli job; a manual check at several terminal sizes |
| One place for the version; a tag must match it | `release.yml` check job |
| `scripts/package.sh` (archive with the LICENSE), `SHA256SUMS`, `install.sh` that checks the SHA-256 before installing | `scripts/release-check.sh` on every PR: install from a `file://` folder with a good and a tampered checksum |
| A release workflow on tags: build per target, checksums, build provenance attestation, release notes file required | `release.yml` |
| A release test on clean machines before each release | `docs/release-test.md` (manual) |

## Stacks

| Stack | Folder |
| --- | --- |
| Java on GraalVM Native Image | `java-graalvm/` |
| Go, one static binary | `go/` |
| Rust | `rust/` |
