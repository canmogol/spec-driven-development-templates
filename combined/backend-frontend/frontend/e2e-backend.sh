#!/bin/sh
# The browser checks against the real backend instead of the stand-in: builds the page, then runs Playwright with
# E2E_BACKEND=../backend/serve.sh, which builds the backend and starts it where `vite preview` proxies /health and
# /api. CI's e2e-frontend job runs it; it needs the backend's toolchain and Node. Run it from anywhere:
# frontend/e2e-backend.sh
set -eu
cd "$(dirname "$0")"
step() { printf '\n== %s\n' "$*"; }

step "npm ci (install scripts off, .npmrc)"
npm ci --no-audit --no-fund
step "build"
npm run build
step "browser checks against the real backend"
E2E_BACKEND=../backend/serve.sh npm run e2e
