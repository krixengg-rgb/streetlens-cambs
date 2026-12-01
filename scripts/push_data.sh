#!/bin/bash
# Publish one force's locally built data to the data-store release: scripts/push_data.sh <force-id>
# (the weekly Action does this itself; use this after a local build, e.g. a new force). Then redeploy.
set -euo pipefail
cd "$(dirname "$0")/.."
SL_FORCE=$1 python3 scripts/sanity_check.py /tmp/nonexist
python3 scripts/datastore.py pack "$1" "/tmp/data-$1.tar.gz"
gh release upload data-store -R krixengg-rgb/streetlens-cambs "/tmp/data-$1.tar.gz" --clobber
