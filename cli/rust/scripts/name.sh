#!/bin/sh
# Prints the program's name from its one place, Cargo.toml's [package] name (the binary and CARGO_PKG_NAME follow
# it). Rename the program there, then run cargo build (Cargo.lock), rename CARGO_BIN_EXE_ in tests/cli.rs and rewrite
# the golden files and the docs that show it.
set -eu
awk '/^\[/ { section = $0 } section == "[package]" && /^name *=/ { gsub(/.*= *"|".*/, ""); print; exit }' \
  "$(dirname "$0")/../Cargo.toml"
