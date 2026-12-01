#!/bin/bash
# Weekly CI build of one force: scripts/ci_force.sh <force-id> <prev-data-dir> [--force]
# Required steps stop the job; optional ones keep the previous file if they fail.
# sanity_check runs last and decides whether the new data is published.
set -euo pipefail
cd "$(dirname "$0")/.."
export SL_FORCE=$1 PREV=$2 FLAG=${3:-}
req() { echo "::group::$1"; python3 -u scripts/$1.py "${@:2}"; echo "::endgroup::"; }
opt() { echo "::group::$1"; python3 -u scripts/$1.py "${@:2}" || echo "::warning::$SL_FORCE $1 failed (non-fatal, previous file kept)"; echo "::endgroup::"; }
python3 scripts/fetch_national.py
if [ "$FLAG" = "--force" ]; then req refresh_data --force; else req refresh_data; fi
req refresh_extras
opt refresh_area_extras
opt build_tiles_and_lsoa
req enrich_lsoa_and_feeds
opt build_hotspots
opt build_collisions
opt enrich_lsoa_trends
opt build_area_context
opt build_home_extras
req build_prev_tiles
opt build_towns
opt build_greenspace
req sanity_check "$PREV"
