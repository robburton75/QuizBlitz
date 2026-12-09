#!/usr/bin/env bash
# Renders the 100-video sample batch unattended, e.g. from cron or CI.
# Re-running it resumes: videos that already exist are skipped.
#
#   ./batch/render-sample-100.sh                 generate (if needed) and render all 100
#   ./batch/render-sample-100.sh --limit 5       any `npm run batch` option can be added
#
# Set REMOTION_BROWSER_EXECUTABLE to use a locally installed Chrome.
set -euo pipefail
cd "$(dirname "$0")/.."

MANIFEST="batch/sample-100/manifest.json"
if [ ! -f "$MANIFEST" ]; then
  npm run --silent batch:generate
fi

npm run --silent batch -- --manifest "$MANIFEST" "$@"
