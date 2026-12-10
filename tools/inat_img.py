#!/usr/bin/env python3
"""Fetch openly-licensed photos from iNaturalist observations.

Usage:
  python3 tools/inat_img.py out_dir key=TaxonName [key2=Taxon2 ...]

Picks the first research-grade observation photo whose license is cc0,
cc-by or cc-by-sa (nc/nd are skipped: the site is a commercial-free guide
but we keep the same rule everywhere), downloads the 'large' size and
records license + attribution + observation URL in <out_dir>/meta.json.
"""
import json
import os
import sys
import time
import urllib.parse
import urllib.request

UA = {"User-Agent": "AgroTechBot/1.0 (crop guide; contact@example.com)"}
OK_LICENSES = {"cc0", "cc-by", "cc-by-sa"}


def search(taxon, limit=20):
    url = "https://api.inaturalist.org/v1/observations?" + urllib.parse.urlencode(
        {
            "taxon_name": taxon,
            "photo_license": "cc0,cc-by,cc-by-sa",
            "per_page": limit,
            "order_by": "votes",
            "quality_grade": "research",
        }
    )
    d = json.load(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30))
    return d.get("results", [])


def pick(results):
    for o in results:
        for p in o.get("photos", []):
            lic = (p.get("license_code") or "").lower()
            if lic in OK_LICENSES:
                return {
                    "url": p["url"].replace("/square.", "/large."),
                    "lic": lic,
                    "artist": (p.get("attribution") or "").replace("(c) ", "").strip(),
                    "page": o.get("uri", ""),
                    "observed": o.get("observed_on", ""),
                }
    return None


def main(argv):
    out = argv[0]
    os.makedirs(out, exist_ok=True)
    path = f"{out}/meta.json"
    meta = json.load(open(path)) if os.path.exists(path) else {}
    for pair in argv[1:]:
        key, taxon = pair.split("=", 1)
        try:
            cand = pick(search(taxon))
            if not cand:
                print(f"none {key} ({taxon})")
                continue
            blob = urllib.request.urlopen(
                urllib.request.Request(cand["url"], headers=UA), timeout=60
            ).read()
            open(f"{out}/{key}.img", "wb").write(blob)
            cand["taxon"] = taxon
            meta[key] = cand
            print(f"ok {key} | {cand['lic']} | {cand['artist'][:45]} | {len(blob)//1024}KB")
        except Exception as e:  # noqa: BLE001
            print(f"ERR {key} {e}")
        time.sleep(2)
    json.dump(meta, open(path, "w"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main(sys.argv[1:])
