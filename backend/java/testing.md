# Rows the generator adds to the project's docs/testing/README.md

## Tests

| Layer | What | Where | Runs |
| --- | --- | --- | --- |
| Unit (backend) | The greeting rule, the settings and their limits, `backend.allowed-hosts` as Spring binds it and its default from `HOST`, the `Host` forms (JUnit 5, AssertJ) | `backend/src/test/java/` | CI `backend`, every PR |
| Property (backend) | The greeting rule on 2,000 seeded random strings; the seed is in the failure message (`-Dproperty.seed=N` replays it) | `backend/src/test/java/app/backend/api/GreetingTest.java` | CI `backend`, every PR |
| HTTP (backend) | `GET /health` and `GET /api/hello` through the real server on a random port; 421 for a `Host` not allowed, on every path and method | `backend/src/test/java/app/backend/api/HelloControllerTest.java`, `HostCheckTest.java` | CI `backend`, every PR |
| Server limits (backend) | Through the real server with 1-second limits: a slow request and an idle connection are cut off | `backend/src/test/java/app/backend/api/ServerLimitsTest.java` | CI `backend`, every PR |
| Architecture (backend) | ArchUnit: `System.getenv`, `ProcessBuilder` and outbound clients only in their own packages | `backend/src/test/java/app/backend/ArchitectureTest.java` | CI `backend`, every PR |
| Mutation (backend) | PIT on `app.backend.api` and `app.backend.config`; fails below `mutationThreshold` (70) | `backend/pom.xml`, profile `mutation` | Nightly |

## Checks

| Check | Where | Fails on |
| --- | --- | --- |
| Maven wrapper SHA-256 (`distributionSha256Sum`) | CI `backend` (`backend/check.sh`) | A Maven download that differs from the pinned sum |
| `--strict-checksums` (`backend/.mvn/maven.config`) | CI `backend` | An artifact whose checksum differs from the repository's |
| Maven Enforcer | CI `backend` | A plugin without a pinned version, an older Maven or Java |
| Spotless, google-java-format | CI `backend` | A file not in the format (`./mvnw spotless:apply` fixes it) |
| `javac -Xlint:all -Werror` | CI `backend` | Any compiler warning |
| Error Prone (every finding as a warning, so `-Werror` fails on it) | CI `backend` | Its findings |
| osv-scanner on the CycloneDX dependency list | CI `backend vulnerabilities`: nightly and when `pom.xml` changes | A known vulnerability in any dependency, test scope included |
| CodeQL `java-kotlin`, `security-extended` | CI `backend codeql`: PRs touching `backend/`, pushes, weekly | Its alerts (code scanning) |

## Not done and why

| Not done | Why | Instead |
| --- | --- | --- |
| Fuzzing with Jazzer (backend) | Another agent and plugin for a two-endpoint sample | The seeded property test |
| Coverage report with JaCoCo (backend) | Kept the build small; add it with the first real module | PIT nightly |
| OWASP dependency-check | Needs an NVD API key and a long first download | osv-scanner nightly |
| OpenAPI file and generated clients (backend) | The sample has two endpoints; add `contract/openapi.yaml` with the first real one and generate the frontend's and CLI's clients from it | HTTP tests on the responses; with a frontend or CLI part, `contract/examples/` replayed against the running backend in CI `contract` |
