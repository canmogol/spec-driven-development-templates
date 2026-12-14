# Rows for docs/threat-model.md

new-project.sh appends each table row below to the table under the same heading of that file in the project;
when it adds rows to a table, that table's placeholder rows go first. This file is not copied.

## Trust boundaries and entry points

| Boundary | Entry points | Checked by |
| --- | --- | --- |
| Network to backend | `GET /health`, `GET /api/hello?name=` on 127.0.0.1:8080 (`HOST`, `PORT`) | Name length and printable characters (`MAX_NAME_LENGTH`) |

## Threats

| ID | Threat | Mitigation | Test |
| --- | --- | --- | --- |
| T-NN | Anyone on the network reaches the sample backend, which has no authentication | It listens on 127.0.0.1 unless `HOST` says otherwise; `HOST` takes only an IP address | `backend/test/config.test.ts` |
| T-NN | A long or unprintable name reaches the greeting | Name length limit with a range, printable characters only | `backend/test/app.test.ts`, `backend/test/config.test.ts` |
