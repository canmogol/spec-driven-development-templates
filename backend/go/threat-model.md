# Rows for docs/threat-model.md

new-project.sh appends each table row below to the table under the same heading of that file in the project;
when it adds rows to a table, that table's placeholder rows go first. This file is not copied.

## Trust boundaries and entry points

| Boundary | Entry points | Checked by |
| --- | --- | --- |
| Network to backend | `GET /health`, `GET /api/hello?name=` on 127.0.0.1:8080 (`HOST`, `PORT`) | `Host` in `ALLOWED_HOSTS`; name length and printable characters (`MAX_NAME_LENGTH`), 16 KB of headers, `READ_TIMEOUT_SECONDS`, `WRITE_TIMEOUT_SECONDS`, `IDLE_TIMEOUT_SECONDS` |

## Threats

| ID | Threat | Mitigation | Test |
| --- | --- | --- | --- |
| T-NN | Anyone on the network reaches the sample backend, which has no authentication | It listens on 127.0.0.1 unless `HOST` says otherwise; `HOST` takes only an IP address | `backend/internal/config/config_test.go` |
| T-NN | A slow or oversized request, a client that reads its answer slowly, or an idle connection ties up the server | Read, write and idle timeouts, 16 KB header limit, name length limit; each has a range, so none can be turned off | `backend/internal/config/config_test.go`, `backend/cmd/server/main_test.go` |
| T-NN | A web page reaches the loopback backend through DNS rebinding (its own name resolving to 127.0.0.1), as same-origin | Every request's `Host` must be in `ALLOWED_HOSTS`, else 421 before routing | `backend/internal/api/api_test.go` (`TestHostHeader`), `contract/examples/host-not-allowed.json` |
