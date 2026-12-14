# Testing rows of the Java (GraalVM) CLI

## Tests

| Layer | What | Where | Runs |
| --- | --- | --- | --- |
| Unit (Java CLI) | The command line in-process on the JVM: help against the golden files, version, text and JSON, every usage error, a failed write, JSON escaping (`MainTest`) | `cli/src/test/java/` | CI `cli` jobs, every PR |
| Architecture (Java CLI) | ArchUnit: only `Main.main` calls `System.exit`; no `ProcessBuilder`, `Runtime` or `java.net` | `cli/src/test/java/cli/ArchitectureTest.java` | Every PR |
| Native binary (Java CLI) | The native image runs `cli/scripts/smoke.sh`, the same cases as `MainTest`; the reachability metadata is in `src/main/resources/META-INF/native-image/` | `cli/scripts/` | Every PR (`-Ob`), each release target (`-O2`) |
| Mutation (Java CLI) | PIT; fails under 80% killed | `cli/pom.xml` profile `mutation` | Nightly (`cli-nightly`) |

## Checks

| Check | Where | Fails on |
| --- | --- | --- |
| Maven enforcer | CI `cli` jobs | Maven < 3.9.6, Java < 25, a plugin without a version, diverging dependency versions |
| Spotless (google-java-format) | CI `cli` jobs, `validate` phase | An unformatted file |
| `javac -Xlint:all -Werror` with Error Prone | CI `cli` jobs | Any warning or Error Prone finding |
| Maven `--strict-checksums` (`.mvn/maven.config`) | Every build | A download that doesn't match the repository's checksum |
| `./mvnw` distribution SHA-256 | Every build | A Maven download that doesn't match `maven-wrapper.properties` |
| osv-scanner on the CycloneDX dependency list (`./mvnw cyclonedx:makeBom`) | Nightly (`cli-nightly`), no secret needed | A known vulnerability in any dependency, test scope included |
| Native build with `--future-defaults=all` | Nightly, as a report | Warns when a future GraalVM default breaks the build |

## Not done and why

| Not done | Why | Instead |
| --- | --- | --- |
| Fuzzing (Java CLI) | Jazzer adds a native agent and a JUnit engine for one escaper | JSON escaping unit tests; add Jazzer with the first parser |
| A lockfile of Maven checksums (trusted checksums) | Maven 3's resolver keeps them under the local repository, not the project | Fixed versions, the enforcer and `--strict-checksums` |
| OWASP dependency-check (Java CLI) | Needs an `NVD_API_KEY` secret and a long first download | osv-scanner nightly |
| Native-image tests of the JUnit suite (`nativeTest`) | The smoke run covers the sample's paths | Add `-Pnative test` when code needs reflection or resources |
