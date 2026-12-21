#!/usr/bin/env python3
"""Has police.uk refreshed data for months this force already covers?

  python3 scripts/changelog_refresh.py            (uses SL_FORCE) prints "refresh" or "none"; always exits 0.

police.uk's changelog (https://data.police.uk/changelog/) lists, under the release month, lines such as
"Gloucestershire Constabulary: Crime data refresh from February 2026 to September 2026." The weekly workflow
normally rebuilds a force only when police.uk has a newer month; this check lets it rebuild when an
already-covered month was refreshed.

The answer is a fingerprint of the refresh lines for this force that touch its stored months. It is compared
with the fingerprint recorded when the force was last built (summary.json "changelogRefreshes"); for data
built before that field existed, changelog_baseline.json (the state on 21 Dec 2026) stands in.
Fails safe: if the changelog cannot be fetched or read, it prints "none" and the month check decides.
"""
import hashlib, html, json, os, re, sys, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import forces

MON = {m: i + 1 for i, m in enumerate(["January", "February", "March", "April", "May", "June", "July",
                                       "August", "September", "October", "November", "December"])}
# names the changelog uses that differ from forces.py "police"
ALIASES = {
    "hampshire": ["Hampshire Constabulary"],
    "avon-and-somerset": ["Avon & Somerset Constabulary", "Avon and Somerset Constabulary"],
    "devon-and-cornwall": ["Devon and Cornwall Police", "Devon and Cornwall"],
    "sussex": ["Sussex Constabulary"],
}


def norm(n):
    return re.sub(r"[^a-z]", "", n.lower().replace("&", "and"))


def entries(page):
    s = html.unescape(re.sub(r"<[^>]+>", "\n", page))
    sec, out = None, []
    for l in (x.strip() for x in s.split("\n")):
        if not l:
            continue
        m = re.fullmatch(r"([A-Z][a-z]+) (\d{4})", l)
        if m and m.group(1) in MON:
            sec = f"{int(m.group(2)):04d}-{MON[m.group(1)]:02d}"
            continue
        if sec:
            out.append((sec, l))
    return out


def refreshes(page, fid, months_all):
    """Sorted refresh lines for this force, published in or after the first stored month and touching a stored month."""
    keys = {norm(forces.FORCES[fid]["police"])} | {norm(a) for a in ALIASES.get(fid, [])}
    first = min(months_all) if months_all else ""
    found = set()
    for sec, l in entries(page):
        m = re.match(r"([^:]{3,60}): (.*)", l)
        if not m or norm(m.group(1)) not in keys:
            continue
        txt = m.group(2)
        if "refresh" not in txt.lower() or "not provided" in txt.lower():
            continue
        if sec < first:
            continue
        touched = [f"{int(y):04d}-{MON[mo]:02d}" for mo, y in re.findall(r"([A-Z][a-z]+) (\d{4})", txt) if mo in MON]
        touched = [t for t in touched if t != sec] or [sec]
        if months_all and max(touched) < first:
            continue
        found.add(f"{sec}|{l}")
    return sorted(found)


def fingerprint(lines):
    return hashlib.sha1("\n".join(lines).encode()).hexdigest()[:16]


def fetch():
    req = urllib.request.Request("https://data.police.uk/changelog/", headers={"User-Agent": "StreetLens-ci"})
    return urllib.request.urlopen(req, timeout=60).read().decode("utf-8", "ignore")


def recorded(summary, fid):
    if "changelogRefreshes" in summary:
        return summary["changelogRefreshes"]
    try:
        return json.load(open(os.path.join(HERE, "changelog_baseline.json"))).get(fid)
    except Exception:
        return None


def status(page, fid, summary):
    months_all = summary.get("monthsAll") or summary.get("months") or []
    now = fingerprint(refreshes(page, fid, months_all))
    was = recorded(summary, fid)
    return ("refresh" if was is not None and now != was else "none"), now, was


def main():
    fid = forces.ID
    try:
        p = os.path.join(forces.OUT, "summary.json")
        if not os.path.exists(p):
            print("none"); return
        summary = json.load(open(p))
        st, now, was = status(fetch(), fid, summary)
        print(f"{forces.NAME}: changelog refresh fingerprint now {now}, recorded {was} -> {st}", file=sys.stderr)
        print(st)
    except Exception as e:  # fail safe: the existing month check decides
        print(f"changelog check failed ({e}); falling back to the month check", file=sys.stderr)
        print("none")


if __name__ == "__main__":
    main()
