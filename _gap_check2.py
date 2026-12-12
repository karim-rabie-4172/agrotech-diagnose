import json, io, re
from collections import defaultdict


def norm(s):
    s = str(s or '')
    s = re.sub(r'[\u064B-\u0652\u0670\u0640]', '', s)
    s = re.sub(r'[أإآٱ]', 'ا', s)
    s = s.replace('ة', 'ه').replace('ى', 'ي').replace('ؤ', 'و').replace('ئ', 'ي')
    s = re.sub(r'[^\w\u0600-\u06FF ]', ' ', s)
    return re.sub(r'\s+', ' ', s).strip()


# crop name normalisation: book says "البطيخ", site says "البطيخ والشمام"
ALIAS = {'البطيخ': 'البطيخ والشمام', 'الكنتالوب': 'البطيخ والشمام', 'الشهد': 'البطيخ والشمام',
         'الذره الشاميه': 'الذره الشاميه', 'الذره': 'الذره الشاميه'}

d = json.load(io.open('data/crop-content.json', encoding='utf-8'))
ent = {}
for k, cv in d.items():
    if not isinstance(cv, dict):
        continue
    nm = norm(cv.get('name_ar') or k)
    ent[nm] = [norm(e.get('name_ar') or '') for e in (cv.get('entries') or [])]

r = json.load(io.open('data/rates-parsed.json', encoding='utf-8'))
book = defaultdict(set)
for row in r:
    c = norm(row.get('crop'))
    book[ALIAS.get(c, c)].add(norm(row.get('pest')))

tot = miss = 0
gaps = defaultdict(list)
for crop, pests in book.items():
    names = ent.get(crop) or []
    for p in pests:
        if not p or len(p) < 4:
            continue
        tot += 1
        toks = [t for t in p.split() if len(t) >= 4]
        if not toks:
            continue
        # an entry covers the pest when it contains the pest's distinctive head word
        head = max(toks, key=len)
        if any(head in n for n in names):
            continue
        miss += 1
        gaps[crop].append(p)
print('book crop-pest combos (with a distinctive word):', tot, '| no entry on that crop:', miss)
g = sorted(gaps.items(), key=lambda x: -len(x[1]))
for crop, ps in g[:10]:
    print('%-24s %2d | %s' % (crop, len(ps), ' / '.join(ps[:6])))
