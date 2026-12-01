#!/bin/bash
# Fetch the latest built data for every force from the data-store release into public/ (for local work).
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p /tmp/sl-dl
gh release download data-store -R krixengg-rgb/streetlens-cambs -p "data-*.tar.gz" -D /tmp/sl-dl --clobber
for t in /tmp/sl-dl/data-*.tar.gz; do python3 scripts/datastore.py unpack "$t"; done
python3 scripts/build_static_pages.py
python3 scripts/datastore.py check
