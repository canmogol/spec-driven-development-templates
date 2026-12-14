#!/bin/sh
# The nightly checks, too slow for pull requests:
#   1. PIT mutation testing, failing under 80% killed (pom.xml, profile mutation);
#   2. known vulnerabilities: osv-scanner (a pinned release, checked by SHA-256) on the CycloneDX list of every
#      dependency, test scope included (./mvnw cyclonedx:makeBom); any finding fails. No API key or secret needed;
#   3. a native build with --future-defaults=all, as a report: a failure warns and doesn't fail the run.
# Usage: scripts/nightly.sh
set -eu
cd "$(dirname "$0")/.."
step() { printf '\n== %s\n' "$*"; }

osv_version=v2.7.1
case "$(uname -m)" in
  x86_64 | amd64)
    osv_file="osv-scanner_linux_amd64"
    osv_sha256=fb7dab19a8bd9bbe5c3189f09d4b7ee1820c9553a23bac202648a56efd2f6ee8
    ;;
  aarch64 | arm64)
    osv_file="osv-scanner_linux_arm64"
    osv_sha256=983d22fbad9724514e3fcc6acc83b5fa64c5ffa6b0d9f510028f22c1b223ff81
    ;;
  *) echo "nightly.sh: no osv-scanner build for $(uname -m)" >&2; exit 1 ;;
esac

# The wrapper downloads Maven on first use (CI caches it); Maven Central sometimes refuses a runner (429), so try four
# times, waiting 15, 30 and 60 seconds between tries.
pause=15
until ./mvnw --quiet --version >/dev/null; do
  [ "$pause" -le 60 ] || exit 1
  sleep "$pause"
  pause=$((pause * 2))
done

step "mutation testing"
./mvnw -B -Pmutation verify

step "known vulnerabilities (osv-scanner $osv_version)"
osv="$(pwd)/target/tools/osv-scanner"
if ! echo "$osv_sha256  $osv" | sha256sum -c - >/dev/null 2>&1; then
  tmp=$(mktemp -d)
  trap 'rm -rf "$tmp"' EXIT
  curl -fsSL --proto =https --retry 3 -o "$tmp/osv-scanner" \
    "https://github.com/google/osv-scanner/releases/download/$osv_version/$osv_file"
  echo "$osv_sha256  $tmp/osv-scanner" | sha256sum -c -
  mkdir -p "$(dirname "$osv")"
  mv "$tmp/osv-scanner" "$osv"
fi
chmod +x "$osv"
./mvnw -B cyclonedx:makeBom
"$osv" scan source -L target/bom.json

step "native build with --future-defaults=all (report)"
if ./mvnw -B -Pnative -DskipTests "-Dnative.extra=--future-defaults=all" package; then
  echo "the native build passes with --future-defaults=all"
else
  echo "::warning::the native build fails with --future-defaults=all; a future GraalVM release will need a change"
fi
