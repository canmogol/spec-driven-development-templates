# Backend: Java

Status: phase 2. This folder holds only this README; `new-project.sh` writes a stub `backend/README.md`.

## Will contain

| Item | From the inventory |
| --- | --- |
| Maven build with the wrapper (`mvnw`, checksum-verified), Java 25 | stack: java |
| `javac -Xlint:all` with warnings as errors; Error Prone | stack: java (build checks) |
| Checkstyle (`config/checkstyle.xml`) in `validate` | stack: java |
| An architecture test: HTTP clients, sockets, processes and `System.getenv` only in their own classes; named threads; `Locale.ROOT` | stack: java (code conventions) |
| JUnit 5 tests; property tests on seeded generated inputs (plain JUnit); an `Await.until` helper instead of sleeps | stack: java |
| Jazzer fuzz tests whose seeds replay in every `mvn test`; fuzzing nightly | stack: java |
| PIT mutation testing nightly with a per-module threshold | stack: java |
| JaCoCo, SpotBugs with FindSecBugs as reports; summary scripts for the job summary | stack: java |
| OWASP dependency-check on pom changes and nightly (CVSS 7 fails; suppressions with an end date) | stack: java |
| CodeQL `java-kotlin`, `security-extended` | stack: java |
| Maven cache and a retrying resolve step (Maven Central's 429s) | stack: java |
| Dependabot `maven`: weekly, minor and patch grouped, majors alone | stack: java |
| `scripts/set-version.sh`: the version lives only in the pom | stack: java |

## TODO (phase 2)

1. Pick the HTTP framework (none chosen yet; see the open questions in the PR).
2. A sample endpoint with its OpenAPI contract, contract test and integration test.
3. The `backend` CI job, `codeql.yml` and `dependencies.yml` entries, pinned like the common job.
