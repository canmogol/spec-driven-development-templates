#!/bin/sh
# The nightly checks, too slow for pull requests:
#   1. PIT mutation testing, failing under 80% killed (pom.xml, profile mutation);
#   2. OWASP dependency-check, failing at CVSS 7 (profile vulnerabilities); skipped without NVD_API_KEY, since the NVD
#      download without a key takes hours;
#   3. a native build with --future-defaults=all, as a report: a failure warns and doesn't fail the run.
# Usage: scripts/nightly.sh
set -eu
cd "$(dirname "$0")/.."
step() { printf '\n== %s\n' "$*"; }

step "mutation testing"
./mvnw -B -Pmutation verify
step "dependency-check"
if [ -n "${NVD_API_KEY:-}" ]; then
  ./mvnw -B -Pvulnerabilities -DskipTests verify
else
  echo "::warning::NVD_API_KEY isn't set, so OWASP dependency-check was skipped (docs/testing/README.md)"
fi
step "native build with --future-defaults=all (report)"
if ./mvnw -B -Pnative -DskipTests "-Dnative.extra=--future-defaults=all" package; then
  echo "the native build passes with --future-defaults=all"
else
  echo "::warning::the native build fails with --future-defaults=all; a future GraalVM release will need a change"
fi
