#!/bin/sh
# The backend's checks, as CI runs them on every pull request: ./mvnw verify, which runs the enforcer (pinned plugins,
# Maven and Java versions), Spotless (google-java-format), javac with -Xlint:all -Werror and Error Prone, and the
# tests, the ArchUnit architecture test included. The Maven wrapper checks Maven's SHA-256 before it runs.
# Run it from anywhere: backend/check.sh
set -eu
cd "$(dirname "$0")"

# The wrapper downloads Maven on first use; Maven Central sometimes refuses a runner (429), so try three times.
attempt=1
until ./mvnw --quiet --version >/dev/null; do
  [ "$attempt" -lt 3 ] || exit 1
  attempt=$((attempt + 1))
  sleep 15
done

./mvnw --batch-mode verify
