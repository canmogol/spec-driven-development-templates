#!/bin/sh
# Every check the cli CI job runs, in its order; the same commands run locally. Stops at the first failure.
set -eu
cd "$(dirname "$0")/.."
step() { printf '\n== %s\n' "$*"; }

step "JVM: enforcer, format check, -Xlint:all -Werror with Error Prone, unit and architecture tests"
./mvnw -B verify
step "native binary"
bin=$(scripts/build.sh)
step "smoke run of the native binary"
scripts/smoke.sh "$bin"
