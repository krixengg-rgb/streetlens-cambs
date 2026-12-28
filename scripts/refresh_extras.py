#!/usr/bin/env python3
"""Build extra static layers: GP/dentists, schools, transport, house prices. Safe for CI."""
import csv, json, os, re, io, statistics, urllib.request, urllib.error, datetime, collections, time, sys

B = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, B)
import forces, hashlib
RAW = forces.RAW
OUT = forces.OUT
# national downloads are cached for 12h so a multi-force CI run fetches them once
CACHE = os.path.join(forces.RAW_NAT, "nat_cache")
os.makedirs(CACHE, exist_ok=True)
os.makedirs(RAW, exist_ok=True)
os.makedirs(OUT, exist_ok=True)
UA = {"User-Agent": "Mozilla/5.0 (StreetLens prototype; +https://github.com/krixengg-rgb/streetlens-cambs)"}

def die(msg):
    print("ERROR:", msg, file=sys.stderr)
    sys.exit(1)

def get(url, tries=5, timeout=180):
    cp = os.path.join(CACHE, hashlib.sha1(url.encode()).hexdigest())
    if os.path.exists(cp) and time.time() - os.path.getmtime(cp) < 12 * 3600 and os.path.getsize(cp) > 100:
        return open(cp, "rb").read()
    data = _get(url, tries, timeout)
    if len(data) > 100:
        open(cp, "wb").write(data)
    return data

def _get(url, tries=5, timeout=180):
    last = None
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.read()
        except Exception as e:
            last = e
            print(f"retry {i+1}/{tries}", url[:100], e)
            time.sleep(2 * (i + 1))
    die(f"download failed: {url}\n{last}")

def dl(url, path, tries=5, timeout=300):
    data = get(url, tries=tries, timeout=timeout)
    open(path, "wb").write(data)
    if os.path.getsize(path) < 100:
        die(f"downloaded file too small: {path}")
    return path

CODES = forces.CODES
C = forces.CFG
BUF = forces.buffer_filter(C["service_buffer_mi"]) if C.get("service_buffer_mi") else None
_geo = {}

def geocode(pcs):
    todo = [p for p in {p.upper().strip() for p in pcs if p} if p not in _geo]
    for i in range(0, len(todo), 100):
        body = json.dumps({"postcodes": todo[i:i + 100]}).encode()
        req = urllib.request.Request("https://api.postcodes.io/postcodes", data=body, headers={**UA, "Content-Type": "application/json"})
        last = None
        for attempt in range(5):
            try:
                with urllib.request.urlopen(req, timeout=60) as r:
                    payload = json.load(r)
                break
            except Exception as e:
                last = e
                time.sleep(2 * (attempt + 1))
        else:
            die(f"postcodes.io failed: {last}")
        for r in payload["result"]:
            q = r["result"]
            _geo[r["query"].upper()] = (q["latitude"], q["longitude"], q["codes"]["admin_district"]) if q and q["latitude"] else None
    return _geo

def w(name, obj, min_n=1):
    path = os.path.join(OUT, name)
    tmp = path + ".tmp"
    with open(tmp, "w") as f:
        json.dump(obj, f, separators=(",", ":"))
    n = len(obj) if isinstance(obj, (list, dict)) else 1
    if isinstance(obj, list) and n < min_n:
        os.remove(tmp)
        die(f"{name}: only {n} rows (min {min_n})")
    if os.path.getsize(tmp) < 50:
        os.remove(tmp)
        die(f"{name}: file too small")
    os.replace(tmp, path)
    print(name, n if isinstance(obj, (list, dict)) else "")

ACR = {"Nhs": "NHS", "Gp": "GP", "Pcn": "PCN", "Uk": "UK", "Llp": "LLP", "Hmp": "HMP", "Idh": "IDH", "Cic": "CIC", "Pms": "PMS"}
ABBR = {"Ctr": "Centre", "Tce": "Terrace", "Hlth": "Health", "Ctr.": "Centre"}


def title(s, single_word_suffix=None):
    s = re.sub(r"\bMed\.\s*", "Medical ", s, flags=re.I)
    t = re.sub(r"\b[A-Za-z]+\.?", lambda m: ACR.get(m.group(0), ABBR.get(m.group(0), m.group(0))), s.title()).replace("Centre.", "Centre").strip()
    if single_word_suffix and len(t.split()) == 1:
        t += " " + single_word_suffix  # ODS lists some branch surgeries by town name only
    return t

# --- NHS ODS GP (epraccur) & dental (egdpprac)
NHS_URLS = {
    "epraccur": [
        "https://www.odsdatasearchandexport.nhs.uk/api/getReport?report=epraccur",
        "https://files.digital.nhs.uk/assets/ods/current/epraccur.zip",
    ],
    "egdpprac": [
        "https://www.odsdatasearchandexport.nhs.uk/api/getReport?report=egdpprac",
        "https://files.digital.nhs.uk/assets/ods/current/egdpprac.zip",
    ],
}

