#!/bin/sh
# Packs a built binary for a release: OUTDIR/NAME-TARGET.tar.gz holding NAME-TARGET/ (NAME: scripts/name.sh) with
# the binary, cli/README.md as README.md, the repository's LICENSE when it has one, and the license notices of what
# the binary is built from: cli/THIRD-PARTY-NOTICES.md and cli/third-party-licenses/ (scripts/third_party_notices.py
# writes them). Two runs on the same binary give the same bytes (sorted names, fixed times and owners, gzip without a
# timestamp).
# Usage: scripts/package.sh BIN TARGET OUTDIR    (TARGET: linux-amd64 or linux-arm64); prints the archive's path
set -eu
if [ $# -ne 3 ]; then
  echo "usage: scripts/package.sh BIN TARGET OUTDIR" >&2
  exit 2
fi
bin=$1 target=$2 out=$3
case "$target" in
  linux-amd64 | linux-arm64) ;;
  *) echo "package.sh: unknown target $target (linux-amd64, linux-arm64)" >&2; exit 2 ;;
esac
[ -f "$bin" ] || { echo "package.sh: no binary at $bin" >&2; exit 1; }
cli=$(cd "$(dirname "$0")/.." && pwd)
[ -f "$cli/THIRD-PARTY-NOTICES.md" ] || {
  echo "package.sh: no cli/THIRD-PARTY-NOTICES.md; run python3 -I scripts/third_party_notices.py update cli" >&2
  exit 1
}
name=$("$cli/scripts/name.sh")
root=$(cd "$cli/.." && pwd)
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
dir="$work/$name-$target"
mkdir -p "$dir" "$out"
cp "$bin" "$dir/$name"
cp "$cli/README.md" "$dir/README.md"
[ ! -f "$root/LICENSE" ] || cp "$root/LICENSE" "$dir/LICENSE"
cp "$cli/THIRD-PARTY-NOTICES.md" "$dir/THIRD-PARTY-NOTICES.md"
[ ! -d "$cli/third-party-licenses" ] || cp -R "$cli/third-party-licenses" "$dir/third-party-licenses"
find "$dir" -type d -exec chmod 755 {} +
find "$dir" -type f -exec chmod 644 {} +
chmod 755 "$dir/$name"
tar -C "$work" --sort=name --mtime=@0 --owner=0 --group=0 --numeric-owner -cf - "$name-$target" \
  | gzip -n -9 > "$out/$name-$target.tar.gz"
echo "$out/$name-$target.tar.gz"
