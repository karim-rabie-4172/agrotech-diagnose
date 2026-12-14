#!/usr/bin/env python3
"""يحدد العنصر النشط في هيدر الموقع حسب نوع الصفحة.
الاستخدام: python3 scripts/set_active_nav.py            (تجربة بدون كتابة)
           python3 scripts/set_active_nav.py --apply    (يكتب التغييرات)
"""
import glob, os, re, sys

APPLY = "--apply" in sys.argv


def target_for(fn):
    n = os.path.basename(fn)
    if n == "index.html":
        return "index.html"
    if n == "crops.html" or n.startswith("crop-") or n.startswith("amrad-crop-"):
        return "crops.html"
    if n.startswith("amrad"):
        return "amrad.html"
    if n.startswith("weeds"):
        return "weeds.html"
    if n.startswith(("guide", "active", "formulation")):
        return "actives.html"
    if n.startswith("deficiency"):
        return "deficiency.html"
    if n.startswith("article"):
        return "articles.html"
    if n.startswith(("about", "contact")):
        return "about.html"
    return None


HDR = re.compile(r'<header class="hd".*?</header>', re.S)
changed = []
skipped = []
for f in sorted(glob.glob("*.html")):
    tgt = target_for(f)
    src = open(f, encoding="utf-8").read()
    m = HDR.search(src)
    if not m or not tgt:
        skipped.append(f)
        continue
    blk = m.group(0)
    new = re.sub(r'<a class="on" href=', '<a href=', blk)
    new = re.sub(r'<a href="([^"]*)" class="on"', r'<a href="\1"', new)
    if f'<a href="{tgt}"' not in new:
        skipped.append(f)
        continue
    new = new.replace(f'<a href="{tgt}"', f'<a class="on" href="{tgt}"', 1)
    if new != blk:
        changed.append(f)
        if APPLY:
            open(f, "w", encoding="utf-8").write(src[: m.start()] + new + src[m.end():])

print("changed:", len(changed), "skipped:", len(skipped))
print("sample:", changed[:8])