def load_nhs_csv(rep):
    dest = os.path.join(RAW, rep + ".csv")
    last = None
    for url in NHS_URLS[rep]:
        try:
            data = get(url, tries=3, timeout=180)
            if url.endswith(".zip") or data[:2] == b"PK":
                import zipfile
                zpath = os.path.join(RAW, rep + ".zip")
                open(zpath, "wb").write(data)
                with zipfile.ZipFile(zpath) as z:
                    name = next(n for n in z.namelist() if n.lower().endswith(".csv"))
                    open(dest, "wb").write(z.read(name))
            else:
                open(dest, "wb").write(data)
            if os.path.getsize(dest) > 1000:
                print("NHS", rep, "from", url.split("/")[2])
                return dest
        except Exception as e:
            last = e
            print("NHS fallback", rep, url[:80], e)
    die(f"could not download NHS report {rep}: {last}")

for rep, out, min_n in (("epraccur", "gp.json", C.get("min_gp", 40)), ("egdpprac", "dentists.json", C.get("min_dentists", 40))):
    p = load_nhs_csv(rep)
    rows = [r for r in csv.reader(open(p, encoding="latin-1")) if len(r) > 12 and r[12] == "ACTIVE" and re.match(C["nhs_pc_re"], r[9])]
    if rep == "epraccur":
        rows = [r for r in rows if len(r) > 25 and r[25] == "RO76"]
    g = geocode([r[9] for r in rows])
    res = []
    for r in rows:
        x = g.get(r[9].upper())
        if x and (x[2] in CODES or (BUF and BUF(x[0], x[1]))):
            res.append([round(x[0], 5), round(x[1], 5), title(r[1], "Surgery" if rep == "epraccur" else None), r[9], r[0]])
    w(out, res, min_n=min_n)

# --- Schools: GIAS + Ofsted MI
gias = None
for d in range(0, 14):
    D = (datetime.date.today() - datetime.timedelta(days=d)).strftime("%Y%m%d")
    url = f"https://ea-edubase-api-prod.azurewebsites.net/edubase/downloads/public/edubasealldata{D}.csv"
    try:
        gias = dl(url, os.path.join(RAW, "gias.csv"), tries=2, timeout=180)
        print("GIAS date", D)
        break
    except SystemExit:
        continue
    except Exception as e:
        print("GIAS try", D, e)
if not gias:
    die("could not download GIAS edubasealldata for last 14 days")

api = get("https://www.gov.uk/api/content/government/statistical-data-sets/monthly-management-information-ofsteds-school-inspections-outcomes").decode()
mon = {m: i for i, m in enumerate("jan feb mar apr may jun jul aug sep oct nov dec".split())}

def key(u):
    m = re.search(r"as_at_(\d+)_([A-Za-z]+)_(\d{4})", u)
    return (int(m[3]), mon[m[2][:3].lower()], int(m[1]))

urls = sorted(set(re.findall(r'https://assets[^"\\]+latest_inspections_as_at_[^"\\]+\.csv', api)), key=key)
if not urls:
    die("no Ofsted MI CSV URLs found")
of, ofdate = {}, key(urls[-1])
for r in csv.DictReader(open(dl(urls[-1], os.path.join(RAW, "ofsted.csv")), encoding="latin-1")):
    g = r.get("Latest OEIF overall effectiveness", "")
    d = r.get("Inspection start date of latest OEIF graded inspection", "")
    m = re.search(r"remains (Outstanding|Good|Requires improvement|Inadequate)", r.get("Ungraded inspection overall outcome", ""), re.I)
    if g not in ("1", "2", "3", "4") and m:
        g = {"outstanding": "1", "good": "2", "requires improvement": "3", "inadequate": "4"}[m[1].lower()]
        d = r.get("Date of latest ungraded inspection", "") + " (ungraded check)"
    elif g == "Not judged":
        g = "NJ"
    of[r["URN"]] = (g, d)

links = collections.defaultdict(list)
lp = None
for d in range(14):
    D = (datetime.date.today() - datetime.timedelta(days=d)).strftime("%Y%m%d")
    try:
        lp = dl(f"https://ea-edubase-api-prod.azurewebsites.net/edubase/downloads/public/links_edubasealldata{D}.csv", os.path.join(RAW, "links.csv"), tries=2)
        break
    except SystemExit:
        continue
    except Exception:
        continue
if lp:
    for r in csv.DictReader(open(lp, encoding="latin-1")):
        if r["LinkType"].startswith("Predecessor"):
            links[r["URN"]].append(r["LinkURN"])

for u in urls[-1:0:-6][1:4]:
    try:
        for r in csv.DictReader(io.StringIO(get(u, tries=2, timeout=120).decode("latin-1"))):
            g = r.get("Latest OEIF overall effectiveness") or r.get("Overall effectiveness", "")
            if r["URN"] not in of and g in ("1", "2", "3", "4"):
                of[r["URN"]] = (g, r.get("Inspection start date of latest OEIF graded inspection") or r.get("Inspection start date", ""))
    except Exception as e:
        print("old MI", e)

def grade(urn, depth=0):
    o = of.get(urn, ("", ""))
    if o[0] in ("1", "2", "3", "4") or depth > 2:
        return o, False
    for p in links.get(urn, []):
        g, _ = grade(p, depth + 1)
        if g[0] in ("1", "2", "3", "4"):
            return g, True
    return o, False

