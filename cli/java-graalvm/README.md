# {{PROJECT_NAME}} — CLI

`{{PROJECT_SLUG}}`, the command-line program: Java 25 with [picocli](https://picocli.info), built as a GraalVM native
image for linux-amd64 and linux-arm64 (linked against glibc).

## Use

```sh
{{PROJECT_SLUG}} hello --name Ada          # Hello, Ada!
{{PROJECT_SLUG}} hello --name Ada --json   # {"greeting":"Hello, Ada!"}
{{PROJECT_SLUG}} --version                 # {{PROJECT_SLUG}} 0.1.0
{{PROJECT_SLUG}} --help
```

### Exit codes

| Code | Meaning |
| --- | --- |
| 0 | Done |
| 1 | The command ran and failed, for example writing its output |
| 2 | Bad usage: no command, an unknown command or option, a missing or empty `--name`, extra arguments |

Errors go to stderr, results to stdout. `scripts/smoke.sh` and the tests check every code.

## Layout

| Path | What |
| --- | --- |
| `src/main/java/cli/Main.java` | The program and the one place the process exits |
| `src/main/java/cli/HelloCommand.java` | The `hello` command |
| `src/main/resources/META-INF/native-image/` | Reachability metadata kept in the repository; picocli-codegen writes the commands' own at compile time |
| `src/test/java/cli/` | `MainTest` (the command line, golden help texts) and `ArchitectureTest` (ArchUnit) |
| `pom.xml` | The one place the version lives; a release tag must match it |
| `.mvn/` | Maven wrapper settings (with the distribution's SHA-256), compiler exports for Error Prone, `--strict-checksums` |
| `scripts/` | `check.sh` (every CI check), `build.sh`, `smoke.sh`, `nightly.sh` and the release scripts |

## Rules

- Develop and test on the JVM (`./mvnw verify`); the native image is built in CI and for releases.
- Every dependency builds and runs as a native image, on linux-amd64 and linux-arm64, before it is adopted: add it,
  run `scripts/check.sh` (which builds the native image and smoke-runs it), and add reachability metadata if it needs
  any.
- GraalVM stays on JDK 25, the long-term line; a newer release is a decision.

## Build and test

Oracle GraalVM for JDK 25 with `native-image` (`JAVA_HOME`). `./mvnw` downloads the pinned Maven and checks it.

```sh
scripts/check.sh           # enforcer, format check, -Xlint:all -Werror with Error Prone, tests, native build, smoke run
./mvnw verify              # the JVM part only
scripts/build.sh           # target/{{PROJECT_SLUG}} with -Ob; CLI_RELEASE=1 for -O2
scripts/release-check.sh   # the archive, SHA256SUMS and install.sh against the local build
scripts/nightly.sh         # PIT, dependency-check (with NVD_API_KEY), --future-defaults=all report
./mvnw spotless:apply      # format the code
./mvnw test -Dgolden.update=true   # rewrite the golden help texts
```

## Install a release

```sh
curl -fsSLO https://github.com/OWNER/REPO/releases/latest/download/install.sh
sh install.sh --require-attestation
```

`install.sh` checks the archive's SHA-256 and, with `gh` logged in, its build provenance attestation; see
`cli/docs/releasing.md`.
