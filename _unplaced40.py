import glob, json, re, unicodedata

f = glob.glob('/tmp/p40/**/mapping*.json', recursive=True)
j = json.load(open(f[0], encoding='utf-8'))
items = j['items'] if isinstance(j, dict) else j
cc = json.load(open('/downloads/hv2/data/crop-content.json', encoding='utf-8'))


def norm(s):
    s = unicodedata.normalize('NFKD', s or '')
    s = re.sub(r'[\u064B-\u0652\u0640]', '', s)
    for a, b in (('أ', 'ا'), ('إ', 'ا'), ('آ', 'ا'), ('ى', 'ي'), ('ة', 'ه')):
        s = s.replace(a, b)
    s = re.sub(r'[^\w\u0600-\u06FF ]', ' ', s)
    return re.sub(r'\s+', ' ', s).strip()


missing = []
for it in items:
    ck = it.get('crop')
    rel = it.get('file')
    found = False
    for e in cc[ck]['entries']:
        vals = [(e.get(k) or '').split('?')[0] for k in ['img'] + ['img%d' % i for i in range(2, 9)]]
        if rel in vals:
            found = True
            break
    if not found:
        missing.append((ck, it.get('id') or it.get('name_ar'), rel))
print('not placed:', len(missing))
for m in missing:
    print('  %-10s %-34s %s' % (m[0], m[1], m[2]))
