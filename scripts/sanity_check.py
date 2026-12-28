#!/usr/bin/env python3
"""Compare newly built public/data against a previous snapshot. Exit 1 on bad/partial data."""
import json, os, sys

ROOT = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import forces
C = forces.CFG
NEW = forces.OUT
ARGS = [a for a in sys.argv[1:] if not a.startswith("--")]
PREV = ARGS[0] if ARGS else os.environ.get("PREV_DATA", "")
# the previous snapshot is a copy of public/data; other forces live under f/<id>/ inside it
if PREV and forces.WEB_PATH:
    PREV = os.path.join(PREV, forces.WEB_PATH)
NDIST = len(forces.DIST)
MINC = C["min_crimes"]
def ss_gap():
    """True if the built stopsearch.json has no records in the force's latest month, i.e. police.uk has no
    stop and search from this force for that month (a publishing gap)."""
    ss, sm = load(NEW, "stopsearch.json"), load(NEW, "summary.json")
    if not isinstance(ss, list) or not isinstance(sm, dict) or not sm.get("months"):
        return False
    last = len(sm["months"]) - 1
    return not any(isinstance(r, list) and len(r) > 2 and r[2] == last for r in ss)


print("sanity check for", forces.NAME, "in", NEW)

RANGES = {
    "points.json": (MINC, C.get("max_crimes", 150000)),
    "stopsearch.json": (C.get("min_stopsearch", 800), C.get("max_stopsearch", 20000)),
    "gp.json": (C.get("min_gp", 40), C.get("max_gp", 300)),
    "dentists.json": (C.get("min_dentists", 40), C.get("max_dentists", 400)),
    "schools.json": (C["min_schools"], C.get("max_schools", 800)),
    "stops.json": (C["min_stops"], C.get("max_stops", 12000)),
    "rail.json": (C.get("min_rail", 20), C.get("max_rail", 80)),
}

def load(folder, name):
    p = os.path.join(folder, name)
    if not os.path.exists(p):
        return None
    if os.path.getsize(p) < 50:
        return "__EMPTY__"
    return json.load(open(p))

def die(msg):
    print("SANITY FAIL:", msg, file=sys.stderr)
    sys.exit(1)

errs = []
summary = load(NEW, "summary.json")
if summary in (None, "__EMPTY__") or not isinstance(summary, dict):
    die("summary.json missing or empty")
months = summary.get("months") or []
if len(months) != 12:
    die(f"summary.months length {len(months)} != 12")
if not summary.get("generated"):
    die("summary.generated missing")
if not summary.get("districts") or len(summary["districts"]) != NDIST:
    die(f"expected {NDIST} districts")
ov = summary.get("overview") or {}
if not ov.get("total") or ov["total"] < MINC:
    die(f"overview.total too low: {ov.get('total')}")
if not ov.get("rate") or not (20 < ov["rate"] < C.get("max_rate", 300)):
    die(f"overview.rate implausible: {ov.get('rate')}")
# Optional 24-month YoY fields (present after force refresh)
ma = summary.get("monthsAll") or []
if ma:
    if len(ma) < 12 or len(ma) > 24:
        die(f"monthsAll length {len(ma)} not in 12..24")
    if ma[-12:] != months:
        die("monthsAll tail must equal months")
    if "yoy" not in ov:
        die("overview.yoy missing when monthsAll present")
    ty = ov.get("typeYoy") or {}
    prev = ov.get("byTypePrev") or {}
    if ty:
        cats = {c["id"] for c in (summary.get("categories") or [])}
        if not cats.issubset(ty.keys()):
            die("typeYoy missing some categories")
        prev_sum = sum(prev.values()) if prev else sum(v.get("prev", 0) for v in ty.values())
        exp = sum(ov.get("monthly", {}).get(m, 0) for m in ma if m not in months)
        if exp and (prev_sum < exp * 0.9 or prev_sum > exp * 1.1):
            die(f"byTypePrev total {prev_sum} vs previous 12-month sum {exp}")
        for d in summary["districts"]:
            if not d.get("typeYoy"):
                die(f"{d['name']} typeYoy missing")

for name, (lo, hi) in RANGES.items():
    obj = load(NEW, name)
    if obj == "__EMPTY__":
        if name == "stopsearch.json" and ss_gap():
            lo = 0
        if lo == 0:  # allowed only where configured (e.g. a force that publishes stops with no locations)
            continue
        errs.append(f"{name} empty")
        continue
    if obj is None:
        errs.append(f"{name} missing")
        continue
    n = len(obj) if isinstance(obj, list) else (obj.get("districts") and len(obj["districts"]))
    if name == "stopsearch.json" and ss_gap():
        lo = 0  # the force has not published stop and search for its latest month(s): a publishing gap, not a bad pull
    if name == "prices.json":
        if not isinstance(obj, dict) or len(obj.get("districts") or {}) < NDIST or len(obj.get("sectors") or {}) < C.get("min_price_sectors", 50):
            errs.append(f"prices.json incomplete districts/sectors")
        continue
    if not isinstance(n, int) or not (lo <= n <= hi):
        errs.append(f"{name} count {n} outside [{lo},{hi}]")

