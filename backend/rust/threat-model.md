# Rows for docs/threat-model.md

new-project.sh appends each table row below to the table under the same heading of that file in the project;
when it adds rows to a table, that table's placeholder rows go first. This file is not copied.

## Trust boundaries and entry points

| Boundary | Entry points | Checked by |
| --- | --- | --- |
| Network to backend | `GET /health`, `GET /api/hello?name=` on 127.0.0.1:8080 (`HOST`, `PORT`) | `Host` in `ALLOWED_HOSTS`; name length and printable characters (`MAX_NAME_LENGTH`), `READ_TIMEOUT_SECONDS`, `WRITE_TIMEOUT_SECONDS` |

## Threats

| ID | Threat | Mitigation | Test |
| --- | --- | --- | --- |
| T-NN | Anyone on the network reaches the sample backend, which has no authentication | It listens on 127.0.0.1 unless `HOST` says otherwise; `HOST` takes only an IP address | `backend/src/config.rs` (tests) |
| T-NN | A long or unprintable name reaches the greeting | Name length limit with a range, printable characters only | `backend/src/lib.rs` (tests), `backend/tests/http.rs` |
| T-NN | A slow request, a slow handler, a client that stops reading, or an idle connection ties up the server | Header read timeout (idle connections too), a deadline on handling, a write deadline on the connection; each timeout has a range | `backend/tests/http.rs`, `backend/src/server.rs` (tests), `backend/src/config.rs` (tests) |
| T-NN | A web page reaches the loopback backend through DNS rebinding (its own name resolving to 127.0.0.1), as same-origin | Every request's `Host` must be in `ALLOWED_HOSTS`, else 421 before routing | `backend/tests/http.rs`, `contract/examples/host-not-allowed.json` |
