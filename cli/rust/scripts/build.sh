#!/bin/sh
# Builds the static (musl) release binary for this machine's Linux target and prints its path.
# Usage: scripts/build.sh
set -eu
cd "$(dirname "$0")/.."
case "$(uname -m)" in
  x86_64 | amd64) triple=x86_64-unknown-linux-musl ;;
  aarch64 | arm64) triple=aarch64-unknown-linux-musl ;;
  *) echo "build.sh: no target for $(uname -m)" >&2; exit 1 ;;
esac
RUSTFLAGS="-D warnings" cargo build --release --locked --target "$triple" >&2
echo "$(pwd)/target/$triple/release/$(scripts/name.sh)"