if PREV and os.path.isdir(PREV):
    prev_s = load(PREV, "summary.json")
    if isinstance(prev_s, dict) and prev_s.get("overview"):
        old_t = prev_s["overview"]["total"]
        new_t = ov["total"]
        if new_t < old_t * 0.7:
            errs.append(f"crime total dropped too far: {old_t} → {new_t}")
        if new_t > old_t * 1.6:
            errs.append(f"crime total jumped too far: {old_t} → {new_t} (possible bad pull)")
        old_m = (prev_s.get("months") or [None])[-1]
        new_m = months[-1]
        print(f"months {old_m} → {new_m}; crimes {old_t} → {new_t}")
    for name, (lo, hi) in RANGES.items():
        if name == "prices.json":
            continue
        a, b = load(PREV, name), load(NEW, name)
        if isinstance(a, list) and isinstance(b, list) and a:
            if len(b) < len(a) * 0.6:
                if name == "stopsearch.json" and ss_gap():
                    print(f"stopsearch.json {len(a)} → {len(b)}: tolerated, stop and search publishing gap")
                else:
                    errs.append(f"{name} shrunk too much: {len(a)} → {len(b)}")


# Stage F: LSOA percentiles/centroids, downloads and Atom feeds
lr = load(NEW, "lsoa_rates.json")
if lr in (None, "__EMPTY__") or not isinstance(lr, dict) or not isinstance(lr.get("lsoa"), dict):
    die("lsoa_rates.json missing or empty")
lsoas = lr["lsoa"]
lo_l, hi_l = C.get("lsoa_range", (500, 600))
if not (lo_l <= len(lsoas) <= hi_l):
    die(f"lsoa count {len(lsoas)} unexpected")
missing = 0
for code, row in lsoas.items():
    if not isinstance(row, dict) or row.get("rate") is None:
        die(f"lsoa {code} missing rate")
    if row.get("lat") is None or row.get("lon") is None or row.get("pct") is None:
        missing += 1
if missing > 10:
    die(f"{missing} LSOAs missing centroid or percentile")

DL = os.path.join(NEW, "downloads")
FEEDS = forces.FEEDS
slugs = ["".join(ch.lower() if ch.isalnum() else "-" for ch in d["name"]).strip("-").replace("--", "-") for d in summary["districts"]]
for name in ["overview.json", "districts.csv"] + [s + ext for s in slugs for ext in (".json", ".csv")]:
    p = os.path.join(DL, name)
    if not os.path.exists(p) or os.path.getsize(p) < 40:
        errs.append(f"download missing or tiny: {name}")
for name in ["county.xml", "index.html"] + [s + ".xml" for s in slugs]:
    p = os.path.join(FEEDS, name)
    if not os.path.exists(p) or os.path.getsize(p) < 40:
        errs.append(f"feed missing or tiny: {name}")

# Stage G: street hotspots and STATS19 collisions
hs = load(NEW, "hotspots.json")
if hs not in (None, "__EMPTY__") and isinstance(hs, dict):
    spots = hs.get("spots") or []
    if not (C.get("min_hotspots", 1000) <= len(spots) <= C.get("max_hotspots", 50000)):
        errs.append(f"hotspots.json count {len(spots)} outside [1000,50000]")
    elif hs.get("meta") and hs["meta"].get("crimes") and hs["meta"]["crimes"] < MINC:
        errs.append(f"hotspots crimes {hs['meta']['crimes']} too low")
else:
    errs.append("hotspots.json missing or empty")

co = load(NEW, "collisions.json")
if co not in (None, "__EMPTY__") and isinstance(co, dict):
    pts = co.get("points") or []
    if not (C.get("min_collisions", 500) <= len(pts) <= C.get("max_collisions", 20000)):
        errs.append(f"collisions.json count {len(pts)} outside [500,20000]")
    cov = co.get("overview") or {}
    if (cov.get("fatal") or 0) + (cov.get("serious") or 0) + (cov.get("slight") or 0) != cov.get("n", -1):
        errs.append("collisions overview severity counts do not sum to n")
    pv = co.get("prov")
    if pv:
        ppts = pv.get("points") or []
        pov = pv.get("overview") or {}
        if not (C.get("min_prov_collisions", 100) <= len(ppts) <= C.get("max_prov_collisions", 5000)):
            errs.append(f"collisions provisional count {len(ppts)} outside [100,5000]")
        if pov.get("n") != len(ppts):
            errs.append("collisions provisional overview n does not match points")
        if (pov.get("fatal") or 0) + (pov.get("serious") or 0) + (pov.get("slight") or 0) != pov.get("n", -1):
            errs.append("collisions provisional severity counts do not sum to n")
else:
    errs.append("collisions.json missing or empty")

