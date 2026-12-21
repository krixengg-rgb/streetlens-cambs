#!/usr/bin/env python3
"""Refresh one force's crime data (data.police.uk) + ONS population (Nomis). Safe for CI."""
import json, time, csv, io, urllib.request, urllib.error, urllib.parse, concurrent.futures as cf, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import forces

API = "https://data.police.uk/api"
ROOT = os.path.join(os.path.dirname(__file__), "..")
OUT = forces.OUT
RAW = forces.RAW
os.makedirs(OUT, exist_ok=True)
os.makedirs(RAW, exist_ok=True)

def die(msg):
    print("ERROR:", msg, file=sys.stderr)
    sys.exit(1)

def get(url, data=None, tries=6):
    last = None
    for i in range(tries):
        try:
            req = urllib.request.Request(url, data=data, headers={"User-Agent": "StreetLens-cambs/1.0 (+https://github.com/krixengg-rgb/streetlens-cambs)"})
            with urllib.request.urlopen(req, timeout=120) as r:
                return r.read()
        except Exception as e:
            last = e
            print(f"retry {i+1}/{tries}", url[:90], e)
            time.sleep(2 * (i + 1))
    die(f"failed after {tries} tries: {url}\n{last}")

def carry_stopsearch(ss, months):
    """Stop-and-search rows for a window in which the force published too few: for each month, the freshly fetched
    rows if there are any, otherwise the rows previously published for that month (re-indexed to the current
    window; months that fell out of the window are dropped). Returns None if nothing is left, unless the force is
    configured to publish no located stops (min_stopsearch 0)."""
    import os
    fresh = {}
    for r in ss:
        fresh.setdefault(r[2], []).append(r)
    old = {}
    prev_p = os.path.join(OUT, "stopsearch.json")
    prev_s = os.path.join(OUT, "summary.json")
    if os.path.exists(prev_p) and os.path.exists(prev_s):
        try:
            pm = json.load(open(prev_s)).get("months") or []
            for r in json.load(open(prev_p)):
                if isinstance(r[2], int) and 0 <= r[2] < len(pm) and pm[r[2]] in months:
                    k = months.index(pm[r[2]])
                    old.setdefault(k, []).append([r[0], r[1], k] + list(r[3:]))
        except Exception as e:
            print("WARNING could not read previous stopsearch.json:", e)
    out = []
    for k in range(len(months)):
        out += fresh.get(k) or old.get(k, [])
    print(f"stop and search: only {len(ss)} fresh located rows; kept {len(out)} rows including previously published ones")
    if not out and forces.CFG.get("min_stopsearch", 500) != 0:
        return None
    return out


def get_boundary(n):
    """Neighbourhood boundary from police.uk, or None if police.uk no longer has that neighbourhood (404):
    a force can redraw its neighbourhoods, and one missing boundary should not fail the whole force."""
    url = f"{API}/{forces.ID}/{n}/boundary"
    for i in range(3):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "StreetLens-cambs/1.0 (+https://github.com/krixengg-rgb/streetlens-cambs)"})
            with urllib.request.urlopen(req, timeout=120) as r:
                return json.loads(r.read())
        except urllib.error.HTTPError as e:
            if e.code == 404:
                print(f"WARNING neighbourhood {n}: boundary not found on police.uk (404), skipped", flush=True)
                return None
            time.sleep(2 * (i + 1))
        except Exception:
            time.sleep(2 * (i + 1))
    return json.loads(get(url))  # retries, then fails loudly on a real outage


DIST = forces.DIST

def latest_api_month():
    dates = [d["date"] for d in json.loads(get(API + "/crimes-street-dates"))]
    if not dates:
        die("crimes-street-dates returned no months")
    return sorted(dates)[-1], sorted(dates)

def current_site_month():
    p = os.path.join(OUT, "summary.json")
    if not os.path.exists(p):
        return None
    return json.load(open(p)).get("months", [None])[-1]


def _changelog_stamp(months_all):
    try:
        import changelog_refresh
        lines = changelog_refresh.refreshes(changelog_refresh.fetch(), forces.ID, months_all)
        return {"changelogRefreshes": changelog_refresh.fingerprint(lines)}
    except Exception as e:
        print("WARNING changelog fingerprint not recorded:", e)
        return {}

