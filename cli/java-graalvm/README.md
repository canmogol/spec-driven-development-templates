# {{PROJECT_NAME}} — CLI (Java, picocli, GraalVM Native Image)

`{{CLI_NAME}}`, the command-line program: Java 25 with [picocli](https://picocli.info), built as a GraalVM native
image for linux-amd64 and linux-arm64 (linked against glibc).

## Use

```sh
{{CLI_NAME}} hello --name Ada          # Hello, Ada!
{{CLI_NAME}} hello --name Ada --json   # {"greeting":"Hello, Ada!"}
{{CLI_NAME}} --version                 # {{CLI_NAME}} 0.1.0
{{CLI_NAME}} --help
```

### Exit codes

| Code | Meaning |
| --- | --- |
| 0 | Done |
| 1 | The command ran and failed, for example writing its output (`--help` and `--version` included) |
| 2 | Bad usage: no command, an unknown command or option, a missing or empty `--name`, extra arguments |

Errors go to stderr, results to stdout; a usage error prints the message and the command's usage. `scripts/smoke.sh`
and the tests check every code.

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
./check.sh                 # everything the CI job runs: scripts/check.sh, then scripts/release-check.sh
scripts/check.sh           # enforcer, format check, -Xlint:all -Werror with Error Prone, tests, native build, smoke run
./mvnw verify              # the JVM part only
scripts/build.sh           # target/{{CLI_NAME}} with -Ob; CLI_RELEASE=1 for -O2
scripts/release-check.sh   # the archive, SHA256SUMS and install.sh against the local build
scripts/nightly.sh         # PIT, osv-scanner on the CycloneDX list, --future-defaults=all report
./mvnw spotless:apply      # format the code
./mvnw test -Dgolden.update=true   # rewrite the golden help texts
```

## Install a release

```sh
curl -fsSLO https://github.com/{{REPO}}/releases/latest/download/install.sh
sh install.sh --require-attestation
```

`install.sh` checks the archive's SHA-256 and, with `gh` logged in, its build provenance attestation; see
`cli/docs/releasing.md`.

## Third-party notices

`THIRD-PARTY-NOTICES.md` lists every third-party jar Native Image compiles in, with Native Image's own runtime (GFTC),
with its version, license and copyright, and carries each NOTICE file whole; `third-party-licenses/` holds the packages'
other license files and the text of each license used. Both are written from `./mvnw dependency:list` (runtime scope) by
`scripts/third_party_notices.py` (settings: `third-party-notices.json`); `check.sh` fails when they differ from it or a
license isn't allowed.

1. After a dependency change, from the project's top folder: `python3 -I scripts/third_party_notices.py update cli`, and
   commit both with the change.
2. A license the check refuses: read the package's license. If it may ship, add an exception for the package in
   `third-party-notices.json` with `license` (as the check names it), `allow` and `why`; a license every part may use
   goes in `config/license-allowlist.json`. Otherwise drop or replace the dependency.
3. Every release archive carries them, and `install.sh` puts them in `share/doc/{{CLI_NAME}}` beside the binary's folder
   (`cli/docs/releasing.md`).

4. The binary includes Native Image's runtime under the GraalVM Free Terms and Conditions (GFTC). They allow shipping
   it free of charge, not distributing it for a fee: to sell the binary, build it with GraalVM Community Edition or
   under another Oracle license, and change the built-in row in `third-party-notices.json`.

## Remove the sample

The sample is the `hello` command. Once the first real command exists, remove it from these places (a test in
the templates checks that each path exists):

| Where | What |
| --- | --- |
| `cli/src/main/java/cli/HelloCommand.java`, `cli/src/main/java/cli/Greeting.java` | The whole files; `Main`'s `subcommands` entry |
| `cli/src/test/java/cli/MainTest.java` | The `hello` cases |
| `cli/testdata/golden/hello-help.txt` | The whole file; `./mvnw test -Dgolden.update=true` writes the new command's |
| `cli/scripts/smoke.sh` | The `hello` lines |
| `cli/README.md` | The `hello` lines under Use |
| `docs/testing/README.md` | `hello` in the `(CLI)` rows |
