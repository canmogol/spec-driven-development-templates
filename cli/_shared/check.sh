#!/bin/sh
# Everything the CLI's CI job runs on each target: the stack's checks, tests, build and smoke run
# (scripts/check.sh), the license notices against the build, then the release pieces against that build
# (scripts/release-check.sh). Run it from anywhere: cli/check.sh
set -eu
cd "$(dirname "$0")"
scripts/check.sh
printf '\n== %s\n' "third-party notices"
python3 -I ../scripts/third_party_notices.py check cli
scripts/release-check.sh
