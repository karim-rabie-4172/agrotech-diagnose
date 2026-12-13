# -*- coding: utf-8 -*-
"""يضيف لينك «نقص العناصر» في هيدر كل صفحات الموقع (مرة واحدة، idempotent)."""
import glob, io, os, re, sys

LINK = '<a href="deficiency.html?v=567" style="color:#facc15">نقص العناصر</a>'
root = sys.argv[1] if len(sys.argv) > 1 else "."
changed = 0
for p in glob.glob(os.path.join(root, "*.html")):
    s = io.open(p, encoding="utf-8").read()
    if "deficiency.html?v=567" in s:
        continue
    if '<span class="nav-quick">' not in s:
        continue
    s2 = s.replace('<span class="nav-quick">', '<span class="nav-quick">' + LINK, 1)
    # footer link
    if "</footer>" in s2 and 'deficiency.html' not in s2.split("<footer>")[-1]:
        s2 = s2.replace('</footer>', '<div style="margin-top:6px"><a href="deficiency.html?v=567" style="color:#f4e4b6;font-weight:800;text-decoration:none">نقص العناصر في المحاصيل</a></div>\n</footer>', 1)
    io.open(p, "w", encoding="utf-8").write(s2)
    changed += 1
print("patched", changed, "pages")
