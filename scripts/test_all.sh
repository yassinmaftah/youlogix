#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p reports
cleanup() {
    docker compose -p youlogix-test -f compose.test.yml down -v
}
trap cleanup EXIT
docker compose -p youlogix-test -f compose.test.yml up --build --abort-on-container-exit --exit-code-from tests 2>&1 | tee reports/coverage-terminal.txt
