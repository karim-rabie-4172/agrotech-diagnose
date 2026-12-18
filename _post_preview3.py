# -*- coding: utf-8 -*-
"""Optimize images for preview3 + swap in the template2 home + measure weights."""
import os, re, glob, shutil
from PIL import Image

ROOT = '/downloads/hv2'
BASE = ROOT + '/preview3'
OUT = BASE + '/images/opt'
os.makedirs(OUT, exist_ok=True)

# reuse already-built variants from preview2/b when present
SRC_OPT = ROOT + '/preview2/b/images/opt'
reused = 0
SRC_OPT = '/nonexistent'
if os.path.isdir(SRC_OPT):
    for fn in os.listdir(SRC_OPT):
        dst = os.path.join(OUT, fn)
        if not os.path.exists(dst):
            shutil.copyfile(os.path.join(SRC_OPT, fn), dst)
            reused += 1
print('reused variants:', reused)

needed = set()
for f in glob.glob(BASE + '/*.html'):
    t = open(f, encoding='utf-8').read()
    needed |= set(re.findall(r'images/opt/([^"?#]+\.webp)', t))
print('needed:', len(needed))

index = {}
for dirpath, _, files in os.walk(ROOT + '/images'):
    for fn in files:
        stem, ext = os.path.splitext(fn)
        if ext.lower() in ('.webp', '.jpg', '.jpeg', '.png'):
            index.setdefault(stem, os.path.join(dirpath, fn))

made = missing = 0
for v in sorted(needed):
    out_path = os.path.join(OUT, v)
    if os.path.exists(out_path):
        continue
    stem = os.path.splitext(v)[0]
    src = index.get(stem)
    if not src:
        missing += 1
        continue
    try:
        im = Image.open(src).convert('RGB')
        w, h = im.size
        le = max(w, h)
        if le > 320:
            r = 320.0 / le
            im = im.resize((max(1, int(w * r)), max(1, int(h * r))), Image.LANCZOS)
        im.save(out_path, 'WEBP', quality=72, method=4)
        made += 1
    except Exception as e:
        missing += 1
print('made:', made, 'missing:', missing)

# ---- home: now built from template3 by _build_home3.py (HOME_FROM_TEMPLATE3)
if False:  # legacy template2 home swap, superseded
src_home = ROOT + '/preview2/b/home.html'
h = open(src_home, encoding='utf-8').read()
h = h.replace('href="assets/site.css"', 'href="assets/home2.css"')
h = h.replace('../../images/', '../images/')
# optimized card images + dims
def _home_img(m):
    tag = m.group(0)
    src = re.search(r'src="\.\./images/([^"]+)"', tag)
    if not src:
        return tag
    stem = os.path.splitext(os.path.basename(src.group(1)))[0]
    p = os.path.join(OUT, stem + '.webp')
    if not os.path.exists(p):
        return tag
    im = Image.open(p)
    return ('<img src="images/opt/%s.webp" alt="%s" width="%d" height="%d" loading="lazy" decoding="async">'
            % (stem, (re.search(r'alt="([^"]*)"', tag).group(1) if 'alt=' in tag else ''), im.size[0], im.size[1]))
h = re.sub(r'<img[^>]*\.\./images/[^>]*>', _home_img, h)
h = h.replace('كل الصفحات (30)', 'كل الصفحات (40)')
h = re.sub(r'صفحة (\d+) من 30', r'صفحة \1 من 40', h)
hero_css = ('background:linear-gradient(to left,rgba(6,48,31,.94) 0%,rgba(6,48,31,.72) 45%,rgba(6,48,31,.35) 100%),'
            "url('assets/hero-home.webp') center/cover no-repeat")
h = re.sub(r'<div class="phero"([^>]*)>', '<div class="phero" style="%s"%s>' % (hero_css, r'\1'), h, count=1)
bar_css = ("<style>.giant-bar{height:66px;display:flex;align-items:center;justify-content:center;"
           "background:#06301f;color:#fff;font-weight:900;letter-spacing:.22em;"
           "font-size:clamp(20px,5.2vw,34px);font-family:'Cairo',system-ui,sans-serif}</style>")
h = h.replace('</head>', bar_css + '</head>', 1)
h = h.replace('<body>', '<body><div class="giant-bar" dir="ltr" aria-label="AGROTECH"><span>AGROTECH</span></div>', 1)
open(BASE + '/home.html', 'w', encoding='utf-8').write(h)
print('home written KB', round(len(h.encode()) / 1024))

# copy template2 css + hero for the home
shutil.copyfile(ROOT + '/preview2/b/assets/site.css', BASE + '/assets/home2.css')
if os.path.exists(ROOT + '/preview3/assets/hero-home.webp'):
    pass
else:
    im = Image.open(ROOT + '/images/hero-home.webp').convert('RGB')
    w, hh = im.size
    if max(w, hh) > 1600:
        r = 1600.0 / max(w, hh)
        im = im.resize((int(w * r), int(hh * r)), Image.LANCZOS)
    im.save(BASE + '/assets/hero-home.webp', 'WEBP', quality=80, method=4)

# ---- measure tomato page ----
page = BASE + '/tomato.html'
t = open(page, encoding='utf-8').read()
srcs = re.findall(r'src="(images/opt/[^"]+)"', t)
first = srcs[:24]
sz = lambda lst: sum(os.path.getsize(os.path.join(BASE, s)) for s in lst if os.path.exists(os.path.join(BASE, s)))
css = os.path.getsize(BASE + '/assets/site.css')
html = len(t.encode())
print('tomato HTML %.0f KB | CSS %.0f KB' % (html / 1024, css / 1024))
print('images %d total, %d first view' % (len(srcs), len(first)))
print('first view: %.0f KB' % ((html + css + sz(first)) / 1024))
print('full page:  %.0f KB' % ((html + css + sz(srcs)) / 1024))
