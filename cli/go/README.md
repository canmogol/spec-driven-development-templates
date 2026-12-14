# CLI: Go, one static binary

Status: phase 2. This folder holds only this README; `new-project.sh` writes a stub `cli/README.md`.

## Will contain

| Item | From the inventory |
| --- | --- |
| Everything in `backend/go/` that applies: `go.sum`, vet, staticcheck, `-race`, fuzzing, govulncheck, CodeQL | stack: go |
| `CGO_ENABLED=0 go build -trimpath` with the version set by `-ldflags`, for linux-amd64 and linux-aarch64 | stack: go |
| Reproducible build check: two builds of one commit give the same SHA-256 | stack: go |

## TODO (phase 2)

1. A sample command with its tests.
2. The `cli` CI job per Linux target and the release workflow.
