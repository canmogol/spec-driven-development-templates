#!/bin/sh
# Builds the native binary with GraalVM Native Image and prints its path. -Ob (a quick build) unless CLI_RELEASE=1,
# which builds fully optimized (-O2). Maven's output goes to stderr. Native builds take a few minutes and a few GB of
# memory; run one at a time.
# Usage: scripts/build.sh
set -eu
cd "$(dirname "$0")/.."
optimize=-Ob
[ "${CLI_RELEASE:-}" != 1 ] || optimize=-O2
./mvnw -B -Pnative -DskipTests "-Dnative.optimize=$optimize" package >&2
echo "$(pwd)/target/$(scripts/name.sh)"
