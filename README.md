# StreetLens (Cambridgeshire prototype)
Static site in `public/`. Refresh data monthly: `python3 scripts/refresh_data.py` then redeploy `public/`.

## Data and deploys (since December 2026)

Built data is not committed. Each police force area's data is one file on the
[`data-store` release](https://github.com/krixengg-rgb/streetlens-cambs/releases/tag/data-store).
The `Build and deploy site` Action deploys GitHub Pages from the repo plus that data on every push,
and every Wednesday rebuilds each force in its own job (four at a time) before deploying.

- Local copy of the data: `scripts/pull_data.sh`
- Build one force locally: `scripts/build_force.sh <force-id>`, then publish it with `scripts/push_data.sh <force-id>`
