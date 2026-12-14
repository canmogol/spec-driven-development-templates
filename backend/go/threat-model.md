# Rows for docs/threat-model.md

new-project.sh appends each table row below to the table under the same heading of that file in the project;
when it adds rows to a table, that table's placeholder rows go first. This file is not copied.

## Trust boundaries and entry points

| Boundary | Entry points | Checked by |
| --- | --- | --- |
| Network to backend | `GET /health`, `GET /api/hello?name=` on 127.0.0.1:8080 (`HOST`, `PORT`) | Name length and printable characters (`MAX_NAME_LENGTH`), 16 KB of headers, `READ_TIMEOUT_SECONDS` |

## Threats

| ID | Threat | Mitigation | Test |
| --- | --- | --- | --- |
| T-NN | Anyone on the network reaches the sample backend, which has no authentication | It listens on 127.0.0.1 unless `HOST` says otherwise; `HOST` takes only an IP address | `backend/internal/config/config_test.go` |
| T-NN | A slow or oversized request ties up the server | Read timeout, 16 KB header limit, name length limit; each has a range, so none can be turned off | `backend/internal/config/config_test.go`, `backend/internal/api/api_test.go` |
