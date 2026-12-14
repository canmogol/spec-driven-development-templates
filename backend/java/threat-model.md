# Rows for docs/threat-model.md

new-project.sh appends each table row below to the table under the same heading of that file in the project;
when it adds rows to a table, that table's placeholder rows go first. This file is not copied.

## Trust boundaries and entry points

| Boundary | Entry points | Checked by |
| --- | --- | --- |
| Network to backend | `GET /health`, `GET /api/hello?name=` on 127.0.0.1:8080 (`HOST`, `PORT`) | Name length and printable characters (`BACKEND_MAX_NAME_LENGTH`), 16 KB of headers, 1 MB of body |

## Threats

| ID | Threat | Mitigation | Test |
| --- | --- | --- | --- |
| T-NN | Anyone on the network reaches the sample backend, which has no authentication | `server.address` is 127.0.0.1 unless `HOST` says otherwise | `backend/src/test/java/app/backend/config/ApplicationPropertiesTest.java` |
| T-NN | An oversized request ties up the server | 16 KB header limit, 1 MB body limit, name length limit with a range | `ApplicationPropertiesTest`, `BackendPropertiesTest`, `HelloControllerTest` |
