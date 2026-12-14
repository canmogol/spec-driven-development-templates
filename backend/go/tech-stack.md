# Rows for product/tech-stack.md

new-project.sh appends each table row below to the table under the same heading of that file in the project;
when it adds rows to a table, that table's placeholder rows go first. This file is not copied.

## Tools of the parts

| Part | Tool | Use | Version in |
| --- | --- | --- | --- |
| Backend | Go, `net/http`, `log/slog` | Server | `backend/go.mod` (`go` line) |
| Backend | gofmt, `go vet`, staticcheck, govulncheck, `go test -race` | Checks and tests | `backend/go.mod` (`tool` lines) |

## Limits

| Limit | Default | Where it is set |
| --- | --- | --- |
| Name length on `/api/hello` | 64 characters (1 to 1024) | `MAX_NAME_LENGTH` |
| Time to read a request | 10 s (1 to 300) | `READ_TIMEOUT_SECONDS` |
| Request headers | 16 KB | `backend/cmd/server/main.go` |
