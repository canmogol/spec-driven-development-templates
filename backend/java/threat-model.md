# Rows for docs/threat-model.md

new-project.sh appends each table row below to the table under the same heading of that file in the project;
when it adds rows to a table, that table's placeholder rows go first. This file is not copied.

## Trust boundaries and entry points

| Boundary | Entry points | Checked by |
| --- | --- | --- |
| Network to backend | `GET /health`, `GET /api/hello?name=` on 127.0.0.1:8080 (`HOST`, `PORT`) | `Host` in `BACKEND_ALLOWED_HOSTS`; name length and printable characters (`BACKEND_MAX_NAME_LENGTH`), 16 KB of headers, 1 MB of body, `BACKEND_CONNECTION_TIMEOUT_SECONDS`, `BACKEND_IDLE_TIMEOUT_SECONDS` |

## Threats

| ID | Threat | Mitigation | Test |
| --- | --- | --- | --- |
| T-NN | Anyone on the network reaches the sample backend, which has no authentication | `server.address` is 127.0.0.1 unless `HOST` says otherwise | `backend/src/test/java/app/backend/config/ApplicationPropertiesTest.java` |
| T-NN | An oversized or slow request, a client that stops reading, or an idle connection ties up the server | 16 KB header limit, 1 MB body limit, name length limit, connection and keep-alive timeouts, each with a range | `ApplicationPropertiesTest`, `BackendPropertiesTest`, `HelloControllerTest`, `ServerLimitsTest` |
| T-NN | A web page reaches the loopback backend through DNS rebinding (its own name resolving to 127.0.0.1), as same-origin | Every request's `Host` must be in `BACKEND_ALLOWED_HOSTS`, else 421 from the first filter | `HostCheckTest`, `BackendPropertiesTest`, `contract/examples/host-not-allowed.json` |
