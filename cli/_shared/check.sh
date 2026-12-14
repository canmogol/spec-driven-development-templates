#!/bin/sh
# Everything the CLI's CI job runs on each target: the stack's checks, tests, build and smoke run
# (scripts/check.sh), then the release pieces against that build (scripts/release-check.sh). Run it from anywhere:
# cli/check.sh
set -eu
cd "$(dirname "$0")"
scripts/check.sh
scripts/release-check.sh
