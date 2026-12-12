# -*- coding: utf-8 -*-
"""خريطة صورة لكل مجموعة: من صور الموقع الموجودة، بمطابقة تامة لاسم المرض/الآفة في أهداف المجموعة."""
import json, io, re, os, unicodedata

CC = json.load(io.open('data/crop-content.json', encoding='utf-8'))
CROPS = json.load(io.open('data/crops.json', encoding='utf-8'))
KEY2AR = {c['key']: c['name'] for c in CROPS}

entries = []
for crop, v in CC.items():
    if isinstance(v, dict):
        for e in (v.get('entries') or []):
            if isinstance(e, dict) and e.get('img'):
                entries.append((crop, e))


def norm(s):
    s = unicodedata.normalize('NFKC', str(s or ''))
    s = re.sub(r'[إأآا]', 'ا', s).replace('ى', 'ي').replace('ة', 'ه')
    s = re.sub(r'[^\w\s]', ' ', s)
    return re.sub(r'\s+', ' ', s).strip()


byname = {}
for crop, e in entries:
    for nm in (e.get('name_ar'), e.get('name_en'), e.get('scientific')):
        n = norm(nm)
        if n:
            byname.setdefault(n, []).append((crop, e))

out = {}
for s, f in (('HRAC', 'data/groups-hrac.json'), ('FRAC', 'data/groups-frac.json'), ('IRAC', 'data/groups-irac.json')):
    d = json.load(io.open(f, encoding='utf-8'))
    for g in d['groups']:
        have = [x for x in (g.get('images') or []) if os.path.exists('images/weeds/' + x)]
        if have:
            continue
        key = '%s|%s' % (s, g.get('code'))
        for t in ((g.get('targets') or {}).get('names_ar') or []):
            m = byname.get(norm(t))
            if not m:
                continue
            crop, e = m[0]
            p = str(e.get('img') or '').split('?')[0]
            if not os.path.exists(p):
                continue
            src = re.sub(r'\s+', ' ', str(e.get('img_source') or '')).strip()
            out[key] = {'src': e.get('img'), 'subject': '%s على %s' % (t, KEY2AR.get(crop, crop)),
                        'credit': src[:220], 'crop': crop, 'entry': e.get('id') or ''}
            break

io.open('data/group-image-map.json', 'w', encoding='utf-8').write(json.dumps(out, ensure_ascii=False, indent=0))
print('mapped groups:', len(out))
for k in list(out)[:5]:
    print(' ', k, out[k]['src'], '|', out[k]['subject'])
