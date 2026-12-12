import json, io, re
from collections import defaultdict


def norm(s):
    s = str(s or '')
    s = re.sub(r'[\u064B-\u0652\u0670\u0640]', '', s)
    s = re.sub(r'[أإآٱ]', 'ا', s)
    s = s.replace('ة', 'ه').replace('ى', 'ي').replace('ؤ', 'و').replace('ئ', 'ي')
    s = re.sub(r'[^\w\u0600-\u06FF ]', ' ', s)
    return re.sub(r'\s+', ' ', s).strip()


STOP = ('المرض', 'الاصابه', 'الاصابة', 'علي', 'في', 'من', 'و', 'او')


def toks(s):
    return [t for t in norm(s).split() if len(t) > 2 and t not in STOP]


d = json.load(io.open('data/crop-content.json', encoding='utf-8'))
ent = defaultdict(list)
for k, cv in d.items():
    if isinstance(cv, dict):
        nm = cv.get('name_ar') or k
        for e in (cv.get('entries') or []):
            ent[norm(nm)].append(norm(e.get('name_ar') or ''))

r = json.load(io.open('data/rates-parsed.json', encoding='utf-8'))
book = defaultdict(set)
for row in r:
    book[norm(row.get('crop'))].add(norm(row.get('pest')))

tot_p = cov = 0
gaps = defaultdict(list)
for crop, pests in book.items():
    names = ent.get(crop) or []
    for p in pests:
        if not p:
            continue
        tot_p += 1
        pt = toks(p)
        hit = False
        for n in names:
            nt = toks(n)
            if not nt or not pt:
                continue
            if p in n or n in p or len(set(pt) & set(nt)) >= max(1, min(2, len(pt))):
                hit = True
                break
        if hit:
            cov += 1
        else:
            gaps[crop].append(p)

print('book pests total', tot_p, '| matched to an entry', cov, '| %.0f%%' % (100.0 * cov / tot_p))
g = sorted(gaps.items(), key=lambda x: -len(x[1]))
print('crops with unmatched pests:', len(g), 'of', len(book))
for crop, ps in g[:14]:
    print('%-22s %2d | %s' % (crop, len(ps), ' / '.join(ps[:9])))
