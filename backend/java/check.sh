#!/bin/sh
# The backend's checks, as CI runs them on every pull request: ./mvnw verify, which runs the enforcer (pinned plugins,
# Maven and Java versions), Spotless (google-java-format), javac with -Xlint:all -Werror and Error Prone, and the
# tests, the ArchUnit architecture test included; then the license notices against the runtime dependencies. The
# Maven wrapper checks Maven's SHA-256 before it runs.
# Run it from anywhere: backend/check.sh
set -eu
cd "$(dirname "$0")"

# The wrapper downloads Maven on first use (CI caches it); Maven Central sometimes refuses a runner (429), so try four
# times, waiting 15, 30 and 60 seconds between tries.
pause=15
until ./mvnw --quiet --version >/dev/null; do
  [ "$pause" -le 60 ] || exit 1
  sleep "$pause"
  pause=$((pause * 2))
done

./mvnw --batch-mode verify

echo "== third-party notices"
python3 -I ../scripts/third_party_notices.py check backend
