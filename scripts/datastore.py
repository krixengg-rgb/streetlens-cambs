#!/usr/bin/env python3
"""Pack or unpack one force's built data, so data lives in a GitHub release (tag data-store)
instead of being committed every week.

  python3 scripts/datastore.py pack <force> <out.tar.gz>
  python3 scripts/datastore.py unpack <in.tar.gz>
  python3 scripts/datastore.py check            # every force in forces.py has its data in public/

What goes in one force's pack:
  Cambridgeshire (the default force): public/data/* except f/, and public/feeds/* files (not subfolders)
  Any other force: public/data/f/<id>/ and public/feeds/<id>/
Static district pages and the sitemap are rebuilt at deploy time from all forces, so they are not packed.
"""
import os, sys, tarfile, json
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def members(fid, default):
    pub = os.path.join(ROOT, "public")
    out = []
    if fid == default:
        for base, skip_dirs in (("data", {"f"}), ("feeds", None)):
            d = os.path.join(pub, base)
            for name in sorted(os.listdir(d)):
                p = os.path.join(d, name)
                if os.path.isdir(p) and (skip_dirs is None or name in skip_dirs):
                    continue
                out.append(os.path.join("public", base, name))
    else:
        for base in ("data/f", "feeds"):
            p = os.path.join("public", base, fid)
            if os.path.isdir(os.path.join(ROOT, p)):
                out.append(p)
    return out


def main():
    import forces as forces_list
    forces_list.IDS = list(forces_list.FORCES)
    cmd = sys.argv[1]
    if cmd == "pack":
        fid, dest = sys.argv[2], sys.argv[3]
        m = members(fid, forces_list.DEFAULT)
        if not any(x.endswith("summary.json") or x.endswith("/" + fid) for x in m):
            raise SystemExit(f"no data for {fid}")
        with tarfile.open(dest, "w:gz", compresslevel=9) as t:
            for x in m:
                t.add(os.path.join(ROOT, x), arcname=x)
        print("packed", fid, dest, os.path.getsize(dest) // 1024, "KB")
    elif cmd == "unpack":
        with tarfile.open(sys.argv[2]) as t:
            for mbr in t.getmembers():
                if not mbr.name.startswith("public/") or ".." in mbr.name or mbr.issym() or mbr.islnk():
                    raise SystemExit("unsafe member " + mbr.name)
            t.extractall(ROOT, filter="data")
        print("unpacked", sys.argv[2])
    elif cmd == "check":
        bad = []
        for fid in forces_list.IDS:
            rel = "public/data/summary.json" if fid == forces_list.DEFAULT else f"public/data/f/{fid}/summary.json"
            p = os.path.join(ROOT, rel)
            if not os.path.exists(p):
                bad.append(fid)
                continue
            s = json.load(open(p))
            print(f"{s['overview']['name']}: {s['months'][0]} → {s['months'][-1]}, generated {s['generated']}, crimes {s['overview']['total']}")
        if bad:
            raise SystemExit("missing data for: " + ", ".join(bad))
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