# Stage H: census/CT context, slim homepage payload, LSOA monthly sparks
cx = load(NEW, "context.json")
if cx not in (None, "__EMPTY__") and isinstance(cx, dict):
    lsoa = cx.get("lsoa") or {}
    districts = cx.get("districts") or {}
    if len(lsoa) < lo_l:
        errs.append(f"context.json LSOA count {len(lsoa)} < {lo_l}")
    taxed = sum(1 for v in lsoa.values() if isinstance(v, dict) and v.get("ctN"))
    if taxed < lo_l:
        errs.append(f"context.json tax rows {taxed} < {lo_l}")
    if len(districts) != NDIST:
        errs.append(f"context.json districts {len(districts)} != {NDIST}")
else:
    errs.append("context.json missing or empty")

he = load(NEW, "home_extras.json")
if he not in (None, "__EMPTY__") and isinstance(he, dict):
    spots = (he.get("hotspots") or {}).get("spots") or []
    cov = (he.get("collisions") or {}).get("overview") or {}
    if len(spots) < 5:
        errs.append(f"home_extras hotspots {len(spots)} < 5")
    if not cov.get("n"):
        errs.append("home_extras collisions overview missing n")
else:
    errs.append("home_extras.json missing or empty")

lr = load(NEW, "lsoa_rates.json")
if lr not in (None, "__EMPTY__") and isinstance(lr, dict) and isinstance(lr.get("lsoa"), dict):
    mv_ok = sum(1 for v in lr["lsoa"].values() if isinstance(v, dict) and isinstance(v.get("mv"), list) and len(v["mv"]) == 12)
    if mv_ok < lo_l:
        errs.append(f"lsoa_rates mv present for {mv_ok} rows, expected >= {lo_l}")
else:
    errs.append("lsoa_rates.json missing for mv check")

# Stage J: previous 12-month tiles for postcode year-on-year
pt = load(NEW, "prev_tiles/meta.json")
if pt not in (None, "__EMPTY__") and isinstance(pt, dict):
    total = pt.get("total") or 0
    months_p = pt.get("months") or []
    tiles = pt.get("tiles") or []
    if total < MINC:
        errs.append(f"prev_tiles total {total} < {MINC}")
    if len(months_p) != 12:
        errs.append(f"prev_tiles months {len(months_p)} != 12")
    if len(tiles) < C.get("min_tiles", 50):
        errs.append(f"prev_tiles tile count {len(tiles)} < 50")
    ma = summary.get("monthsAll") or []
    cur = summary.get("months") or []
    exp = [m for m in ma if m not in cur][-12:]
    if exp and list(months_p) != list(exp):
        errs.append(f"prev_tiles months {months_p[0] if months_p else '?'}→{months_p[-1] if months_p else '?'} != previous window {exp[0] if exp else '?'}→{exp[-1] if exp else '?'}")
else:
    errs.append("prev_tiles/meta.json missing or empty")

# Stage O: town summaries (optional file; validated when present)
tw = load(NEW, "towns.json")
if tw not in (None, "__EMPTY__") and isinstance(tw, dict):
    tl = tw.get("towns") or []
    if len(tl) < C.get("min_towns", 3):
        errs.append(f"towns.json has {len(tl)} towns, expected >= 3")
    for x in tl:
        if not (isinstance(x.get("n"), int) and x["n"] > 0 and x.get("postcode") and x.get("district") and x.get("top")):
            errs.append(f"towns.json bad row {x.get('name')}")
            break

# Stage T: every district needs a real population, and every area layer must exist (never zeros or blanks)
for d in summary["districts"]:
    # the Isles of Scilly (about 2,300 residents) is the one genuinely tiny council
    if not d.get("population") or d["population"] < (1500 if d.get("name") == "Isles of Scilly" else 5000 if d.get("name") == "City of London" else 10000):
        errs.append(f"district {d.get('name')} population {d.get('population')} missing or implausible")
for name, lo in (("greenspace.json", C.get("min_greenspace", 100)), ("imd.json", C.get("min_imd", 50)), ("flood.json", C.get("min_flood", 50)), ("broadband.json", C.get("min_broadband", 50))):
    x = load(NEW, name)
    if name == "flood.json" and isinstance(x, dict) and (x.get("meta") or {}).get("unavailable"):
        # Wales: the Environment Agency postcode flood data covers England only; the panel says so explicitly
        if forces.CFG.get("country") != "Wales" or not (x.get("meta") or {}).get("note"):
            errs.append("flood.json marked unavailable without a Wales note")
        continue
    x = load(NEW, name)
    if x in (None, "__EMPTY__"):
        errs.append(f"{name} missing or empty")
    else:
        n = len(x) if isinstance(x, list) else len(x.get("pc") or x.get("lsoa") or x.get("sectors") or x)
        if n < lo:
            errs.append(f"{name} has only {n} rows")

if errs:
    for e in errs:
        print("SANITY FAIL:", e, file=sys.stderr)
    sys.exit(1)

print("SANITY OK", forces.NAME, months[0], "→", months[-1], "crimes", ov["total"], "generated", summary["generated"])
