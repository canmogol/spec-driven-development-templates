# {{PROJECT_NAME}} — Backend (Java, Spring Boot)

An HTTP API on Spring Boot (Spring MVC), Java 25, built with the Maven wrapper.

## Layout

| Path | What it is |
| --- | --- |
| `src/main/java/app/backend/api/` | `HelloController` (`GET /health`, `GET /api/hello?name=X`), the greeting rule, `HostCheck` (421) |
| `src/main/java/app/backend/config/` | `BackendProperties`: the backend's settings and their limits; `HostNames`: the `Host` forms |
| `src/main/resources/application.properties` | Port, shutdown, request limits, Tomcat's timeouts |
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
| `backend.connection-timeout-seconds` | `BACKEND_CONNECTION_TIMEOUT_SECONDS` | 10 | 1–300: every wait on the client, reading the request or writing the answer (Tomcat's `connectionTimeout`) |
| `backend.idle-timeout-seconds` | `BACKEND_IDLE_TIMEOUT_SECONDS` | 60 | 1–3600: a kept-alive connection's wait for its next request (Tomcat's `keepAliveTimeout`) |
| `backend.allowed-hosts` | `BACKEND_ALLOWED_HOSTS` | `localhost`, `127.0.0.1`, `::1`, plus `HOST` unless it is `0.0.0.0` or `::` | 1–16 host names or IP addresses, comma-separated, no ports; `*`, `0.0.0.0` and `::` refused, set but empty refused |

`application.properties` hands the two timeouts to Tomcat (`server.tomcat.connection-timeout`,
`server.tomcat.keep-alive-timeout`), so `BackendProperties` range-checks the values Tomcat runs with. Tomcat has no
separate write timeout and no deadline for handling a whole request: the connection timeout bounds each wait for the
client in both directions (a slow request, a client that stops reading), and a request that is being handled runs
until it is done.

## The `Host` check

`HostCheck`, the first servlet filter, answers 421 with the JSON error shape to every request whose `Host` (without
its port, in any case) isn't in `backend.allowed-hosts`, on every path and method, before Spring MVC sees it. It
stops DNS rebinding: a hostile page whose own name resolves to this machine is same-origin to the browser, but its
requests carry its name. Behind a proxy or on a public name, set `BACKEND_ALLOWED_HOSTS` to the names clients use.

## Rules the architecture test enforces

| Only in | What |
| --- | --- |
| `app.backend.config` | `System.getenv` |
| `app.backend.process` | `ProcessBuilder`, `Runtime.exec` |
| `app.backend.outbound` | `java.net.http`, `java.net.Socket`, Spring's `RestClient` and `RestTemplate` |

## Third-party notices

`THIRD-PARTY-NOTICES.md` lists every third-party jar on the runtime class path, with Spring Boot's loader, with its
version, license and copyright, and carries each NOTICE file whole; `third-party-licenses/` holds the packages' other
license files and the text of each license used. Both are written from `./mvnw dependency:list` (runtime scope) by
`scripts/third_party_notices.py` (settings: `third-party-notices.json`); `check.sh` fails when they differ from it or a
license isn't allowed.

1. After a dependency change, from the project's top folder: `python3 -I scripts/third_party_notices.py update backend`,
   and commit both with the change.
2. A license the check refuses: read the package's license. If it may ship, add an exception for the package in
   `third-party-notices.json` with `license` (as the check names it), `allow` and `why`; a license every part may use
   goes in `config/license-allowlist.json`. Otherwise drop or replace the dependency.
3. The notices stay in `backend/`; ship them with the server's jar. Logback and the Jakarta annotations are dual
   licensed (EPL-2.0 and LGPL-2.1 or GPL-2.0 with the Classpath exception); their exceptions say why they may ship.

## Remove the sample

The sample is `GET /api/hello` and its name limit; `GET /health` stays. Once the first real endpoint exists,
remove the sample from these places (a test in the templates checks that each path exists):

| Where | What |
| --- | --- |
| `backend/src/main/java/app/backend/api/Greeting.java` | The whole file |
| `backend/src/main/java/app/backend/api/HelloController.java` | `hello` and its error handler; `health` stays |
| `backend/src/main/java/app/backend/config/BackendProperties.java` | `maxNameLength` |
| `backend/src/main/resources/application.properties` | `backend.max-name-length` |
| `backend/src/test/java/app/backend/api/GreetingTest.java` | The whole file |
| `backend/src/test/java/app/backend/api/HelloControllerTest.java` | The `/api/hello` cases |
| `backend/src/test/java/app/backend/config/BackendPropertiesTest.java` | The `maxNameLength` cases |
| `backend/README.md` | The name-length settings row and the `curl` line |
| `docs/testing/README.md` | The greeting in the `(backend)` rows |
| `contract/examples/hello.json` (with a client part) | The whole file |
