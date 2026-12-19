#!/bin/sh
# The backend's checks, as CI runs them on every pull request: a clean install from package-lock.json (no install
# scripts), Prettier, ESLint (strict and type-aware, with the portability rules), tsc in strict mode, the tests, the
# build and the license notices against the installed packages. Run it from anywhere: backend/check.sh
set -eu
cd "$(dirname "$0")"

echo "== npm ci"
npm ci --ignore-scripts --no-audit --no-fund

echo "== prettier"
npx --no-install prettier --check .

echo "== eslint"
npx --no-install eslint --max-warnings 0 .

echo "== tsc"
npx --no-install tsc --noEmit

echo "== vitest"
npx --no-install vitest run

echo "== build"
npx --no-install tsc -p tsconfig.build.json

echo "== third-party notices"
python3 -I ../scripts/third_party_notices.py check backend
