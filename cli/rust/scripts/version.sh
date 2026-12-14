#!/bin/sh
# Prints the version from its one place, Cargo.toml's [package] version.
set -eu
awk '/^\[/ { section = $0 } section == "[package]" && /^version *=/ { gsub(/.*= *"|".*/, ""); print; exit }' \
  "$(dirname "$0")/../Cargo.toml"
