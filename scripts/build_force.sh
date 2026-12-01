#!/bin/bash
# Build every data file for one force: scripts/build_force.sh <force-id> [from-step]
# Same order as .github/workflows/refresh-data.yml. Stops at the first required step that fails.
set -x
cd "$(dirname "$0")/.."
export SL_FORCE=$1
FROM=${2:-refresh_data}
STEPS="refresh_data refresh_extras refresh_area_extras build_tiles_and_lsoa enrich_lsoa_and_feeds build_hotspots build_collisions enrich_lsoa_trends build_area_context build_home_extras build_prev_tiles build_towns build_greenspace"
go=0
for s in $STEPS; do
  [ "$s" = "$FROM" ] && go=1
  [ $go = 1 ] || continue
  if [ "$s" = refresh_data ]; then python3 -u scripts/$s.py --force || exit 1
  else python3 -u scripts/$s.py || exit 1; fi
done
python3 -u scripts/sanity_check.py /tmp/nonexist || exit 1
echo ALLDONE
