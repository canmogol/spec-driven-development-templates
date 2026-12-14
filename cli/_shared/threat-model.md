# Rows for docs/threat-model.md

new-project.sh appends each table row below to the table under the same heading of that file in the project;
when it adds rows to a table, that table's placeholder rows go first. This file is not copied.

## Trust boundaries and entry points

| Boundary | Entry points | Checked by |
| --- | --- | --- |
| Shell to CLI | Arguments; release archives and `install.sh` | The argument parser, exit code 2 on bad usage; SHA-256 and attestation checks before installing |

## Threats

| ID | Threat | Mitigation | Test |
| --- | --- | --- | --- |
| T-NN | A tampered release archive gets installed | `install.sh` checks `SHA256SUMS` and, with `gh`, the build provenance attestation before it installs; downloads over https only | `cli/scripts/release-check.sh` (tampered archive, missing checksum line, `http://`) |
| T-NN | Odd input breaks the CLI's output or exit codes | A library parses the arguments and writes the JSON; usage errors exit 2 | `cli/scripts/smoke.sh`, the stack's unit tests and nightly fuzzing |