GR = {"1": "Outstanding", "2": "Good", "3": "Requires improvement", "4": "Inadequate", "NJ": "No overall grade (post-2024 inspection)"}
from pyproj import Transformer
_TR0 = Transformer.from_crs(27700, 4326, always_xy=True)

def gias_wanted(r):
    if r["EstablishmentStatus (name)"] != "Open":
        return False
    if r["LA (name)"] in C["gias_las"]:
        return True
    if BUF and r.get("Easting") and r.get("Northing"):
        lon, lat = _TR0.transform(float(r["Easting"]), float(r["Northing"]))
        return BUF(lat, lon)
    return False

rows = [r for r in csv.DictReader(open(gias, encoding="latin-1")) if gias_wanted(r)]
g = geocode([r["Postcode"] for r in rows])
res = []
for r in rows:
    x = g.get(r["Postcode"].upper())
    if not x:
        continue
    o, pred = grade(r["URN"])
    res.append([round(x[0], 5), round(x[1], 5), r["EstablishmentName"], r["PhaseOfEducation (name)"], r["TypeOfEstablishment (name)"], GR.get(o[0], ""), o[1] + (" (predecessor school)" if pred and o[0] else ""), r["URN"]])
print("schools graded", sum(1 for x in res if x[5]), "of", len(res))
w("schools.json", res, min_n=C["min_schools"])

# --- NaPTAN
from pyproj import Transformer
TR = Transformer.from_crs(27700, 4326, always_xy=True)
stops, rail = [], {}

for a in C["naptan_areas"]:
    p = os.path.join(RAW, f"naptan_{a}.csv")
    open(p, "wb").write(get(f"https://naptan.api.dft.gov.uk/v1/access-nodes?dataFormat=csv&atcoAreaCodes={a}", timeout=180))
    for r in csv.DictReader(open(p, encoding="utf-8-sig")):
        if r.get("Status", "active").lower() != "active" or not r["Easting"]:
            continue
        lng, lat = TR.transform(float(r["Easting"]), float(r["Northing"]))
        lat, lng = round(lat, 5), round(lng, 5)
        if r["StopType"] in ("BCT", "BCS", "BCQ"):
            stops.append([lat, lng, r["CommonName"] + ((" (" + r["Indicator"] + ")") if r["Indicator"] else "")])

p = os.path.join(RAW, "naptan_910.csv")
open(p, "wb").write(get("https://naptan.api.dft.gov.uk/v1/access-nodes?dataFormat=csv&atcoAreaCodes=910", timeout=180))
for r in csv.DictReader(open(p, encoding="utf-8-sig")):
    if r["StopType"] != "RLY" or r.get("Status", "active").lower() != "active" or not r["Easting"]:
        continue
    lng, lat = TR.transform(float(r["Easting"]), float(r["Northing"]))
    if forces.in_bbox(lat, lng):
        n = re.sub(r"\s*Rail Station.*", "", r["CommonName"]).strip() + " station"
        rail.setdefault(n, [round(lat, 5), round(lng, 5), n])
w("stops.json", stops, min_n=C["min_stops"])
w("rail.json", list(rail.values()), min_n=C.get("min_rail", 20))

# --- HM Land Registry Price Paid
y = datetime.date.today().year
sales = []
dn = C["lr_districts"]
for yr in (y - 1, y):
    url = f"http://prod2.publicdata.landregistry.gov.uk.s3-website-eu-west-1.amazonaws.com/pp-{yr}.csv"
    path = os.path.join(RAW, f"pp_{yr}.csv")
    try:
        dl(url, path, timeout=600)
        txt = open(path, encoding="latin-1").read()
    except Exception as e:
        print("pp", yr, e)
        continue
    for r in csv.reader(io.StringIO(txt)):
        if len(r) > 14 and r[12] in dn and r[3] and r[14] == "A":
            sales.append((r[2][:10], int(r[1]), r[3], r[12]))
if len(sales) < C.get("min_sales", 1000):
    die(f"too few house sales: {len(sales)}")
last = max(s[0] for s in sales)
d = datetime.date.fromisoformat(last)
start = (d.replace(day=1) - datetime.timedelta(days=335)).replace(day=1).isoformat()
sales = [s for s in sales if s[0] >= start]
sec, dis = collections.defaultdict(list), collections.defaultdict(list)
for _, p, pc, dd in sales:
    sec[pc[:-2].strip()].append(p)
    dis[dn[dd]].append(p)
if len(dis) < len(forces.DIST):
    die(f"house price districts incomplete: {list(dis)}")
w("prices.json", {
    "from": start, "to": last, "note": "Standard (category A) residential sales",
    "districts": {k: [int(statistics.median(v)), len(v)] for k, v in dis.items()},
    "sectors": {k: [int(statistics.median(v)), len(v)] for k, v in sec.items()},
    "ofstedAsAt": "%d-%02d-%02d" % (ofdate[0], ofdate[1] + 1, ofdate[2]),
})
print("extras OK")
