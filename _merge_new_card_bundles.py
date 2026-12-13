#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""دمج حزم الكروت الجديدة (قمح/قصب/جزر/بصل/باقي المحاصيل) في بيانات الموقع وصفحات المحاصيل.
الصور مش بتتحط هنا — حقوقها مش موضّحة. النص بس."""
import glob, io, json, os, re, sys

ROOT = '/tmp/agro'
APPLY = '--apply' in sys.argv

BUNDLES = {
    'onion':     ('/tmp/nc/كروت_البصل-3d6f4c03/**/*.html', 'البصل'),
    'carrot':    ('/tmp/nc/كروت_الجزر-16b44924/**/*.html', 'الجزر'),
    'wheat':     ('/tmp/nc/كروت_القمح-7be992be/**/*.html', 'القمح'),
    'sugarcane': ('/tmp/nc/كروت_قصب_السكر-0591b41b/**/*.html', 'قصب السكر'),
    None:        ('/tmp/nc/كروت_باقي_المحاصيل-f1e49fe5/**/*.html', None),
}
CROP2KEY = {'البصل': 'onion', 'الجزر': 'carrot', 'القمح': 'wheat', 'قصب السكر': 'sugarcane',
            'الحمص': 'chickpea', 'الفول السوداني': 'peanut', 'الطماطم': 'tomato', 'القطن': 'cotton'}


def clean(s):
    s = re.sub(r'<[^>]+>', '', s or '')
    return re.sub(r'\s+', ' ', s).strip()


def parse_file(path, fixed_crop):
    h = io.open(path, encoding='utf-8').read()
    body = h.split('</style>')[-1]
    chunks = re.split(r'(<h2 class="crop">[^<]*</h2>|<div class="card">)', body)
    crop = fixed_crop
    out = []
    i = 1
    while i < len(chunks):
        marker, seg = chunks[i], chunks[i + 1] if i + 1 < len(chunks) else ''
        i += 2
        if marker.startswith('<h2 class="crop">'):
            crop = clean(marker)
            continue
        def grab(lbl):
            m = re.search(r'<span class="lbl">%s:?\s*</span>(.*?)</p>' % lbl, seg, re.S)
            return clean(m.group(1)) if m else ''
        nm = re.search(r'<h[23]>(.*?)</h[23]>', seg, re.S)
        en = re.search(r'<p class="en">(.*?)</p>', seg, re.S)
        out.append({
            'crop': crop,
            'name': re.sub(r'^\d+\.\s*', '', clean(nm.group(1))) if nm else '',
            'en': clean(en.group(1)) if en else '',
            'symptoms': grab('الأعراض'), 'control': grab('المكافحة'), 'actives_text': grab('المواد الفعالة'),
            'imgs': re.findall(r'<img src="([^"]+)"', seg),
        })
    return out


def section_of(card):
    blob = (card['name'] + ' ' + card['en'] + ' ' + card['symptoms'][:200])
    if 'فيروس' in blob or 'virus' in blob.lower() or 'فيتوبلازما' in blob:
        return 'viral', 'مرض فيروسي'
    if 'نيماتودا' in blob or 'nematode' in blob.lower():
        return 'nematode', 'نيماتودا'
    if 'بكتير' in blob or 'bacterial' in blob.lower():
        return 'bacterial', 'مرض بكتيري'
    return 'fungal', 'مرض فطري'


d = json.load(io.open(f'{ROOT}/data/amrad.json', encoding='utf-8'))
existing = {(c['crop'], c['name']) for s in d['sections'] for c in s['cards']}

new_cards = []
for key, (pat, crop) in BUNDLES.items():
    files = glob.glob(pat, recursive=True)
    for f in files:
        for c in parse_file(f, crop):
            if not c['name'] or not c['crop']:
                print('SKIP (no name/crop)', f.split('/')[-1], c['en'][:40]); continue
            if (c['crop'], c['name']) in existing:
                print('SKIP (exists)', c['crop'], c['name']); continue
            new_cards.append(c)

print('cards to add:', len(new_cards))
for c in new_cards:
    sec, kind = section_of(c)
    print(f"  {c['crop']:14s} {c['name'][:38]:38s} {sec:10s} imgs={len(c['imgs'])} act={'Y' if c['actives_text'] and 'لا ت' not in c['actives_text'] else 'n'}")
json.dump(new_cards, io.open('/tmp/newcards.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