def main(force=False):
    api_latest, all_dates = latest_api_month()
    site_latest = current_site_month()
    print("api_latest", api_latest, "site_latest", site_latest)
    if not force and site_latest and api_latest <= site_latest:
        print("NO_NEW_MONTH: site already has", site_latest)
        return 0

    pop, popyear = {}, None
    r = get(
        "https://www.nomisweb.co.uk/api/v01/dataset/NM_2002_1.data.csv?geography="
        + ",".join(DIST)
        + "&date=latest&gender=0&c_age=200&measures=20100&select=date_name,geography_code,obs_value"
    ).decode()
    for row in csv.DictReader(io.StringIO(r)):
        pop[row["GEOGRAPHY_CODE"]] = int(row["OBS_VALUE"])
        popyear = row["DATE_NAME"]
    if len(pop) != len(DIST):
        die(f"population missing for districts: have {list(pop)} need {list(DIST)}")

    # A force can stop sending crime records to police.uk for a while (Gloucestershire published nothing after
    # January 2026 at the time of writing). Probe a few busy neighbourhoods from the latest month back and end the
    # window at the force's own last published month, so the 12-month figures are not silently short.
    nb_probe = [n for _, ns in DIST.values() for n in ns]
    probe_polys = {}
    def has_data(m):
        tot = 0
        for n in nb_probe[:: max(1, len(nb_probe) // 4)][:4]:
            if n not in probe_polys:
                b = get_boundary(n)
                if not b or len(b) < 3:
                    continue
                probe_polys[n] = ":".join(f"{p['latitude']},{p['longitude']}" for p in b)
            tot += len(json.loads(get(API + "/crimes-street/all-crime", urllib.parse.urlencode({"poly": probe_polys[n], "date": m}).encode())))
            if tot >= 20:
                return True
        return False  # a trickle of late records (a handful) does not count as a published month
    dates_sorted = sorted(all_dates)
    national_latest = dates_sorted[-1]
    while len(dates_sorted) > 24 and not has_data(dates_sorted[-1]):
        print("no crimes published for", forces.ID, "in", dates_sorted[-1], "- ending window earlier")
        dates_sorted.pop()
    if len(dates_sorted) < len(all_dates) and len(all_dates) - len(dates_sorted) > 12:
        die("force has no crimes in the last 12 national months")
    months_all = dates_sorted[-24:]  # up to 24 for YoY aggregates
    if len(months_all) < 12:
        die(f"expected at least 12 months, got {months_all}")
    months = months_all[-12:]  # map points stay on latest 12

    nb2d = {n: c for c, (_, ns) in DIST.items() for n in ns}
    polys = {}
    for n in nb2d:
        b = get_boundary(n)
        if b is None:
            continue
        if len(b) < 3:
            die(f"boundary too small for neighbourhood {n}")
        polys[n] = ":".join(f"{p['latitude']},{p['longitude']}" for p in b)

    def fetch(job):
        n, m = job
        d = json.loads(get(API + "/crimes-street/all-crime", urllib.parse.urlencode({"poly": polys[n], "date": m}).encode()))
        if len(d) >= 10000:
            print("WARNING cap hit", n, m)
        return n, m, d

    seen = {}
    jobs = [(n, m) for n in nb2d if n in polys for m in months_all]
    with cf.ThreadPoolExecutor(6) as ex:
        for n, m, d in ex.map(fetch, jobs):
            for c in d:
                key = c["id"] or c["persistent_id"]
                if key not in seen:
                    seen[key] = (nb2d[n], m, c)

    if forces.CFG.get("district_by_point"):
        # police neighbourhoods here cross council lines, so file each crime under the district of its nearest LSOA
        look = forces.point_district_lookup()
        moved = 0
        for key, (code, m, c) in list(seen.items()):
            loc = c.get("location") or {}
            if loc.get("latitude") and loc.get("longitude"):
                d = look(float(loc["latitude"]), float(loc["longitude"]))
                if d and d != code:
                    seen[key] = (d, m, c)
                    moved += 1
        print("district_by_point: moved", moved, "of", len(seen))

    if len(seen) < forces.CFG["min_crimes"]:
        die(f"too few crimes: {len(seen)} (expected ~70k–100k)")

    cats = json.loads(get(API + "/crime-categories"))
    catname = {c["url"]: c["name"] for c in cats}
    catlist = sorted({c["category"] for _, _, c in seen.values()})
    if len(catlist) < 8:
        die(f"too few crime categories: {catlist}")

    def blank():
        return {"total": 0, "byType": {k: 0 for k in catlist}, "byTypePrev": {k: 0 for k in catlist}, "monthly": {m: 0 for m in months_all}}

    dist = {c: blank() for c in DIST}
    allc = blank()
    pts = []
    OB = [
        "Charged / summonsed",
        "Out-of-court resolution",
        "No suspect identified",
        "Unable to prosecute / not in public interest",
        "Under investigation",
        "Other / transferred",
        "No outcome (ASB)",
    ]

    def ob(c):
        o = (c.get("outcome_status") or {}).get("category")
        if not o:
            return 6
        l = o.lower()
        if any(k in l for k in ["charged", "court", "prison", "fined", "sentence", "discharge", "compensation", "otherwise dealt", "not guilty", "deprived", "summons"]):
            return 0
        if any(k in l for k in ["caution", "local resolution", "penalty", "warning", "community resolution"]):
            return 1
        if "no suspect" in l:
            return 2
        if any(k in l for k in ["unable", "public interest"]):
            return 3
        if any(k in l for k in ["under investigation", "status update"]):
            return 4
        return 5

    raw_out = __import__("collections").Counter()
    for code, m, c in seen.values():
        for agg in (dist[code], allc):
            agg["monthly"][m] += 1
            if m in months:
                agg["total"] += 1
                agg["byType"][c["category"]] += 1
                agg.setdefault("outcomes", [0] * 7)[ob(c)] += 1
            else:
                agg["byTypePrev"][c["category"]] += 1
        loc = c.get("location") or {}
        if not loc.get("latitude") or not loc.get("longitude"):
            continue
        if m in months:
            pts.append([
                round(float(loc["latitude"]), 5),
                round(float(loc["longitude"]), 5),
                catlist.index(c["category"]),
                months.index(m),
                ob(c),
                # district index for future splits
            ])
        raw_out[(c.get("outcome_status") or {}).get("category")] += 1

    if len(pts) < forces.CFG["min_crimes"]:
        die(f"too few point rows: {len(pts)}")

    tp = sum(pop.values())
    def ss_ob(x):
        name = ((x.get("outcome_object") or {}).get("name") or x.get("outcome") or "")
        l = name.lower()
        if "arrest" in l: return 0
        if "summons" in l or "charged" in l: return 1
        if any(k in l for k in ["community resolution", "caution", "warning", "penalty", "khat", "cannabis"]): return 2
        if "no further action" in l or l in ("nfa", ""): return 3
        return 4
    ss = []
    ss_noloc = 0  # records published without a location (Warwickshire publishes all of its stops this way)
    for m in months:
        for x in json.loads(get(f"{API}/stops-force?force={forces.ID}&date={m}")):
            if not x.get("location"):
                ss_noloc += 1
            if x.get("location"):
                ss.append([
                    round(float(x["location"]["latitude"]), 5),
                    round(float(x["location"]["longitude"]), 5),
                    months.index(m),
                    ss_ob(x),
                ])
    if len(ss) < forces.CFG.get("min_stopsearch", 500):
        # a force that stopped publishing stop and search (e.g. Suffolk and Norfolk after Nov 2025) keeps the
        # records it did publish, re-indexed to the current window; the pages show the gap note
        ss = carry_stopsearch(ss, months)
        if ss is None:
            die(f"too few stop-and-search rows")

    # YoY: compare latest 12 months vs previous 12 in months_all
    def add_yoy(agg):
        tot=sum(agg["monthly"].get(m,0) for m in months)
        prev_months=[m for m in months_all if m not in months]
        prev_tot=sum(agg["monthly"].get(m,0) for m in prev_months) if len(prev_months)>=12 else None
        agg["yoy"]=round((tot-prev_tot)/prev_tot*100,1) if prev_tot else None
    for c in DIST: add_yoy(dist[c])
    add_yoy(allc)

    def add_type_yoy(agg):
        ty = {}
        for k in catlist:
            cur, prev = agg["byType"].get(k, 0), agg.get("byTypePrev", {}).get(k, 0)
            row = {"cur": int(cur), "prev": int(prev), "delta": int(cur) - int(prev)}
            if prev >= 20:
                row["yoy"] = round((cur - prev) / prev * 100, 1)
                row["thin"] = False
            else:
                row["yoy"] = None
                row["thin"] = True
            ty[k] = row
        agg["typeYoy"] = ty
    for c in DIST:
        add_type_yoy(dist[c])
    add_type_yoy(allc)

    # Stage then replace so a crash mid-write cannot leave empty files
    stage = os.path.join(RAW, "_stage_crime")
    os.makedirs(stage, exist_ok=True)
    summary = {
        "outcomeBuckets": OB,
        "generated": time.strftime("%Y-%m-%d"),
        # fingerprint of police.uk changelog refresh lines for this force (weekly check rebuilds if it changes)
        **_changelog_stamp(months_all),
        "months": months,
        "monthsAll": months_all,
        "nationalLatest": national_latest,  # later than months[-1] when this force has stopped publishing
        "popYear": popyear,
        "categories": [{"id": k, "name": catname.get(k, k)} for k in catlist],
        "stopsNoLocation": ss_noloc,
        "overview": {**allc, "name": forces.NAME, "force": forces.ID, "population": tp, "rate": round(allc["total"] / tp * 1000, 1)},
        "districts": [{"code": c, "name": DIST[c][0], "population": pop[c], "rate": round(dist[c]["total"] / pop[c] * 1000, 1), **dist[c]} for c in DIST],
    }
    for name, obj in (("stopsearch.json", ss), ("summary.json", summary), ("points.json", pts)):
        path = os.path.join(stage, name)
        with open(path, "w") as f:
            json.dump(obj, f, separators=(",", ":") if name != "summary.json" else None)
        if os.path.getsize(path) < 200 and not (name == "stopsearch.json" and forces.CFG.get("min_stopsearch", 500) == 0):
            die(f"staged {name} too small ({os.path.getsize(path)} bytes)")

    for name in ("stopsearch.json", "summary.json", "points.json"):
        os.replace(os.path.join(stage, name), os.path.join(OUT, name))

    print("stops", len(ss))
    print(raw_out.most_common(8))
    print("crimes", len(seen), "points", len(pts), "months", months[0], "→", months[-1], "generated", summary["generated"])
    return 0

if __name__ == "__main__":
    force = "--force" in sys.argv or os.environ.get("FORCE_REFRESH") == "1"
    sys.exit(main(force=force) or 0)
