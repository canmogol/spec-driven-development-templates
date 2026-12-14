#!/bin/sh
# The nightly checks, too slow for pull requests: mutation testing with cargo-mutants. A mutant that no test catches
# fails the run and names the line; add the test that catches it.
# Usage: scripts/nightly.sh
set -eu
cd "$(dirname "$0")/.."
version=27.1.0
tools="$(pwd)/.tools"
if ! "$tools/bin/cargo-mutants" --version 2>/dev/null | grep -q " $version\$"; then
  # --locked: the versions in cargo-mutants' own Cargo.lock, each checked against crates.io's checksums.
  cargo install --locked --root "$tools" "cargo-mutants@$version"
fi
PATH="$tools/bin:$PATH" cargo mutants --locked --no-shuffle
