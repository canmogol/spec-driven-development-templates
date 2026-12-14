#!/bin/sh
# Every check the cli CI job runs, in its order; the same commands run locally. Stops at the first failure.
set -eu
cd "$(dirname "$0")/.."
step() { printf '\n== %s\n' "$*"; }

# The wrapper downloads Maven on first use (CI caches it); Maven Central sometimes refuses a runner (429), so try four
# times, waiting 15, 30 and 60 seconds between tries.
pause=15
until ./mvnw --quiet --version >/dev/null; do
  [ "$pause" -le 60 ] || exit 1
  sleep "$pause"
  pause=$((pause * 2))
done

step "JVM: enforcer, format check, -Xlint:all -Werror with Error Prone, unit and architecture tests"
./mvnw -B verify
step "native binary"
bin=$(scripts/build.sh)
step "smoke run of the native binary"
scripts/smoke.sh "$bin"
