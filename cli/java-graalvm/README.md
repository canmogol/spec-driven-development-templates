# CLI: Java on GraalVM Native Image

Status: phase 2. This folder holds only this README; `new-project.sh` writes a stub `cli/README.md`.

## Will contain

| Item | From the inventory |
| --- | --- |
| Everything in `backend/java/` that applies: Maven wrapper, `-Xlint:all`, Error Prone, Checkstyle, architecture test, JUnit, Jazzer, PIT, reports, CodeQL, dependency-check | stack: java |
| Oracle GraalVM 25 (the long-term line; Dependabot ignores later Innovation releases) | stack: java-graalvm |
| A constitution article: every dependency builds and runs under Native Image before it is adopted | stack: java-graalvm (Article IX) |
| Reachability metadata kept in the repo; a native smoke binary that runs the risky paths | stack: java-graalvm |
| Native builds with `-Ob` on PRs, fully optimized on the default branch and releases | stack: java-graalvm |
| Nightly native build with `--future-defaults=all` as a report | stack: java-graalvm |
| Develop and test on the JVM; native builds in CI | stack: java-graalvm |

## TODO (phase 2)

1. Pick the argument parser (none chosen yet).
2. A sample command with JVM and native tests.
3. The `cli` CI job per Linux target and the release workflow.
