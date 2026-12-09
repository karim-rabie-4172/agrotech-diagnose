import re, json, os

BASE = '/downloads/agrotech-repo/'

def load(p):
    return json.load(open(BASE + p, encoding='utf-8'))

AR_DIAC = re.compile(r'[\u0610-\u061a\u064b-\u065f\u0670\u06d6-\u06ed]')

def norm(s):
    if not s:
        return ''
    s = AR_DIAC.sub('', s)
    s = s.replace('أ', 'ا').replace('إ', 'ا').replace('آ', 'ا')
    s = s.replace('ى', 'ي').replace('ة', 'ه').replace('ؤ', 'و').replace('ئ', 'ي')
    s = re.sub(r'[\(\)\[\]«»"\'’\u060c,،.\-–—/]', ' ', s)
    s = re.sub(r'\s+', ' ', s).strip()
    if s.startswith('ال') and len(s) > 4:
        s = s[2:]
    return s

def canon(name, crop):
    """strip the crop suffix / leading parenthetical so the same pest matches across sources"""
    s = (name or '').strip()
    s = re.sub(r'^\([^)]*\)\s*', '', s)
    if crop:
        s = re.sub(r'\s*في\s+' + re.escape(crop) + r'\s*$', '', s)
    s = re.sub(r'\s*في\s+[^ ]+(\s+[^ ]+)?\s*$', '', s) if s.count(' في ') else s
    return s.strip()

rx = load('data/rx.json')['crops']
actives_ar = load('data/actives-ar.json')
sym = load('data/symptom-index.json')

page = open('/tmp/old_di.html', encoding='utf-8').read()
blocks = re.findall(r'<h2>([^<]+) \((\d+)\)</h2><div class="crop-grid">(.*?)</div>', page, re.S)

disease_links = {}
for name, cnt, inner in blocks:
    items = re.findall(r'<a class="crop-chip" href="([^"]+)">([^<]+)</a>', inner)
    disease_links[name] = [(t.strip(), href) for href, t in items]

kind_by_name, actives_by_name, desc_by_name = {}, {}, {}
for key, groups in sym.get('byCrop', {}).items():
    for gname, entries in groups.items():
        if not isinstance(entries, list):
            continue
        for e in entries:
            nm = (e.get('name') or '').strip()
            if not nm:
                continue
            n = norm(nm)
            if e.get('kind'):
                kind_by_name.setdefault(n, e['kind'])
            if e.get('actives'):
                actives_by_name.setdefault(n, e['actives'])
            if e.get('desc'):
                desc_by_name.setdefault(n, e['desc'])

JUNK = re.compile(r'—|\(ص\s*\d+\)|^معاملة|^الإجذار$')

def is_junk(name):
    n = (name or '').strip()
    if not n or JUNK.search(n):
        return True
    if re.match(r'^[\u0621-\u064A]\s*$', n):
        return True
    return False

def classify(name):
    n = name
    if re.search(r'نيماتود|نماتود', n):
        return 'نيماتودي'
    if re.search(r'اكاروس|أكاروس|حلم|عنكبوت|مبطح', n):
        return 'أكاروسي'
    if re.search(r'فيروس', n):
        return 'فيروسي'
    if re.search(r'بكتير|بكتريا', n):
        return 'بكتيري'
    if re.search(r'دود|حشر|ذباب|المن|تربس|حفار|سوسة|دقيق|فراش|خنفس|نطاط|جاسد|صرصور|نمل|بعوض|قوقع|حلزون|من |ابسليوتا|أبسليوتا', n):
        return 'حشري'
    if re.search(r'بياض|صدأ|عفن|لفح|ندوة|تبقع|ذبول|نثراكنوز|جرب|تفحم|سكلروت|فيوزار|فرتيسيل|بيثيوم|ريزوكتونيا|البادر|تقزم|تجعد|تصلب|لطعة|قشرة|تدهور|تقرح|سخون|اشن|أشن|تصمغ|كاذب|قرنفل|أعفان|تعفن', n):
        return 'فطري'
    return ''

def split_actives(active_str):
    out = []
    if not active_str:
        return out
    for part in re.split(r'\s*\+\s*', active_str):
        p = part.strip()
        if not p:
            continue
        key = re.sub(r'\s*\d+(?:[.,]\d+)?\s*%', '', p).strip().lower()
        ar = actives_ar.get(key)
        if isinstance(ar, list):
            ar = ar[0] if ar else ''
        if not isinstance(ar, str):
            ar = ''
        out.append({'en': p, 'ar': ar})
    return out

