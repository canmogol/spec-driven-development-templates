#!/bin/sh
# Every check the cli CI job runs, in its order; the same commands run locally. Stops at the first failure.
set -eu
cd "$(dirname "$0")/.."
step() { printf '\n== %s\n' "$*"; }
PATH="$(scripts/tools.sh):$PATH"

step "cargo fmt --check"
cargo fmt --check
step "clippy, pedantic, warnings are errors"
cargo clippy --locked --all-targets -- -D warnings
step "cargo-deny: advisories, licenses, duplicate crates, sources"
cargo deny --locked check
step "tests"
RUSTFLAGS="-D warnings" cargo test --locked
step "build"
bin=$(scripts/build.sh)
step "static binary"
if command -v file >/dev/null 2>&1; then
  file "$bin" | grep -Eq 'statically linked|static-pie linked' || { file "$bin"; echo "not static"; exit 1; }
  echo "static: $(file -b "$bin" | cut -d, -f1-2)"
fi
step "smoke run of the binary"
scripts/smoke.sh "$bin"
