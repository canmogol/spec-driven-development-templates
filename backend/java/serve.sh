#!/bin/sh
# Builds the backend and runs it in the foreground on HOST and PORT (default 127.0.0.1:8080) until it gets SIGINT or
# SIGTERM. The checks that need the real backend start it through this script, whatever the stack: the browser checks
# (E2E_BACKEND), scripts/backend.py (contract replay) and the CLI smoke run against the backend.
# Usage: backend/serve.sh [build | run]   (no argument: build, then run)
set -eu
cd "$(dirname "$0")"
build() {
  ./mvnw --batch-mode --quiet -DskipTests package >&2
}
run() {
  set -- target/backend-*.jar
  [ -f "$1" ] || { echo "serve.sh: no jar in target/; run backend/serve.sh build" >&2; exit 1; }
  exec java -jar "$1"
}
case "${1:-all}" in
  build) build ;;
  run) run ;;
  all) build && run ;;
  *) echo "usage: backend/serve.sh [build | run]" >&2; exit 2 ;;
esac
