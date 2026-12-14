# Rows for product/tech-stack.md

new-project.sh appends each table row below to the table under the same heading of that file in the project;
when it adds rows to a table, that table's placeholder rows go first. This file is not copied.

## Tools of the parts

| Part | Tool | Use | Version in |
| --- | --- | --- | --- |
| CLI | Java, picocli, GraalVM Native Image | The command, one native binary | `cli/pom.xml`, `.github/actions/cli-setup/action.yml` |
| CLI | Maven wrapper, Error Prone, Spotless, ArchUnit, PIT, osv-scanner | Build, checks and tests | `cli/.mvn/wrapper/maven-wrapper.properties`, `cli/pom.xml` |
