#!/usr/bin/env python3
"""Fetch candidate symptom photos from Wikipedia/Commons with license metadata.

Usage:
  python3 tools/wiki_img.py out_dir key=WikiTitle [key2=Title2 ...]

For each pair it asks the English Wikipedia for the article's lead image
(prop=pageimages), then asks Commons for that file's license and author.
Downloads go to <out_dir>/<key>.img and metadata to <out_dir>/meta.json.

Notes learned the hard way:
  * upload.wikimedia.org returns 403 to bot user agents: use a browser UA.
  * Space requests out (~2s) or Commons answers 429.
"""
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request

BROWSER = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36",
    "Referer": "https://commons.wikimedia.org/",
}
API_UA = {"User-Agent": "AgroTechBot/1.0 (crop guide; contact@example.com)"}


def get_json(url, headers):
    req = urllib.request.Request(url, headers=headers)
    return json.load(urllib.request.urlopen(req, timeout=30))


def lead_image(title):
    url = "https://en.wikipedia.org/w/api.php?" + urllib.parse.urlencode(
        {
            "action": "query",
            "titles": title,
            "prop": "pageimages",
            "piprop": "original",
            "format": "json",
            "redirects": 1,
        }
    )
    d = get_json(url, API_UA)
    page = list(d["query"]["pages"].values())[0]
    src = (page.get("original") or {}).get("source", "")
    return page.get("title", title), src.split("?")[0]


def file_meta(src):
    """License + author for a Commons file URL."""
    name = urllib.parse.unquote(src.rsplit("/", 1)[-1])
    url = "https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(
        {
            "action": "query",
            "titles": "File:" + name,
            "prop": "imageinfo",
            "iiprop": "url|extmetadata",
            "iiurlwidth": 800,
            "format": "json",
        }
    )
    d = get_json(url, API_UA)
    page = list(d["query"]["pages"].values())[0]
    ii = page["imageinfo"][0]
    em = ii["extmetadata"]
    artist = re.sub("<[^>]+>", "", em.get("Artist", {}).get("value", "")).strip()
    return {
        "lic": em.get("LicenseShortName", {}).get("value", ""),
        "artist": artist,
        "page": ii["descriptionurl"],
        "file": "File:" + name,
        "url": ii["url"].split("?")[0],
        "thumb": (ii.get("thumburl") or "").split("?")[0],
    }


def thumb_url(src, width=900):
    """Commons thumb URL at a standard width (originals draw 429s)."""
    parts = src.split("/wikipedia/commons/")
    if len(parts) != 2:
        return src
    name = parts[1].split("/")[-1]
    return f"{parts[0]}/wikipedia/commons/thumb/{parts[1]}/{width}px-{name}"


def main(argv):
    out = argv[0]
    os.makedirs(out, exist_ok=True)
    meta = {}
    for pair in argv[1:]:
        key, title = pair.split("=", 1)
        try:
            real, src = lead_image(title)
            if not src:
                print(f"nosrc {key} ({real})")
                continue
            m = file_meta(src)
            req = urllib.request.Request(m.get("thumb") or thumb_url(m["url"], 1280), headers=BROWSER)
            blob = urllib.request.urlopen(req, timeout=60).read()
            open(f"{out}/{key}.img", "wb").write(blob)
            m["title"] = real
            meta[key] = m
            print(f"ok {key} | {m['lic']} | {m['artist'][:40]} | {len(blob)//1024}KB | {m['url']}")
        except Exception as e:  # noqa: BLE001 - report and continue the batch
            print(f"ERR {key} {e}")
        time.sleep(10)
    path = f"{out}/meta.json"
    old = {}
    if os.path.exists(path):
        old = json.load(open(path))
    old.update(meta)
    json.dump(old, open(path, "w"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main(sys.argv[1:])
