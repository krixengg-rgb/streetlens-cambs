#!/usr/bin/env python3
"""Clip OS Open Greenspace (OGL) TL/TF/SP tiles to one force's crime-point bbox and write centroids."""
import json, sys
from pathlib import Path
from collections import Counter

# Requires pyshp + pyproj (see raw/greenspace unpack)
try:
    import shapefile
    from pyproj import Transformer
except ImportError:
    sys.exit("need pyshp and pyproj in the environment")

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
import forces
UNPACKED = ROOT / "raw" / "greenspace" / "unpacked"
OUT = Path(forces.OUT) / "greenspace.json"

KEEP = {
    "Public Park Or Garden": "Park",
    "Playing Field": "Playing field",
    "Play Space": "Play space",
    "Sports Facility": "Sports facility",
    "Other Sports Facility": "Sports facility",
    "Tennis Court": "Tennis court",
    "Bowling Green": "Bowling green",
    "Golf Course": "Golf course",
    "Allotments Or Community Growing Spaces": "Allotments",
    "Cemetery": "Cemetery",
}

def grid_letters(e, n):
    """OSGB 100 km square letters (e.g. TL) for an easting/northing in metres."""
    e100, n100 = int(e // 100000), int(n // 100000)
    l1 = (19 - n100) - (19 - n100) % 5 + (e100 + 10) // 5
    l2 = (19 - n100) * 5 % 25 + e100 % 5
    if l1 > 7: l1 += 1
    if l2 > 7: l2 += 1
    return chr(l1 + 65) + chr(l2 + 65)


def ensure_tiles(lat0, lat1, lon0, lon1):
    """Download (once) every OS Open Greenspace 100 km tile the force bbox touches. Keyless OS OpenData, OGL."""
    import urllib.request, urllib.error, zipfile
    to_bng = Transformer.from_crs(4326, 27700, always_xy=True)
    sq = set()
    for k in range(11):
        for m in range(11):
            e, n = to_bng.transform(lon0 + (lon1 - lon0) * m / 10, lat0 + (lat1 - lat0) * k / 10)
            sq.add(grid_letters(e, n))
    zdir = ROOT / "raw" / "greenspace"
    zdir.mkdir(parents=True, exist_ok=True)
    for s in sorted(sq):
        z = zdir / f"opgrsp_essh_{s.lower()}.zip"
        if not z.exists():
            url = f"https://api.os.uk/downloads/v1/products/OpenGreenspace/downloads?area={s}&format=ESRI%C2%AE+Shapefile&redirect"
            print("download greenspace", s)
            try:
                z.write_bytes(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "StreetLens/1.0"}), timeout=300).read())
            except urllib.error.HTTPError as e:
                if e.code != 404:
                    raise
                print("no greenspace tile for", s, "(sea only)")  # e.g. TW off the Sussex coast
                continue
        dest = UNPACKED / f"OS Open Greenspace (ESRI Shape File) {s}"
        if not dest.exists():
            with zipfile.ZipFile(z) as zf:
                zf.extractall(dest)
    return sq


def main():
    pts = json.loads((Path(forces.OUT) / "points.json").read_text())
    lats = [p[0] for p in pts]
    lons = [p[1] for p in pts]
    lat0, lat1 = min(lats) - 0.08, max(lats) + 0.08
    lon0, lon1 = min(lons) - 0.12, max(lons) + 0.12
    sq = sorted(ensure_tiles(lat0, lat1, lon0, lon1))
    print("greenspace tiles", sq)
    to_wgs = Transformer.from_crs(27700, 4326, always_xy=True)
    seen, out, funcs = set(), [], Counter()
    for shp in (f for s in sq for f in (UNPACKED / f"OS Open Greenspace (ESRI Shape File) {s}").rglob("*_GreenspaceSite.shp")):
        r = shapefile.Reader(str(shp), encoding="latin-1")
        names = [f[0] for f in r.fields[1:]]
        for sr in r.iterShapeRecords():
            rec = dict(zip(names, sr.record))
            fid = rec.get("id")
            if fid in seen:
                continue
            fn = rec.get("function") or ""
            if fn not in KEEP:
                continue
            ptsxy = sr.shape.points
            if not ptsxy:
                continue
            x = sum(p[0] for p in ptsxy) / len(ptsxy)
            y = sum(p[1] for p in ptsxy) / len(ptsxy)
            lon, lat = to_wgs.transform(x, y)
            if not (lat0 <= lat <= lat1 and lon0 <= lon <= lon1):
                continue
            seen.add(fid)
            name = (rec.get("distName1") or rec.get("distName2") or "").strip()
            out.append([round(lat, 5), round(lon, 5), name or KEEP[fn], KEEP[fn]])
            funcs[KEEP[fn]] += 1
    if len(out) < forces.CFG.get("min_greenspace", 100):
        raise SystemExit(f"only {len(out)} greenspace sites; not writing greenspace.json")
    out.sort(key=lambda p: (p[3], p[2]))
    OUT.write_text(json.dumps(out, separators=(",", ":")))
    print("sites", len(out), "bytes", OUT.stat().st_size, dict(funcs))

if __name__ == "__main__":
    main()
