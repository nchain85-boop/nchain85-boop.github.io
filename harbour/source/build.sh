#!/bin/sh
# Tests, then bundles. The result in dist/ is what the page runs.
set -e; cd "$(dirname "$0")"; npm test --silent > /tmp/t.log 2>&1 || { cat /tmp/t.log; exit 1; }; rm -rf dist; npx esbuild js/app.js --bundle --splitting --format=esm --target=es2022 --minify --outdir=dist --log-level=warning; npx esbuild dev/dev.js --bundle --format=esm --target=es2022 --minify --outfile=dist/dev.js --log-level=warning
