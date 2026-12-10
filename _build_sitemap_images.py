# -*- coding: utf-8 -*-
"""يبني sitemap-images.xml: كل صورة مهمة على الموقع مربوطة بالصفحة اللي فيها."""
import json, os, re, html

BASE = 'https://karim-rabie-4172.github.io/agrotech-diagnose/'
def url(p): return BASE + p.lstrip('/')
def esc(t): return html.escape(t, quote=True)

crops = json.load(open('data/crops.json', encoding='utf-8'))
by_name = {c['name']: c['key'] for c in crops}

entries = []  # (page, img_path, title, caption)

# 1) الرئيسية + about: صورة كريم واللوجو
PORTRAIT = 'images/brand/kareem-portrait-2026d.webp'
LOGO = 'images/brand/logo-2026-group.jpg'
FACE = 'images/brand/kareem-rabie-agrotech-pest-control.jpg'
for page in ('index.html', 'about.html'):
    entries.append((page, PORTRAIT, 'م. كريم ربيع — مهندس مكافحة آفات | Karim Rabie, pest control engineer',
                    'صورة م. كريم ربيع، اجرو تيك جروب | Portrait of Karim Rabie, AgroTech Group'))
    entries.append((page, FACE, 'م. كريم ربيع في الحقل | Karim Rabie in the field',
                    'مهندس مكافحة آفات — اجرو تيك جروب | Pest control engineer, AgroTech Group'))
    entries.append((page, LOGO, 'شعار اجرو تيك جروب | AgroTech Group logo',
                    'شعار الشركة | Company logo'))

# 2) صور المحاصيل → صفحة المحصول
for c in crops:
    p = 'images/heroes/%s.jpg' % c['key']
    if not os.path.exists(p):
        continue
    entries.append(('crop.html?c=%s' % c['key'], p,
                    '%s — صورة المحصول | %s crop' % (c['name'], c['name']),
                    'صورة محصول %s — اجرو تيك جروب | %s crop photo, AgroTech Group' % (c['name'], c['name'])))

# 3) معرض صور أمراض الكتاب → gallery-book5.html
g = open('gallery-book5.html', encoding='utf-8').read()
# اسم المحصول لكل قسم
sec_names = dict(re.findall(r'<details class="g5sec" id="(s-\d+)">\s*<summary><span class="g5h">([^<]+)</span>', g))
def num_ar(n): return ''.join('٠١٢٣٤٥٦٧٨٩'[int(d)] for d in str(n))
rows = re.findall(r'<template class="g5tpl" data-sec="(s-\d+)">.*?<a class="g5a" href="(images/book5/[^"]+)"', g, flags=re.S)
inline = re.findall(r'<details class="g5row">.*?<a class="g5a" href="(images/book5/[^"]+)"[^>]*data-pg="صفحة ([٠-٩]+)"', g, flags=re.S)
seen = set()
for sec, img in rows:
    m = re.search(r'pg-(\d{3})\.webp', img)
    if not m or img in seen: continue
    seen.add(img)
    n = int(m.group(1)); name = sec_names.get(sec, 'غير محدد')
    entries.append(('gallery-book5.html', img,
                    'أمراض الخضر — صفحة %s، %s | Crop diseases page %d, %s' % (num_ar(n), name, n, name),
                    'صورة من معرض أمراض الخضر: صفحة %s — %s | Crop disease gallery page %d — %s' % (num_ar(n), name, n, name)))
for img, pg in inline:
    if img in seen: continue
    seen.add(img)
    m = re.search(r'pg-(\d{3})\.webp', img)
    n = int(m.group(1)) if m else 0
    entries.append(('gallery-book5.html', img,
                    'أمراض الخضر — صفحة %s | Crop diseases page %d' % (pg, n),
                    'صورة من معرض أمراض الخضر: صفحة %s | Crop disease gallery page %d' % (pg, n)))

# 4) صور الأمراض في المكتبة → صفحة المحصول
di = json.load(open('data/disease-images.json', encoding='utf-8'))
for e in di:
    img = e.get('img', '').split('?')[0]
    if not img or not os.path.exists(img): continue
    key = by_name.get(e.get('crop'))
    page = 'crop.html?c=%s' % key if key else 'library.html'
    d = e.get('disease', '')
    entries.append((page, img,
                    '%s — %s | %s' % (d, e.get('crop', ''), d),
                    'صورة أعراض: %s — %s | Symptom photo: %s' % (d, e.get('crop', ''), d)))

# تجميع حسب الصفحة
# استبعاد الصور الفاضية/الصغيرة جدًا (أقل من 5 كيلوبايت)
entries = [e for e in entries if os.path.exists(e[1]) and os.path.getsize(e[1]) >= 5000]

pages = {}
for page, img, title, cap in entries:
    pages.setdefault(page, [])
    if any(x[0] == img for x in pages[page]):
        continue
    pages[page].append((img, title, cap))

out = ['<?xml version="1.0" encoding="UTF-8"?>',
       '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">']
nimg = 0
for page in sorted(pages):
    out.append('  <url><loc>%s</loc>' % esc(url(page)))
    for img, title, cap in pages[page]:
        nimg += 1
        out.append('    <image:image><image:loc>%s</image:loc><image:title>%s</image:title><image:caption>%s</image:caption></image:image>'
                   % (esc(url(img)), esc(title), esc(cap)))
    out.append('  </url>')
out.append('</urlset>')
open('sitemap-images.xml', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
print('pages', len(pages), 'images', nimg)
