#!/bin/sh
# The backend's checks, as CI runs them on every pull request: rustfmt, clippy with every warning an error (the
# architecture rules in clippy.toml included), the tests and the build, all against Cargo.lock (--locked), and the
# license notices against the build. The Rust release comes from rust-toolchain.toml. Run it from anywhere:
# backend/check.sh
set -eu
cd "$(dirname "$0")"

echo "== cargo fmt"
cargo fmt --check

echo "== cargo clippy"
cargo clippy --all-targets --locked -- -D warnings

echo "== cargo test"
cargo test --locked

echo "== cargo build"
cargo build --locked --release

echo "== third-party notices"
python3 -I ../scripts/third_party_notices.py check backend
