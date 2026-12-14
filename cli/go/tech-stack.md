# Rows for product/tech-stack.md

new-project.sh appends each table row below to the table under the same heading of that file in the project;
when it adds rows to a table, that table's placeholder rows go first. This file is not copied.

## Tools of the parts

| Part | Tool | Use | Version in |
| --- | --- | --- | --- |
| CLI | Go, cobra | The command, one static binary | `cli/go.mod` |
| CLI | gofmt, `go vet`, staticcheck, govulncheck, `go test -race` | Checks and tests | `cli/go.mod` (`tool` lines) |
