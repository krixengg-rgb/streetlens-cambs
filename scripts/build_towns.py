#!/usr/bin/env python3
"""Town quick-look cards for one force: crimes within 1 mile of the town centre, year-on-year, busiest type, solve rate.

Town centres come from postcodes.io (OS Open Names place centroid -> nearest postcode). Output: towns.json.
Run after build_prev_tiles.py.  Counts are within 1 mile of the centre, not town-boundary totals.
"""
import json, math, os, sys, urllib.parse, urllib.request, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import forces

OUT = forces.OUT
UA = {"User-Agent": "StreetLens/1.0 (+https://github.com/krixengg-rgb/streetlens-cambs)"}
R_MI = 1.0
_BASE = {v[0] for v in forces.DIST.values()} | set(forces.CFG.get("gias_las", []))
LAS = _BASE | {"City of " + x for x in _BASE} | {"County of " + x for x in _BASE} | {"The City of " + x for x in _BASE}  # also "The City of Brighton and Hove"; this force only (same-name places elsewhere must not match); OS Open Names says "City of Leicester"
# OS Open Names gives Welsh councils bilingually, e.g. "Gwynedd - Gwynedd", "Sir Ynys Mon - Isle of Anglesey"
LAS = LAS | {n for n in (forces.CFG.get("os_las_extra") or [])}


def get(url):
    for i in range(5):
        try:
            return json.load(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=40))
        except Exception as e:
            err = e
            time.sleep(1 + i)
    raise SystemExit(f"failed {url}: {err}")


def hav(a, b, c, d):
    p = math.radians
    x = math.sin(p(c - a) / 2) ** 2 + math.cos(p(a)) * math.cos(p(c)) * math.sin(p(d - b) / 2) ** 2
    return 3958.8 * 2 * math.asin(math.sqrt(x))


def slug(s):
    return "".join(ch.lower() if ch.isalnum() else "-" for ch in s).strip("-")


def main():
    S = json.load(open(os.path.join(OUT, "summary.json")))
    pts = json.load(open(os.path.join(OUT, "points.json")))
    cats = [c["id"] for c in S["categories"]]
    lr = json.load(open(os.path.join(OUT, "lsoa_rates.json")))["lsoa"]
    pdir = os.path.join(OUT, "prev_tiles")
    pm = json.load(open(os.path.join(pdir, "meta.json")))
    prev = []
    for i, j in (t[:2] for t in pm["tiles"]):
        prev += json.load(open(os.path.join(pdir, f"{i}_{j}.json")))
    out = []
    for name in forces.CFG["towns"]:
        qn = forces.CFG.get("town_alias", {}).get(name, name)  # e.g. Benfleet is "South Benfleet" in OS Open Names
        res = get("https://api.postcodes.io/places?limit=100&q=" + urllib.parse.quote(qn))["result"] or []
        hit = next((x for x in res if x["name_1"] == qn and x["local_type"] in ("Town", "City", "Village") and ((x.get("county_unitary") in LAS) or (x.get("district_borough") in LAS))), None)
        b = forces.CFG.get("bbox")
        if hit and b and not (b[0] <= hit["latitude"] <= b[1] and b[2] <= hit["longitude"] <= b[3]):
            # same name elsewhere (e.g. Eye near Peterborough vs Eye in Suffolk): take the one inside this force
            hit = next((x for x in res if x["name_1"] == qn and b[0] <= x["latitude"] <= b[1] and b[2] <= x["longitude"] <= b[3]), None)
        if not hit:  # e.g. Kings Langley is an "Other Settlement" in OS Open Names
            hit = next((x for x in res if x["name_1"] == qn and x["local_type"] in ("Other Settlement", "Suburban Area") and ((x.get("county_unitary") in LAS) or (x.get("district_borough") in LAS))), None)
        if not hit:
            print("no place for", name)
            continue
        la, lo = forces.CFG.get("town_centres", {}).get(name) or (hit["latitude"], hit["longitude"])
        pcs = get(f"https://api.postcodes.io/postcodes?lon={lo}&lat={la}&limit=10&radius=500")["result"] or []
        if not pcs:
            print("no postcode for", name)
            continue
        # nearest postcode in the most common outward code (ties at one point can include a large-user code
        # from another sector, e.g. IP25 7YW in the middle of Thetford)
        outs = [x["postcode"].split()[0] for x in pcs]
        top_out = max(set(outs), key=outs.count)
        pc = next(x for x in pcs if x["postcode"].split()[0] == top_out)
        near = [p for p in pts if abs(p[0] - la) < 0.03 and abs(p[1] - lo) < 0.05 and hav(la, lo, p[0], p[1]) <= R_MI]
        pn = sum(1 for p in prev if abs(p[0] - la) < 0.03 and abs(p[1] - lo) < 0.05 and hav(la, lo, p[0], p[1]) <= R_MI)
        by = {}
        oc = [0] * 7
        for p in near:
            by[cats[p[2]]] = by.get(cats[p[2]], 0) + 1
            oc[p[4]] += 1
        non = len(near) - oc[6]
        top = sorted(by.items(), key=lambda kv: -kv[1])[:3]
        row = lr.get(pc["codes"].get("lsoa21") or pc["codes"].get("lsoa") or "")
        out.append({
            "name": name, "postcode": pc["postcode"], "lat": round(pc["latitude"], 5), "lon": round(pc["longitude"], 5),
            "district": forces.CFG.get("ad_alias", {}).get(pc["admin_district"], pc["admin_district"]), "ward": pc.get("admin_ward"), "n": len(near), "prev": pn,
            "yoy": round((len(near) - pn) / pn * 100, 1) if pn >= 50 else None,
            "top": top, "solve": round((oc[0] + oc[1]) / non * 100, 1) if non else None,
            "band": row.get("band") if row else None, "rate": row.get("rate") if row else None,
        })
        print(name, pc["postcode"], len(near), pn, top[:1])
    if len(out) < max(forces.CFG.get("min_towns", 3), len(forces.CFG["towns"]) - 2):
        raise SystemExit("too few towns resolved")
    with open(os.path.join(OUT, "towns.json"), "w") as f:
        json.dump({"radiusMiles": R_MI, "months": S["months"], "note": "Counts are recorded crimes within 1 mile of the town centre point, not a town-boundary total. Not a safety score.", "towns": out}, f, separators=(",", ":"))
    print("towns", len(out))


if __name__ == "__main__":
    main()
