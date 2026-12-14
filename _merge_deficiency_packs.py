# -*- coding: utf-8 -*-
"""دمج باكدجات نقص العناصر: نقل الصور مع الـJSON، تحديث الكروت الموجودة، وإضافة الجديدة."""
import io, json, os, glob, shutil, collections
from PIL import Image

ROOT = os.path.dirname(os.path.abspath(__file__))
PACKS = ['/tmp/df-rest1/pack-def-rest1', '/tmp/df-rest2/pack-def-rest2', '/tmp/df-rest3/pack-def-rest3', '/tmp/df-updates-all/pack-def-upd']

data = json.load(io.open(os.path.join(ROOT, 'data', 'amrad.json'), encoding='utf-8'))
sec = [s for s in data['sections'] if 'نقص' in (s.get('title') or '')][0]
bykey = {(c['crop'], c['name']): c for c in sec['cards']}

installed = 0
upd = 0
newcards = []
missing_files = []

for pack in PACKS:
    for jp in sorted(glob.glob(os.path.join(pack, '**', 'data-deficiency-*.json'), recursive=True)):
        sub = os.path.dirname(jp)
        j = json.load(io.open(jp, encoding='utf-8'))
        cards = j['cards'] if isinstance(j, dict) else j
        for jc in cards:
            crop = jc.get('crop') or j.get('crop')
            if not crop:
                continue
            ims = []
            for ip in (jc.get('images') or []):
                src = os.path.join(sub, ip)
                dst = os.path.join(ROOT, ip)
                if os.path.exists(src):
                    im = Image.open(src)
                    w, h = im.size
                    os.makedirs(os.path.dirname(dst), exist_ok=True)
                    if w > 800:
                        im.convert('RGB').resize((800, int(h * 800 / w)), Image.LANCZOS).save(dst, 'WEBP', quality=75, method=6)
                    elif not dst.lower().endswith('.webp') or True:
                        shutil.copy(src, dst)
                    installed += 1
                    ims.append(ip)
                elif os.path.exists(dst):
                    ims.append(ip)
                else:
                    missing_files.append((jc['name'], ip))
            src_txt = (jc.get('img_src') or '').replace('صورة: المصدر:', 'صورة:').replace('المصدر: المصدر:', 'المصدر:').strip()
            key = (crop, jc['name'])
            c = bykey.get(key)
            if c:
                changed = False
                if ims and set(ims) != set(c.get('images') or []):
                    c['images'] = ims; changed = True
                if src_txt and src_txt != (c.get('img_src') or ''):
                    c['img_src'] = src_txt; changed = True
                for f in ('fruit', 'diff', 'materials', 'note', 'control', 'symptoms', 'en'):
                    if jc.get(f) and not c.get(f):
                        c[f] = jc[f]; changed = True
                if changed:
                    upd += 1
            else:
                c = {'name': jc['name'], 'crop': crop, 'sec': 'deficiency', 'kind': jc.get('kind') or 'نقص عنصري',
                     'en': jc.get('en', ''), 'symptoms': jc.get('symptoms', ''), 'fruit': jc.get('fruit', ''),
                     'diff': jc.get('diff', ''), 'lead': jc.get('lead', ''), 'control': jc.get('control', ''),
                     'materials': jc.get('materials') or [], 'actives': jc.get('actives') or [],
                     'note': jc.get('note', ''), 'images': ims, 'img_src': src_txt,
                     'source': jc.get('source', '')}
                sec['cards'].append(c)
                bykey[key] = c
                newcards.append(c)

json.dump(data, io.open(os.path.join(ROOT, 'data', 'amrad.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
json.dump(newcards, io.open('/tmp/newcards.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('images installed', installed, '| cards updated', upd, '| new cards', len(newcards))
print('def section now', len(sec['cards']), 'crops', len({c['crop'] for c in sec['cards']}))
cnt = collections.Counter(c['crop'] for c in newcards)
print('new by crop', dict(cnt))
if missing_files:
    print('missing files', len(missing_files), missing_files[:5])
