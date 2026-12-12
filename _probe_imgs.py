import json, io, re, unicodedata

# 1) فحص كل الصفحات: 200 + وجود محتوى
pages = [p.strip() for p in io.open('/tmp/groups_pages.txt', encoding='utf-8').read().split('\n') if p.strip()]
io.open('/tmp/groups_urls.txt', 'w').write('\n'.join(
    'https://karim-rabie-4172.github.io/agrotech-diagnose/' + p for p in pages))
print('pages to check:', len(pages))


def norm(s):
    s = unicodedata.normalize('NFKC', str(s or ''))
    s = re.sub(r'[إأآا]', 'ا', s).replace('ى', 'ي').replace('ة', 'ه')
    s = re.sub(r'[^\w\s]', ' ', s)
    return re.sub(r'\s+', ' ', s).strip()


# 2) جدوى مطابقة صور الموقع الموجودة مع أهداف المجاميع
LIB = json.load(io.open('data/library.json', encoding='utf-8'))
items = LIB if isinstance(LIB, list) else (LIB.get('entries') or LIB.get('items') or [])
print('library entries:', len(items))
sample = items[0] if items else {}
print('library keys:', list(sample)[:25])

byname = {}
for it in items:
    nm = norm(it.get('name_ar') or it.get('name') or '')
    img = it.get('img') or it.get('image') or ''
    if nm and img:
        byname.setdefault(nm, []).append(it)

tot = hit = 0
examples = []
for s, f in (('HRAC', 'data/groups-hrac.json'), ('FRAC', 'data/groups-frac.json'), ('IRAC', 'data/groups-irac.json')):
    d = json.load(io.open(f, encoding='utf-8'))
    for g in d['groups']:
        if g.get('images'):
            continue
        tot += 1
        tg = (g.get('targets') or {}).get('names_ar') or []
        for t in tg:
            if norm(t) in byname:
                hit += 1
                if len(examples) < 8:
                    examples.append((s, g['code'], t, byname[norm(t)][0].get('img'), byname[norm(t)][0].get('img_source')))
                break
print('groups without images:', tot, '| exact name matches in library:', hit)
for e in examples:
    print('  ', e)
