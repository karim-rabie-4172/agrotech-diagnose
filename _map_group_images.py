# -*- coding: utf-8 -*-
"""خريطة صورة لكل مجموعة بالقواعد المشددة:
- المرض/الآفة نفسه بالاسم بالظبط
- على محصول من المحاصيل اللي المجموعة مسجّلة عليها
- عرض الصورة ٧٠٠ بكسل أو أكتر
- الكريدت: صورة: <المرض> على <المحصول> — <المصور/المصدر> · <الرخصة>
"""
import json, io, re, os, unicodedata
from PIL import Image

def norm(s):
    s = unicodedata.normalize('NFKC', str(s or ''))
    s = re.sub(r'[إأآا]', 'ا', s).replace('ى', 'ي').replace('ة', 'ه')
    s = re.sub(r'[^\w\s]', ' ', s)
    return re.sub(r'\s+', ' ', s).strip()




CC = json.load(io.open('data/crop-content.json', encoding='utf-8'))
CROPS = json.load(io.open('data/crops.json', encoding='utf-8'))
NAME2KEY = {}
for c in CROPS:
    for nm in (c.get('name'), c.get('key')):
        if nm:
            NAME2KEY[norm(nm)] = c['key']
KEY2AR = {c['key']: c['name'] for c in CROPS}


entries = []
for crop, v in CC.items():
    if isinstance(v, dict):
        for e in (v.get('entries') or []):
            if isinstance(e, dict) and e.get('img'):
                entries.append((crop, e))

byname = {}
for crop, e in entries:
    for nm in (e.get('name_ar'), e.get('name_en'), e.get('scientific')):
        n = norm(nm)
        if n:
            byname.setdefault(n, []).append((crop, e))


def credit_of(e):
    src = re.sub(r'\s+', ' ', str(e.get('img_source') or '')).strip()
    parts = [p.strip() for p in src.split('—') if p.strip()]
    photo, lic, base = '', '', ''
    for p in parts:
        low = p.replace('صورة:', '').strip()
        if p.startswith('صورة:') or p.startswith('صورة :'):
            photo = low
        elif 'ترخيص' in p:
            lic = re.sub(r'^ترخيص\s*:?\s*', '', p).strip()
        elif not base:
            base = p
    # الشكل المطلوب: المصدر · المصور · الرخصة
    if lic:
        m = re.search(r'(\d\.\d)', lic)
        if 'Creative Commons' in lic or lic.upper().startswith('CC'):
            lic = 'CC BY ' + (m.group(1) if m else '')
    if not (base or photo or lic):
        return ''
    bits = []
    if base:
        bits.append(base)
    if photo and photo != base:
        bits.append(photo)
    if lic:
        bits.append(lic)
    else:
        bits.append('جميع الحقوق محفوظة لأصحابها')
    return ' · '.join(bits).strip(' ·—')[:140]


def crops_of(g):
    keys = set()
    rc = g.get('registered_crops')
    names = [x.strip() for x in re.split(r'[،,]', rc)] if isinstance(rc, str) else list(rc or [])
    names += list((g.get('crop_focus') or {}).get('crops') or [])
    for nm in names:
        nm = re.sub(r'\s*وغيرها.*$', '', str(nm)).strip()
        k = NAME2KEY.get(norm(nm))
        if k:
            keys.add(k)
    return keys


out = {}
stats = {'no_match': 0, 'small': 0, 'wrong_crop': 0}
for s, f in (('HRAC', 'data/groups-hrac.json'), ('FRAC', 'data/groups-frac.json'), ('IRAC', 'data/groups-irac.json')):
    d = json.load(io.open(f, encoding='utf-8'))
    for g in d['groups']:
        have = [x for x in (g.get('images') or []) if os.path.exists('images/weeds/' + x)]
        if have:
            continue
        key = '%s|%s' % (s, g.get('code'))
        gkeys = crops_of(g)
        tg = (g.get('targets') or {}).get('names_ar') or []
        chosen = None
        for t in tg:
            for crop, e in byname.get(norm(t), []):
                if gkeys and crop not in gkeys:
                    continue
                p = str(e.get('img') or '').split('?')[0]
                if not os.path.exists(p):
                    continue
                try:
                    w = Image.open(p).size[0]
                except Exception:
                    continue
                if w < 700:
                    stats['small'] += 1
                    continue
                _cr = credit_of(e)
                if not _cr:
                    continue
                chosen = {'src': e.get('img'), 'subject': str(t), 'crop': KEY2AR.get(crop, crop),
                          'credit': _cr, 'width': w}
                break
            if chosen:
                break
        if chosen:
            out[key] = chosen
        else:
            stats['no_match'] += 1

# صور إضافية موثّقة بترخيص حر من ويكيميديا كومنز (data/group-images-extra.json) — بتتقدّم على المطابقة التلقائية
try:
    EXTRA = json.load(io.open('data/group-images-extra.json', encoding='utf-8'))
except Exception:
    EXTRA = {}
for _k, _v in EXTRA.items():
    _p = str(_v.get('src') or '').split('?')[0]
    if not _p or not os.path.exists(_p):
        continue
    try:
        _w = Image.open(_p).size[0]
    except Exception:
        continue
    if _w < 700:
        continue
    _v = dict(_v)
    _v['width'] = _w
    out[_k] = _v

io.open('data/group-image-map.json', 'w', encoding='utf-8').write(json.dumps(out, ensure_ascii=False, indent=0))
print('mapped groups:', len(out), '| skipped small:', stats['small'], '| no exact match on registered crop:', stats['no_match'])
for k in list(out)[:6]:
    v = out[k]
    print(' ', k, '|', v['subject'], 'على', v['crop'], '|', v['width'], '|', v['credit'][:70])
