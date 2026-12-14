#!/bin/sh
# Puts the pinned cargo-deny release in .tools/bin, checked against its SHA-256 first, and prints that folder.
# Usage: scripts/tools.sh
set -eu
cd "$(dirname "$0")/.."
version=0.22.3
case "$(uname -m)" in
  x86_64 | amd64)
    arch=x86_64
    sha256=f035cdae94653ba549241b4ef9e442b35649e9f7f5c1ee462381571763a9ff8c
    ;;
  aarch64 | arm64)
    arch=aarch64
    sha256=7058ed596d0c395c793f8b9da2a5f9c1701bcf80988bead0e3774b30fc15b68d
    ;;
  *) echo "tools.sh: no cargo-deny build for $(uname -m)" >&2; exit 1 ;;
esac
bin="$(pwd)/.tools/bin"
if [ ! -x "$bin/cargo-deny" ] || ! "$bin/cargo-deny" --version | grep -q " $version\$"; then
  name="cargo-deny-$version-$arch-unknown-linux-musl"
  tmp=$(mktemp -d)
  trap 'rm -rf "$tmp"' EXIT
  curl -fsSL --proto =https --retry 3 -o "$tmp/$name.tar.gz" \
    "https://github.com/EmbarkStudios/cargo-deny/releases/download/$version/$name.tar.gz"
  echo "$sha256  $tmp/$name.tar.gz" | sha256sum -c - >&2
  tar -C "$tmp" -xzf "$tmp/$name.tar.gz"
  mkdir -p "$bin"
  mv "$tmp/$name/cargo-deny" "$bin/cargo-deny"
fi
echo "$bin"
