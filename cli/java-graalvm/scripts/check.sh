#!/bin/sh
# Every check the cli CI job runs, in its order; the same commands run locally. Stops at the first failure.
set -eu
cd "$(dirname "$0")/.."
step() { printf '\n== %s\n' "$*"; }

# The wrapper downloads Maven on first use; Maven Central sometimes refuses a runner (429), so try three times.
attempt=1
until ./mvnw --quiet --version >/dev/null; do
  [ "$attempt" -lt 3 ] || exit 1
  attempt=$((attempt + 1))
  sleep 15
done

step "JVM: enforcer, format check, -Xlint:all -Werror with Error Prone, unit and architecture tests"
./mvnw -B verify
step "native binary"
bin=$(scripts/build.sh)
step "smoke run of the native binary"
scripts/smoke.sh "$bin"
