#!/bin/sh
# Installs {{CLI_NAME}} from a GitHub release: it checks the archive's SHA-256 against SHA256SUMS, then the build
# provenance attestation with `gh attestation verify` when gh is there and logged in, and only then installs the
# binary, and its README, LICENSE and license notices in a doc folder beside the binary's.
#
#   curl -fsSLO https://github.com/{{REPO}}/releases/latest/download/install.sh && sh install.sh
#
# Options:
#   --version X.Y.Z         a release (default: the latest)
#   --dir DIR               where the binary goes (default: ~/.local/bin; no sudo needed)
#   --doc-dir DIR           the folder its README, LICENSE and license notices go in, as DIR/NAME (default:
#                           share/doc beside the binary's folder); one that can't be written refuses
#   --repo OWNER/REPO       the GitHub repository (default: the one the release workflow wrote below)
#   --require-attestation   refuse to install when the attestation can't be checked (no gh, or gh not logged in)
#   --base-url URL          an https:// or file:// folder with the release files instead of GitHub (mirrors, tests)
#
# Exit codes: 0 installed, 1 refused or failed (nothing was installed, unless it says so), 2 bad options.
set -eu

# The release workflow writes the program's name (scripts/name.sh) and the repository here in the copy it publishes.
name=""
default_repo=""

version=latest
dir=${HOME:-}/.local/bin
doc_dir=""
repo=$default_repo
base=""
require=0

die() {
  echo "install.sh: $*" >&2
  exit 1
}
[ -n "$name" ] || die "this copy has no program name written in; use the install.sh a release publishes"
usage() {
  echo "install.sh: $*" >&2
  echo "usage: install.sh [--version X.Y.Z] [--dir DIR] [--doc-dir DIR] [--repo OWNER/REPO] [--require-attestation]" \
    "[--base-url URL]" >&2
  exit 2
}

while [ $# -gt 0 ]; do
  case $1 in
    --version | --dir | --doc-dir | --repo | --base-url)
      [ $# -ge 2 ] || usage "$1 needs a value"
      case $1 in
        --version) version=${2#v} ;;
        --dir) dir=$2 ;;
        --doc-dir) doc_dir=$2 ;;
        --repo) repo=$2 ;;
        --base-url) base=${2%/} ;;
      esac
      shift 2
      ;;
    --require-attestation) require=1; shift ;;
    -h | --help) sed -n '2,17p' "$0" 2>/dev/null | sed 's/^# \{0,1\}//'; exit 0 ;;
    *) usage "unknown option $1" ;;
  esac
done

for tool in curl tar gzip awk mktemp; do
  command -v "$tool" >/dev/null 2>&1 || die "$tool is needed"
done
if [ -n "$repo" ]; then
  echo "$repo" | grep -Eq '^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$' || usage "--repo $repo isn't OWNER/REPO"
fi
[ "$version" = latest ] || echo "$version" | grep -Eq '^[0-9]+\.[0-9]+\.[0-9]+$' || usage "--version $version isn't X.Y.Z"

case "$(uname -s)/$(uname -m)" in
  Linux/x86_64 | Linux/amd64) target=linux-amd64 ;;
  Linux/aarch64 | Linux/arm64) target=linux-arm64 ;;
  *) die "no $name build for $(uname -s) $(uname -m); there are linux-amd64 and linux-arm64 (macOS comes later)" ;;
esac

# Downloads go over https only; file:// is allowed only for a --base-url that asks for it.
if [ -z "$base" ]; then
  [ -n "$repo" ] || usage "no repository: pass --repo OWNER/REPO"
  if [ "$version" = latest ]; then
    base="https://github.com/$repo/releases/latest/download"
  else
    base="https://github.com/$repo/releases/download/v$version"
  fi
fi
case "$base" in
  https://*) proto="=https" ;;
  file://*) proto="=file" ;;
  *) usage "--base-url must start with https:// or file://" ;;
esac

tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT INT TERM
archive="$name-$target.tar.gz"
fetch() {
  curl -fsSL --proto "$proto" --proto-redir "$proto" --retry 3 "$base/$1" -o "$tmp/$1" \
    || die "couldn't download $base/$1; nothing was installed"
}
fetch "$archive"
fetch SHA256SUMS

# 1. The checksum.
want=$(awk -v f="$archive" '$2 == f || $2 == "*" f { print $1 }' "$tmp/SHA256SUMS")
[ -n "$want" ] || die "SHA256SUMS has no line for $archive; nothing was installed"
if command -v sha256sum >/dev/null 2>&1; then
  got=$(sha256sum "$tmp/$archive" | awk '{ print $1 }')
elif command -v shasum >/dev/null 2>&1; then
  got=$(shasum -a 256 "$tmp/$archive" | awk '{ print $1 }')
else
  die "sha256sum or shasum is needed to check the download"
fi
[ "$got" = "$want" ] || die "$archive doesn't match SHA256SUMS (got $got, expected $want); nothing was installed"
echo "install.sh: $archive matches SHA256SUMS"

