#!/bin/sh
# Runs the built CLI against the real backend: scripts/backend.py builds the backend (backend/serve.sh), starts it on
# 127.0.0.1 on a free port, polls GET /health for a bounded time, runs this script again with API_URL set to it, and
# stops the backend when the commands are done, whatever they exit with. Nothing leaves the machine. CI's e2e-cli job
# runs it; it needs the backend's toolchain and the CLI's.
#
# The sample CLI has no command that calls the API yet: add one `expect` line per command that does, with its output
# and exit code (0 done, 1 the API refused or couldn't be reached, 2 bad usage).
# Usage: cli/scripts/smoke-backend.sh [BIN]   (without BIN, scripts/build.sh builds one)
set -eu
cli=$(cd "$(dirname "$0")/.." && pwd)
if [ "${1:-}" != --started ]; then
  bin=${1:-}
  [ -n "$bin" ] || bin=$("$cli/scripts/build.sh")
  exec python3 -I "$cli/../scripts/backend.py" run -- "$cli/scripts/smoke-backend.sh" --started "$bin"
fi
bin=$2
name=$("$cli/scripts/name.sh")
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
fails=0

# expect CODE WANT ARGS...: the exit code, and stdout equal to WANT (with CODE 1 or 2: WANT somewhere in stderr).
expect() {
  code=$1 want=$2
  shift 2
  set +e
  "$bin" "$@" >"$work/out" 2>"$work/err" </dev/null
  got=$?
  set -e
  if [ "$got" != "$code" ]; then
    echo "FAIL $name $*: exit $got, expected $code" >&2
    sed 's/^/     /' "$work/err" >&2
    fails=$((fails + 1))
  elif [ "$code" = 0 ] && [ "$(cat "$work/out")" != "$want" ]; then
    echo "FAIL $name $*: printed $(cat "$work/out"), expected $want" >&2
    fails=$((fails + 1))
  elif [ "$code" != 0 ] && ! grep -qF -- "$want" "$work/err"; then
    echo "FAIL $name $*: expected \"$want\" on stderr, got: $(cat "$work/err")" >&2
    fails=$((fails + 1))
  else
    echo "ok   $name $* (exit $code)"
  fi
}

echo "smoke-backend: the backend answers at $API_URL"
expect 0 "Hello, Ada!" hello --name Ada
# One line per command that calls the API, for example:
#   expect 0 "no items" --api-url "$API_URL" list

[ "$fails" = 0 ] || { echo "smoke-backend: $fails failed" >&2; exit 1; }
echo "smoke-backend: pass"
