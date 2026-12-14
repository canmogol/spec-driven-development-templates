# {{PROJECT_NAME}} — Backend (Java, Spring Boot)

An HTTP API on Spring Boot (Spring MVC), Java 25, built with the Maven wrapper.

## Layout

| Path | What it is |
| --- | --- |
| `src/main/java/app/backend/api/` | `HelloController` (`GET /health`, `GET /api/hello?name=X`) and the greeting rule |
| `src/main/java/app/backend/config/` | `BackendProperties`: the backend's settings and their limits |
| `src/main/resources/application.properties` | Port, shutdown and request limits |
| `src/test/java/` | JUnit 5 tests and the ArchUnit architecture test |
| `mvnw`, `.mvn/` | The Maven wrapper (Maven pinned by SHA-256), JVM flags for Error Prone, retry settings |
| `check.sh` | Every check CI runs on a pull request |

Rename the `app.backend` package and the `app:backend` coordinates for your project.

## Run and check

Needs Java 25.

```sh
backend/check.sh                         # ./mvnw verify: enforcer, Spotless, -Werror with Error Prone, tests
(cd backend && ./mvnw spotless:apply)    # fix the formatting
(cd backend && ./mvnw spring-boot:run)   # serves on 127.0.0.1:8080
curl -s '127.0.0.1:8080/api/hello?name=Ada'
(cd backend && ./mvnw -Pmutation verify) # PIT, as the nightly job runs it
```

## Settings

| Property | Environment variable | Default | Range |
| --- | --- | --- | --- |
| `server.address` | `HOST` | 127.0.0.1 (this machine only) | An IP address; `0.0.0.0` in a container |
| `server.port` | `PORT` | 8080 | — |
| `backend.max-name-length` | `BACKEND_MAX_NAME_LENGTH` | 64 | 1–1024 characters |

## Rules the architecture test enforces

| Only in | What |
| --- | --- |
| `app.backend.config` | `System.getenv` |
| `app.backend.process` | `ProcessBuilder`, `Runtime.exec` |
| `app.backend.outbound` | `java.net.http`, `java.net.Socket`, Spring's `RestClient` and `RestTemplate` |
