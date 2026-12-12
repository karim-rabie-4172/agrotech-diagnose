# -*- coding: utf-8 -*-
"""تجهيز بيانات المجاميع الموسّعة + خريطة كريدت الصور."""
import json, io, os, shutil

PAIRS = [
    ('HRAC', '/downloads/groups-hrac-all-2026-6767aa28.json', 'data/groups-hrac.json'),
    ('FRAC', '/downloads/groups-frac-all-2026-c44c88f4.json', 'data/groups-frac.json'),
    ('IRAC', '/downloads/groups-irac-all-2026-70ab7902.json', 'data/groups-irac.json'),
]
for s, src, dst in PAIRS:
    shutil.copy2(src, dst)
    d = json.load(io.open(dst, encoding='utf-8'))
    print(dst, len(d['groups']), 'groups,', sum(1 for g in d['groups'] if g.get('registered')), 'registered')

# كريدت الصور: من ملفات النسخة الأولى (فيها artist/license/commons_page)
credits = {}
OLD = ['/downloads/groups-hrac-2026-3619cd47.json',
       '/downloads/groups-frac-2026-05e91d79.json',
       '/downloads/groups-irac-2026-ad7e9dd2.json']
for f in OLD:
    if not os.path.exists(f):
        continue
    d = json.load(io.open(f, encoding='utf-8'))
    for g in d.get('groups') or []:
        for key in ('image', 'image_secondary'):
            im = g.get(key) or {}
            fn = str(im.get('file') or '')
            if fn:
                credits[fn] = {k: im.get(k) for k in ('file', 'subject_ar', 'subject_latin', 'artist',
                                                      'license', 'license_url', 'commons_page', 'width', 'height')}
print('credits:', len(credits))

# عرض الصور من ملف الأبعاد لو الكريدت مش فيه مقاس
try:
    w = json.load(io.open('data/img-widths.json', encoding='utf-8'))
except Exception:
    w = {}
for fn, c in credits.items():
    if not c.get('width'):
        v = w.get('images/weeds/' + fn) or w.get(fn) or w.get(fn.replace('.jpg', ''))
        if isinstance(v, dict):
            c['width'] = v.get('w') or v.get('width')
            c['height'] = v.get('h') or v.get('height')
        elif isinstance(v, int):
            c['width'] = v

io.open('data/group-image-credits.json', 'w', encoding='utf-8').write(
    json.dumps(credits, ensure_ascii=False, indent=0))

# كل الصور المستخدمة موجودة؟
missing = set()
for s, src, dst in PAIRS:
    d = json.load(io.open(dst, encoding='utf-8'))
    for g in d['groups']:
        for fn in (g.get('images') or []):
            if not os.path.exists('images/weeds/' + fn):
                missing.add(fn)
print('missing image files:', sorted(missing)[:20], 'total', len(missing))
