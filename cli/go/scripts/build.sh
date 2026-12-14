#!/bin/sh
# Builds one static binary for this machine's Linux target and prints its path. The same commit gives the same bytes:
# no cgo, no file paths (-trimpath), no build or VCS stamps.
# Usage: scripts/build.sh [OUT]   (default: dist/NAME, NAME from scripts/name.sh)
set -eu
cd "$(dirname "$0")/.."
out=${1:-"dist/$(scripts/name.sh)"}
CGO_ENABLED=0 go build -trimpath -buildvcs=false -ldflags="-s -w -buildid=" -o "$out" . >&2
echo "$(cd "$(dirname "$out")" && pwd)/$(basename "$out")"
