import io, json, re

CYP = 'Cyperus rotundus'
FAM = 'Cyperaceae'

# ---------- 1) weeds-species.json ----------
p = 'data/weeds-species.json'
s = io.open(p, encoding='utf-8').read()
d = json.loads(s)
n = 0
for x in d.get('species', []):
    if str(x.get('latin') or '').strip() == CYP and x.get('cat') == 'نجيلية':
        x['cat'] = 'سعدية'
        x['family'] = FAM
        x['family_note'] = 'عائلة السعدية Cyperaceae — مش من النجيليات Poaceae'
        n += 1
json.dump(d, io.open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('weeds-species fixed:', n)

# ---------- 2) crop-weeds.json ----------
p = 'data/crop-weeds.json'
d = json.load(io.open(p, encoding='utf-8'))
m = 0
for crop, cv in d.items():
    if not isinstance(cv, dict):
        continue
    for x in (cv.get('species') or []):
        if isinstance(x, dict) and str(x.get('latin') or '').strip() == CYP and x.get('cat') == 'نجيلية':
            x['cat'] = 'سعدية'
            x['family'] = FAM
            m += 1
json.dump(d, io.open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('crop-weeds fixed:', m)

# ---------- 3) weed-nutsedge.html (static page) ----------
p = 'weed-nutsedge.html'
s = io.open(p, encoding='utf-8').read()
before = s
s = s.replace('Purple nutsedge · نجيلية ·', 'Purple nutsedge · سعدية (Cyperaceae) ·', 1)
s = s.replace('<td data-l="التصنيف">نجيلية</td>', '<td data-l="التصنيف">سعدية (Cyperaceae)</td>', 1)
io.open(p, 'w', encoding='utf-8').write(s)
print('nutsedge page changed:', before != s)

# ---------- 4) أي ملف تاني فيه تصنيف للسعد ----------
import glob
for f in glob.glob('data/*.json'):
    if f in ('data/weeds-species.json', 'data/crop-weeds.json'):
        continue
    t = io.open(f, encoding='utf-8').read()
    if CYP in t and 'نجيلية' in t:
        print('check:', f, '| occurrences of Cyperus:', t.count(CYP))