# 2. The attestation: built by this repository's release workflow.
unchecked() {
  if [ "$require" = 1 ]; then
    die "$1, and --require-attestation was given; nothing was installed"
  fi
  echo "install.sh: warning: the attestation wasn't checked: $1 (--require-attestation refuses instead)" >&2
}
if ! command -v gh >/dev/null 2>&1; then
  unchecked "gh isn't installed"
elif [ -z "$repo" ]; then
  unchecked "no --repo to check it against"
elif ! gh auth status >/dev/null 2>&1; then
  unchecked "gh isn't logged in (gh auth login)"
elif gh attestation verify "$tmp/$archive" --repo "$repo" \
  --signer-workflow "$repo/.github/workflows/cli-release.yml" >"$tmp/attestation.txt" 2>&1; then
  echo "install.sh: the attestation shows $archive was built by $repo's release workflow"
else
  cat "$tmp/attestation.txt" >&2
  die "gh attestation verify refused $archive; nothing was installed"
fi

tar -C "$tmp" -xzf "$tmp/$archive"
src="$tmp/$name-$target"
[ -f "$src/$name" ] || die "$archive has no $name-$target/$name; nothing was installed"
mkdir -p "$dir" || die "couldn't create $dir; nothing was installed"

# 3. The docs, staged before anything is installed: README, LICENSE and the license notices go in DOC/NAME, written
#    in a new folder beside it and renamed into place. A folder there that install.sh didn't write (no marker file)
#    is never touched. An explicit --doc-dir that can't be written refuses; the default one only warns.
if [ -n "$doc_dir" ]; then
  explicit=1
else
  explicit=0
  up=$(CDPATH='' cd -- "$dir/.." && pwd -P) || die "couldn't find the folder above $dir; nothing was installed"
  doc_dir="$up/share/doc"
fi
doc="$doc_dir/$name"
marker=.written-by-install.sh
stage=""
trap 'rm -rf "$tmp"; [ -z "$stage" ] || rm -rf "$stage"' EXIT INT TERM
# True for a folder with nothing in it, by the shell's own globs (no ls: a failing ls would look empty).
empty_dir() {
  for entry in "$1"/* "$1"/.[!.]* "$1"/..?*; do
    [ ! -e "$entry" ] && [ ! -L "$entry" ] || return 1
  done
}
stage_docs() {
  if [ -e "$doc" ] && { [ ! -d "$doc" ] || { ! empty_dir "$doc" && [ ! -f "$doc/$marker" ]; }; }; then
    echo "install.sh: $doc is there and wasn't written by install.sh"
    return 1
  fi
  mkdir -p "$doc_dir" || return 1
  stage=$(mktemp -d "$doc_dir/.$name-docs.XXXXXX") || return 1
  # mktemp -d makes it 0700 and mv keeps that; the docs are for everyone on the machine.
  chmod 755 "$stage" || return 1
  for f in README.md LICENSE THIRD-PARTY-NOTICES.md; do
    [ ! -f "$src/$f" ] || cp "$src/$f" "$stage/$f" || return 1
  done
  [ ! -d "$src/third-party-licenses" ] || cp -R "$src/third-party-licenses" "$stage/third-party-licenses" || return 1
  : >"$stage/$marker"
}
docs=1
if ! stage_docs >"$tmp/docs.txt" 2>&1; then
  docs=0
  if [ -n "$stage" ]; then rm -rf "$stage"; fi
  stage=""
  if [ "$explicit" = 1 ]; then
    cat "$tmp/docs.txt" >&2
    die "can't write the docs to $doc; nothing was installed"
  fi
fi

# 4. Install: a new file next to the old one, then a rename, so a failed copy leaves the old binary.
cp "$src/$name" "$dir/.$name.new"
chmod 755 "$dir/.$name.new"
mv -f "$dir/.$name.new" "$dir/$name"

# 5. The docs into place: the old folder (install.sh's own, or empty) out, the staged one in.
if [ "$docs" = 1 ]; then
  if { [ ! -e "$doc" ] || rm -rf "$doc"; } && mv "$stage" "$doc" 2>"$tmp/docs.txt"; then
    stage=""
  else
    docs=0
    [ "$explicit" = 0 ] || die "installed $dir/$name, but couldn't move its docs into $doc"
  fi
fi

echo "Installed $("$dir/$name" --version 2>/dev/null || echo "$name") to $dir/$name"
case ":${PATH:-}:" in
  *":$dir:"*) ;;
  *) echo "$dir isn't on your PATH; add it, for example: echo 'export PATH=\"$dir:\$PATH\"' >> ~/.profile" ;;
esac
if [ "$docs" = 1 ]; then
  echo "Its README, LICENSE and license notices are in $doc"
else
  cat "$tmp/docs.txt" >&2
  echo "install.sh: warning: couldn't write the README, LICENSE and license notices to $doc (--doc-dir picks" \
    "another folder); they are in the release archive too" >&2
fi
