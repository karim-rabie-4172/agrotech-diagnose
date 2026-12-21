import re, json, unicodedata

def norm(t):
    t = re.sub(r'<[^>]+>', '', t)
    t = unicodedata.normalize('NFKC', t)
    t = re.sub(r'[\u064B-\u0652\u0640]', '', t)   # تشكيل وتطويل
    t = t.replace('أ', 'ا').replace('إ', 'ا').replace('آ', 'ا').replace('ى', 'ي').replace('ة', 'ه')
    t = re.sub(r'[\s\u200f\u200e]+', '', t)
    return t

s = open('amrad-index.html', encoding='utf-8').read()
blocks = re.split(r'<section class="crop"', s)[1:]
per = {}
for b in blocks:
    m = re.search(r'<h2[^>]*>(.*?)</h2>', b, re.S)
    if not m:
        continue
    raw = m.group(1)
    name = re.sub(r'<[^>]+>', '', raw)
    name = re.sub(r'[\u0660-\u0669\d]+', '', name).strip()
    n = len(re.findall(r'<li', b))
    per[norm(name)] = (name, n)

print('crops in index:', len(per), '| total entries:', sum(v[1] for v in per.values()))

crops = json.load(open('data/crops.json', encoding='utf-8'))
cc = json.load(open('data/crop-content.json', encoding='utf-8'))

out = []
miss = []
for c in crops:
    key = c['key']
    nm = c.get('name', '')
    hit = per.get(norm(nm))
    if not hit:
        # جرّب اسم المحتوى
        alt = cc.get(key, {}).get('name_ar', '')
        hit = per.get(norm(alt)) if alt else None
    if hit:
        out.append((key, nm, hit[1]))
    else:
        out.append((key, nm, 0))
        miss.append((key, nm))

print('matched:', sum(1 for k, n, v in out if v > 0), '| zero:', [m for m in miss])
print('sum over crops list:', sum(v for _, _, v in out))
json.dump(out, open('_disease_counts.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('sample:', out[:6])
