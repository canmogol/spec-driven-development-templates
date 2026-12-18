#!/bin/sh
# Everything the frontend's CI job runs, in its order: npm ci, the license notices against the installed packages,
# npm run check (format, lint, types, unit tests, the build and its dist checks), the Playwright browser checks and
# npm audit. Run it from anywhere: frontend/check.sh
# The browser checks need Chromium once per Playwright version: npx playwright install --only-shell chromium
set -eu
cd "$(dirname "$0")"
step() { printf '\n== %s\n' "$*"; }

step "npm ci (install scripts off, .npmrc)"
npm ci --no-audit --no-fund
step "third-party notices"
python3 -I ../scripts/third_party_notices.py check frontend
step "npm run check"
npm run check
step "browser checks"
npm run e2e
step "npm audit"
npm audit --audit-level=high