ALIASES = {
    'البطيخ والشمام': ['البطيخ', 'الشمام'],
    'الذرة': ['الذرة الشامية'],
    'البروكلي': ['البروكلى'],
    'الفول البلدي': ['الفول البلدى'],
    'الفول السوداني': ['الفول السودانى'],
    'القرع العسلي': ['القرع العسلى'],
    'الموالح': ['الموالح (البرتقال)'],
}

rx_by_norm = {}
for c in rx:
    nm = c['name']
    if nm.startswith('حشائش') or nm == 'المتنوعة':
        continue
    rx_by_norm.setdefault(norm(nm), []).append(c)

def rx_for(crop_name):
    found = []
    for cand in [crop_name] + ALIASES.get(crop_name, []):
        found += rx_by_norm.get(norm(cand), [])
    if not found:
        n = norm(crop_name)
        for k, v in rx_by_norm.items():
            if n and (n in k or k in n):
                found += v
    return found

universe = [b[0] for b in blocks]
seen = set(norm(u) for u in universe)
for c in rx:
    nm = c['name']
    if nm.startswith('حشائش') or nm == 'المتنوعة':
        continue
    if norm(nm) not in seen and not any(norm(nm) in norm(u) or norm(u) in norm(nm) for u in universe):
        universe.append(nm)
        seen.add(norm(nm))

out_crops, tot = [], 0
for crop in universe:
    items, index = [], {}
    # 1) diseases that have their own page
    for dname, href in disease_links.get(crop, []):
        if is_junk(dname):
            continue
        c0 = canon(dname, crop)
        n = norm(c0)
        if n in index:
            continue
        it = {
            'name': dname,
            'kind': kind_by_name.get(n) or kind_by_name.get(norm(dname)) or classify(c0),
            'href': href,
            'desc': desc_by_name.get(n, '') or desc_by_name.get(norm(dname), ''),
            'actives': actives_by_name.get(n) or actives_by_name.get(norm(dname)) or [],
            'trades': [],
            'rate': '',
        }
        index[n] = it
        items.append(it)
    # 2) pests from the registration tables
    for c in rx_for(crop):
        for p in c.get('pests', []):
            pname = (p.get('name') or '').strip()
            if not pname or is_junk(pname):
                continue
            c0 = canon(pname, crop)
            n = norm(c0)
            acts, seen_act, trades, rate = [], set(), [], ''
            for prod in p.get('products', []):
                for a in split_actives(prod.get('active', '')):
                    k = (a['en'] + '|' + a['ar']).lower()
                    if k in seen_act:
                        continue
                    seen_act.add(k)
                    acts.append(a)
                t = (prod.get('trade') or '').strip()
                if t and t not in trades:
                    trades.append(t)
                if not rate and prod.get('rate'):
                    rate = prod['rate']
            if n in index:
                it = index[n]
                if not it['actives']:
                    it['actives'] = acts or actives_by_name.get(n, [])
                if not it['kind']:
                    it['kind'] = kind_by_name.get(n) or classify(c0)
                if not it['trades']:
                    it['trades'] = trades
                if not it['rate']:
                    it['rate'] = rate
                continue
            it = {
                'name': pname,
                'kind': kind_by_name.get(n) or classify(c0),
                'href': '',
                'desc': desc_by_name.get(n, ''),
                'actives': acts or actives_by_name.get(n, []),
                'trades': trades,
                'rate': rate,
            }
            index[n] = it
            items.append(it)
    if not items:
        continue
    tot += len(items)
    out_crops.append({'name': crop, 'items': items})

data = {
    'note': 'الفهرس مبني من بيانات الموقع نفسها: أسماء الأمراض والآفات المسجّلة على كل محصول، والمواد الفعالة والمعدلات والأسماء التجارية. الخانة الفاضية معناها إن القيمة مش موجودة في البيانات، مش صفر.',
    'count': tot,
    'crops': out_crops,
}
json.dump(data, open(BASE + 'data/diseases-index.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))

print('crops', len(out_crops), 'entries', tot, 'KB', round(os.path.getsize(BASE + 'data/diseases-index.json') / 1024, 1))
noact = sum(1 for c in out_crops for i in c['items'] if not i['actives'])
nokind = sum(1 for c in out_crops for i in c['items'] if not i['kind'])
print('entries without actives', noact, 'without kind', nokind)
zero = [u for u in universe if u not in [c['name'] for c in out_crops]]
print('crops with nothing:', zero)
for nm in ['الطماطم', 'العنب', 'العدس', 'فول الصويا', 'السبانخ', 'البرسيم']:
    c = next((x for x in out_crops if x['name'] == nm), None)
    print('--', nm, len(c['items']) if c else 0, [ (i['name'][:22], i['kind'], len(i['actives'])) for i in (c['items'][:4] if c else []) ])
