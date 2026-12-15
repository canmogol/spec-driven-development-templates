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
| Time to handle a request and write its answer | 10 s (1 to 300) | `WRITE_TIMEOUT_SECONDS` |
| Time a kept-alive connection waits for its next request | 60 s (1 to 3600) | `IDLE_TIMEOUT_SECONDS` |
| Host names a request may name | `localhost`, `127.0.0.1`, `::1`, `HOST` (1 to 16) | `ALLOWED_HOSTS` |
| Request headers | 16 KB | `backend/cmd/server/main.go` |
