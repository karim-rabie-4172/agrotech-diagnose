#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""مراجعة آلية: صور مداخل على محصول تاني.
مخرجات: /downloads/cross-crop-audit.csv + data/hidden-crosscrop.json"""
import json, io, os, re, hashlib, csv
from collections import defaultdict
from PIL import Image

d = json.load(io.open('data/crop-content.json', encoding='utf-8'))
CROPS = json.load(io.open('data/crops.json', encoding='utf-8'))
IW = json.load(io.open('data/img-widths.json', encoding='utf-8'))

KEY2AR = {c['key']: c['name'] for c in CROPS}
AR2KEY = {c['name']: c['key'] for c in CROPS}

# كلمات إنجليزي في أسماء الملفات بتشاور على محصول
SYN = {
    # كلمات عائلة/مرادفات بتشاور على أكتر من محصول
    'brass': ['cabbage', 'cauliflower', 'broccoli', 'turnip', 'radish'],
    'cucurb': ['cucumber', 'melon-watermelon', 'zucchini', 'pumpkin'],
    'citrus': ['orange', 'lemon', 'mandarin', 'grapefruit'],
    'corn': ['maize'],
    'allium': ['onion', 'garlic'],
    'groundnut': ['peanut'],
    'sugar': ['sugarcane', 'sugarbeet'],
    'watermelon': ['melon-watermelon'],
    'melon': ['melon-watermelon'],
    'roselle': ['hibiscus'],
    'alfalfa': ['berseem'],
    'canola': ['canola'],
    'datepalm': ['datepalm'],
    'sweetpotato': ['sweetpotato'],
}

def clean(p):
    return (p or '').split('?')[0]

def ok_img(p):
    p = clean(p)
    if not p or not os.path.exists(p):
        return False
    v = IW.get(p)
    if v:
        return v[0] >= 700
    try:
        with Image.open(p) as im:
            return im.size[0] >= 700
    except Exception:
        return False

def treat(e):
    cc = e.get('control') or {}
    return any((cc.get(k) or '').strip() for k in ('cultural', 'biological', 'chemical')) or bool(e.get('control_extra'))

def entry_imgs(e):
    out = []
    for c in (e.get('img'), e.get('img2'), e.get('img3')):
        p = clean(c)
        if p:
            out.append(p)
    for g in (e.get('imgs') or []):
        p = clean(g.get('src') if isinstance(g, dict) else g)
        if p:
            out.append(p)
    return out

# 1) الصور المعروضة + تجميع حسب الملف والهاش
shown = []
path_crops = defaultdict(set)
for ck, cv in d.items():
    if not isinstance(cv, dict):
        continue
    crop_ar = cv.get('name_ar') or ck
    for e in (cv.get('entries') or []):
        if not (treat(e) and ok_img(e.get('img') or e.get('img2') or e.get('img3') or
                                    next((g.get('src') if isinstance(g, dict) else g for g in (e.get('imgs') or [])), ''))):
            continue
        imgs = entry_imgs(e)
        if not imgs:
            continue
        shown.append((ck, crop_ar, e.get('id'), e.get('name_ar'), imgs[0], e))
        for p in imgs:
            path_crops[p].add(ck)

hashes = {}
for p in path_crops:
    try:
        hashes[p] = hashlib.md5(io.open(p, 'rb').read()).hexdigest()
    except Exception:
        hashes[p] = ''
hash_crops = defaultdict(set)
for p, h in hashes.items():
    if h:
        for ck in path_crops[p]:
            hash_crops[h].add(ck)

# 2) أسماء المحاصيل العربي والإنجليزي
AR_NAMES = [(c['name'], c['key']) for c in CROPS if len(c['name']) >= 4]
EN_SLUGS = {}
for c in CROPS:
    EN_SLUGS[c['key']] = c['key'].split('-')[0]

_DNS = set()
for _ck, _cv in d.items():
    if not isinstance(_cv, dict):
        continue
    for _e in (_cv.get('entries') or []):
        _n = str(_e.get('name_ar') or '').strip()
        if len(_n) >= 6:
            _DNS.add(_n)
            _p = re.sub(r'\s*\([^)]*\)\s*', ' ', _n).strip()
            if len(_p) >= 6:
                _DNS.add(_p)
ALL_DISEASE_NAMES = sorted(_DNS, key=len, reverse=True)

rows = []
flags = {}
for ck, crop_ar, eid, ename, img, e in shown:
    reasons = []
    # (1) نفس الملف أو نفس الهاش على محصول تاني
    other = path_crops.get(img, set()) - {ck}
    if other:
        reasons.append('نفس الملف مستخدم في: ' + '، '.join(KEY2AR.get(o, o) for o in sorted(other)))
    else:
        h = hashes.get(img)
        oc = hash_crops.get(h, set()) - {ck} if h else set()
        if oc:
            reasons.append('نفس الهاش على: ' + '، '.join(KEY2AR.get(o, o) for o in sorted(oc)))
    # (2) اسم الملف فيه محصول تاني
    base = os.path.basename(img).lower()
    toks = re.split(r'[^a-z]+', base)
    hits = set()
    for t in toks:
        if not t:
            continue
        if t in SYN:
            for c in SYN[t]:
                if c != ck and c in KEY2AR:
                    hits.add(c)
        if t in EN_SLUGS.values() and t not in ('',):
            for k, s in EN_SLUGS.items():
                if s == t and k != ck:
                    hits.add(k)
    if hits:
        reasons.append('اسم الملف فيه: ' + '، '.join(KEY2AR.get(h, h) for h in sorted(hits)))
    # (3) الكريدت/الكابشن بيذكر محصول تاني — من غير اسم المدخل نفسه
    txt = ' '.join([str(e.get('img_source') or ''), str(e.get('img_note') or ''),
                    ' '.join(str(g.get('source') or '') for g in (e.get('imgs') or []) if isinstance(g, dict)),
                    ' '.join(str(g.get('caption') or '') for g in (e.get('imgs') or []) if isinstance(g, dict))])
    # نشيل اسم المدخل من النص قبل المطابقة: اسم المرض نفسه ممكن يكون فيه كلمة محصول
    # (مثال: «عفن اللوز» في القطن — اللوز هنا كبسولة القطن مش فاكهة اللوز)
    ename_full = str(ename or '').strip()
    variants = {ename_full}
    if ename_full:
        variants.add(re.sub(r'\s*\([^)]*\)\s*', ' ', ename_full).strip())
        variants.add(re.sub(r'\s+في\s+.*$', '', ename_full).strip())
    for v in sorted(variants, key=len, reverse=True):
        if len(v) >= 6:
            txt = txt.replace(v, ' ')
    # أسماء أمراض الموقع كلها: كلمة محصول جوه اسم مرض مش دليل على محصول تاني
    # (مثال: «عفن اللوز في القطن» — اللوز هنا كبسولة القطن)
    for dn in ALL_DISEASE_NAMES:
        if dn in txt:
            txt = txt.replace(dn, ' ')
    name_norm = re.sub(r'\s+', ' ', ename_full)
    for ar, k in AR_NAMES:
        if k == ck:
            continue
        # لو اسم المحصول التاني جزء من اسم المدخل نفسه، مش دليل على محصول تاني
        if ar in name_norm:
            continue
        if re.search(r'(?<![\u0621-\u064A])' + re.escape(ar) + r'(?![\u0621-\u064A])', txt):
            reasons.append('الكريدت/الكابشن بيذكر: ' + ar)
    if reasons:
        rows.append({'crop_key': ck, 'crop': crop_ar, 'entry_id': eid, 'entry': ename,
                     'image': img, 'reason': ' | '.join(dict.fromkeys(reasons))})
        flags['%s|%s' % (ck, eid)] = ' | '.join(dict.fromkeys(reasons))

rows.sort(key=lambda r: (r['crop'], r['entry']))
with io.open('/downloads/cross-crop-audit.csv', 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.DictWriter(f, fieldnames=['crop_key', 'crop', 'entry_id', 'entry', 'image', 'reason'])
    w.writeheader()
    for r in rows:
        w.writerow(r)
json.dump(flags, io.open('data/hidden-crosscrop.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)

print('entries audited:', len(shown))
print('flagged:', len(rows), '| unique entries flagged:', len(flags))
by = defaultdict(int)
for r in rows:
    by[r['crop']] += 1
print('top crops:', sorted(by.items(), key=lambda x: -x[1])[:10])
