import json, os, subprocess

ROOT = '/downloads/hv2'
os.chdir(ROOT)
cc = json.load(open('data/crop-content.json', encoding='utf-8'))
crops = json.load(open('data/crops.json', encoding='utf-8'))
crops = crops['crops'] if isinstance(crops, dict) and 'crops' in crops else crops
name = {c['key']: c.get('name') for c in crops}
keys = sorted(name, key=len, reverse=True)
SLOTS = ['img'] + ['img%d' % i for i in range(2, 9)]

TARGETS = {
    ('الباذنجان', 'verticillium_wilt'),
    ('البسلة', 'البياض-الدقيقي'),
    ('البطاطا', 'اعفان-الجذور'),
    ('الثوم', 'البياض-الزغبي'),
    ('الفاصوليا', 'تبقع-الاوراق'),
    ('البرقوق', 'العفن-البني'),
    ('الأفوكادو', 'الحشرات-القشرية'),
    ('الفول السوداني', 'اعفان-الثمار'),
    ('العنب', 'الحجنه'),
    ('التفاح', 'dust_mite'),
    ('الكمثرى', 'dust_mite'),
    ('نخيل السايكس', 'اكاروس-غبار'),
    ('فاكهة محدودة الانتشار', 'عفن-الجذور'),
}


def prefix_of(bn):
    stem = os.path.splitext(bn)[0]
    for k in keys:
        if stem.startswith(k + '-'):
            return k
    return None


cleared = []
files = set()
for k, v in cc.items():
    if not isinstance(v, dict):
        continue
    for e in v.get('entries') or []:
        pair = (name.get(k, k), e.get('id'))
        if pair not in TARGETS:
            continue
        for s in SLOTS:
            p = (e.get(s) or '').split('?')[0]
            if not p:
                continue
            pre = prefix_of(os.path.basename(p))
            if pre and pre != k:
                e[s] = None
                e[s + '_source'] = None
                cleared.append((pair[0], pair[1], s, os.path.basename(p)))
                files.add(p)

json.dump(cc, open('data/crop-content.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('cleared slots:', len(cleared))
for c in cleared:
    print('  ', c[0], '|', c[1], c[2], '|', c[3])

# المراجع الباقية
refs = set()
for k, v in cc.items():
    if not isinstance(v, dict):
        continue
    for e in v.get('entries') or []:
        for s in SLOTS:
            p = (e.get(s) or '').split('?')[0]
            if p:
                refs.add(os.path.normpath(p))
for f in os.listdir('data/amrad'):
    if not f.endswith('.json'):
        continue
    try:
        cards = json.load(open('data/amrad/' + f, encoding='utf-8'))
    except Exception:
        continue
    if not isinstance(cards, list):
        continue
    for c in cards:
        if isinstance(c, dict):
            for im in (c.get('images') or []):
                refs.add(os.path.normpath(im.split('?')[0]))
for f in os.listdir('data/library-diseases') if os.path.isdir('data/library-diseases') else []:
    if not f.endswith('.json'):
        continue
    d = json.load(open('data/library-diseases/' + f, encoding='utf-8'))
    for it in d.get('d', []):
        p = (it.get('img') or '').split('?')[0]
        if p:
            refs.add(os.path.normpath(p))

deleted = []
for p in sorted(files):
    if os.path.normpath(p) in refs:
        print('KEEP (لسه مستخدم في مكان تاني):', p)
        continue
    if os.path.exists(p):
        os.remove(p)
        deleted.append(p)
print('deleted files:', len(deleted))
for d in deleted:
    print('  -', os.path.basename(d))
