#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""بحث صور مرخّصة على ويكيميديا كومنز لكروت الأمراض اللي من غير صورة."""
import io, json, os, re, sys, time, urllib.parse, urllib.request

ROOT = '/tmp/agro'
OUT = '/tmp/cand3'
os.makedirs(OUT, exist_ok=True)
UA = {'User-Agent': 'AgroTechSite/1.0 (image sourcing for a plant-disease reference site)'}
OK_LIC = ('cc0', 'public domain', 'cc by', 'cc-by', 'pd')

CROP_EN = {'الخس': 'lettuce', 'البروكلي': 'broccoli', 'القرنبيط': 'cauliflower', 'الكوسة': 'zucchini',
           'القرع العسلي': 'pumpkin', 'الكنتالوب': 'cantaloupe', 'الكرنب': 'cabbage', 'اللفت': 'turnip',
           'كوسة اللب': 'bottle gourd', 'البطيخ والشمام': 'watermelon', 'الفول السوداني': 'peanut',
           'الجوافة': 'guava', 'البرسيم': 'berseem clover', 'الشعير': 'barley', 'السمسم': 'sesame',
           'فول الصويا': 'soybean', 'البرقوق': 'plum', 'البسلة': 'pea', 'الفاصوليا': 'bean',
           'الشمام': 'melon', 'الذرة': 'maize', 'البامية': 'okra', 'الفراولة': 'strawberry'}


def api(params):
    url = 'https://commons.wikimedia.org/w/api.php?' + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers=UA)
    return json.load(urllib.request.urlopen(req, timeout=25))


def search(term, limit=6):
    d = api({'action': 'query', 'format': 'json', 'generator': 'search',
             'gsrsearch': 'filetype:bitmap ' + term, 'gsrlimit': limit, 'gsrnamespace': 6,
             'prop': 'imageinfo', 'iiprop': 'url|extmetadata|size', 'iiurlwidth': 900})
    pages = (d.get('query') or {}).get('pages') or {}
    out = []
    for p in pages.values():
        ii = (p.get('imageinfo') or [{}])[0]
        em = ii.get('extmetadata') or {}
        lic = (em.get('LicenseShortName') or {}).get('value', '')
        if not any(k in lic.lower() for k in OK_LIC):
            continue
        if any(k in lic.lower() for k in ('nc', 'nd')):
            continue
        w = ii.get('width') or 0
        if w < 500:
            continue
        out.append({'title': p.get('title'), 'lic': lic,
                    'artist': re.sub('<[^>]+>', '', (em.get('Artist') or {}).get('value', '')).strip(),
                    'url': ii.get('thumburl') or ii.get('url'),
                    'page': ii.get('descriptionurl'),
                    'desc': re.sub('<[^>]+>', '', (em.get('ImageDescription') or {}).get('value', ''))[:200],
                    'w': w, 'h': ii.get('height')})
    return out


def main():
    d = json.load(io.open(f'{ROOT}/data/amrad.json', encoding='utf-8'))
    cards = [(s, c) for s in d['sections'] for c in s['cards']]
    targets = [c for _, c in cards if not c.get('images') and c['crop'] in CROP_EN]
    print('target cards', len(targets))
    lim = int(sys.argv[1]) if len(sys.argv) > 1 else 20
    res = []
    latin = re.compile(r'^[\x00-\x7F\s\-/().,&]+$')
    targets = [c for c in targets if latin.match((c.get('en') or '').strip())]
    print('latin-en targets', len(targets))
    for c in targets[:lim]:
        time.sleep(2.5)
        q = f"{c.get('en')} {CROP_EN[c['crop']]}"
        try:
            hits = search(q)
        except Exception as e:
            print('ERR', q, e); continue
        print(f"{c['crop']} | {c['name'][:34]:34s} | {q[:44]:44s} | {len(hits)} hits")
        for h in hits[:3]:
            h['crop'] = c['crop']; h['card'] = c['name']
            res.append(h)
    json.dump(res, io.open('/tmp/cand3/hits.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('candidates', len(res))


if __name__ == '__main__':
    main()
