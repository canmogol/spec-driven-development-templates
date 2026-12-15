# Rows for product/tech-stack.md

new-project.sh appends each table row below to the table under the same heading of that file in the project;
when it adds rows to a table, that table's placeholder rows go first. This file is not copied.

## Tools of the parts

| Part | Tool | Use | Version in |
| --- | --- | --- | --- |
| Backend | Java, Spring Boot | Server | `backend/pom.xml` |
| Backend | Maven wrapper | Build | `backend/.mvn/wrapper/maven-wrapper.properties` |
| Backend | Error Prone, Spotless, ArchUnit, PIT, osv-scanner | Checks and tests | `backend/pom.xml`, `.github/workflows/backend-nightly.yml` |

## Limits

| Limit | Default | Where it is set |
| --- | --- | --- |
| Name length on `/api/hello` | 64 characters (1 to 1024) | `BACKEND_MAX_NAME_LENGTH` |
| Request headers | 16 KB | `backend/src/main/resources/application.properties` |
| Request body read before refusing | 1 MB | `backend/src/main/resources/application.properties` |
| Each wait on the client, reading or writing | 10 s (1 to 300) | `BACKEND_CONNECTION_TIMEOUT_SECONDS` |
| Time a kept-alive connection waits for its next request | 60 s (1 to 3600) | `BACKEND_IDLE_TIMEOUT_SECONDS` |
| Host names a request may name | `localhost`, `127.0.0.1`, `::1`, `HOST` (1 to 16) | `BACKEND_ALLOWED_HOSTS` |
