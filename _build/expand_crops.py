# -*- coding: utf-8 -*-
"""توسيع data/crops.json + data/crop-counts.json لتغطية كل محصول في المكتبة وكتاب 2026.
كل قيمة هنا مشتقة من بيانات الموقع نفسها (library.json / book2026.json / products.json)
ولا يُكتب أي اسم أو رقم من خارجها."""
import json, os, re, collections, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def rd(p): return json.load(open(os.path.join(ROOT, p), encoding='utf-8'))
def wr(p, o):
    with open(os.path.join(ROOT, p), 'w', encoding='utf-8') as f:
        json.dump(o, f, ensure_ascii=False, separators=(',', ':'))

def norm(s):
    s = (s or '')
    s = re.sub(r'[\u064B-\u0652\u0670\u0640]', '', s)
    s = s.translate(str.maketrans({'أ': 'ا', 'إ': 'ا', 'آ': 'ا', 'ٱ': 'ا', 'ى': 'ي', 'ة': 'ه', 'ؤ': 'و', 'ئ': 'ي'}))
    return re.sub(r'\s+', ' ', s).strip()

LIB = rd('data/library.json')
BOOK = rd('data/book2026.json')['products']
PROD = rd('data/products.json')['products']
CROPS = rd('data/crops.json')
PDFS = set(os.listdir(os.path.join(ROOT, 'pdf')))

# خريطة أسماء ملفات البحث -> ملفات PDF الموجودة فعلاً
srctxt = open(os.path.join(ROOT, 'js/agro-search.js'), encoding='utf-8').read()
FILE_MAP = dict(re.findall(r"'([^']+\.pdf)'\s*:\s*'([^']*)'", srctxt))
def pdf_of(f):
    x = FILE_MAP.get(f, f)
    return x if x and x in PDFS else ''

# ===== السجل القانوني للمحاصيل: اسم في البيانات -> مفتاح المحصول =====
# (مفتاح، الاسم المعروض، القسم) للمحاصيل الجديدة فقط
NEW = {
    'pea': ('البسلة', 'veg'),
    'okra': ('البامية', 'veg'),
    'spinach': ('السبانخ', 'veg'),
    'broccoli': ('البروكلي', 'veg'),
    'artichoke': ('الخرشوف', 'veg'),
    'turnip': ('اللفت', 'veg'),
    'pumpkin': ('القرع العسلي', 'veg'),
    'kousa-lub': ('كوسة اللب', 'veg'),
    'sweetpotato': ('البطاطا', 'veg'),
    'cantaloupe': ('الكنتالوب', 'veg'),
    'shahd': ('الشهد', 'veg'),
    'peanut': ('الفول السوداني', 'field'),
    'soybean': ('فول الصويا', 'field'),
    'cowpea': ('اللوبيا', 'field'),
    'sugarcane': ('قصب السكر', 'field'),
    'sunflower': ('دوار الشمس', 'field'),
    'barley': ('الشعير', 'field'),
    'flax': ('الكتان', 'field'),
    'seedmelon': ('بطيخ اللب', 'field'),
    'hibiscus': ('الكركديه', 'field'),
    'cycadpalm': ('نخيل السايكس', 'fruit'),
}

# أسماء بديلة / إملاءات مختلفة -> المفتاح
ALIAS = {
    'الذرة الشامية': 'maize', 'الذرة الصفراء': 'maize',
    'البطاطا': 'sweetpotato',
    'البطيخ': 'melon-watermelon', 'الشمام': 'melon-watermelon', 'البطيخ والشمام': 'melon-watermelon',
    'الفول السوداني': 'peanut', 'الفول السودانى': 'peanut',
    'البسلة': 'pea', 'فول الصويا': 'soybean', 'بطيخ اللب': 'seedmelon',
    'الشهد': 'shahd', 'قصب السكر': 'sugarcane', 'البامية': 'okra', 'اللوبيا': 'cowpea',
    'دوار الشمس': 'sunflower', 'اللفت': 'turnip', 'نخيل السايكس': 'cycadpalm',
    'الشعير': 'barley', 'الكتان': 'flax', 'البروكلى': 'broccoli', 'البروكلي': 'broccoli',
    'الخرشوف': 'artichoke', 'السبانخ': 'spinach', 'القرع العسلى': 'pumpkin', 'القرع العسلي': 'pumpkin',
    'الكركديه': 'hibiscus', 'الكركدية': 'hibiscus', 'كوسة اللب': 'kousa-lub',
    'الكنتالوب': 'cantaloupe', 'الكانتالوب': 'cantaloupe',
    'الموالح (البرتقال)': 'citrus', 'الموالح': 'citrus',
    'البصل الفتيل': 'onion', 'الفول البلدى': 'faba', 'الفول البلدي': 'faba',
    'البرسيم المصري': 'berseem', 'البرسيم': 'berseem',
    'البصل (الفتيل)': 'onion', 'البصل': 'onion',
    'محاصيل أقل من ٥٠ ألف فدان': '__skip', 'المتنوعة': '__skip',
    'فاكهة محدودة الانتشار': 'minor-fruits',
}
# عناوين أقسام في الكتاب مش محاصيل — ليها صفحات أقسام في book2026.html
SECTIONS = {'المسطحات الخضراء', 'القواقع', 'الزراعات المحمية', 'جوانب الجسور والمصارف',
            'حدائق الفاكهة الحلويات وذات النواه الحجرية', 'الحقول والمزارع وحدائق الفاكهة'}

# ===== بناء سجل المحاصيل =====
by_key = {c['key']: c for c in CROPS}
by_key.pop('minor-crops', None)  # مش محصول — بياناتها في صفحة الحشائش/المكتبة
name_of = {k: c['name'] for k, c in by_key.items()}
for k, (nm, sec) in NEW.items():
    if k in by_key:
        continue
    by_key[k] = {'key': k, 'name': nm, 'section': sec, 'cards': [], 'guide': '', 'disease': '', 'pest': '', 'cardData': []}
    name_of[k] = nm

def key_for_label(lbl):
    if not lbl:
        return None
    if lbl in ALIAS:
        return None if ALIAS[lbl] == '__skip' else ALIAS[lbl]
    if lbl.startswith('حشائش '):
        return key_for_label(lbl[len('حشائش '):])
    n = norm(lbl)
    for k, c in by_key.items():
        if norm(c['name']) == n:
            return k
    for k, (nm, sec) in NEW.items():
        if norm(nm) == n:
            return k
    return None

# صفوف المكتبة مجمّعة على المحصول
lib_rows = collections.defaultdict(list)
unmapped = collections.Counter()
for r in LIB:
    lbl = r.get('crop') or ''
    k = key_for_label(lbl)
    if not k:
        unmapped[lbl] += 1
        continue
    lib_rows[k].append(r)

# صفوف 2026
book_rows = collections.defaultdict(list)
for r in BOOK:
    for c in r['crops']:
        k = key_for_label(c.get('crop') or '') or (c.get('crop_key') or '')
        if not k:
            unmapped[c.get('crop') or ''] += 1
            continue
        book_rows[k].append((r, c))

# أعداد المستحضرات (منتج فريد) لكل محصول من الطبقتين
prod_ids = collections.defaultdict(set)
def pkey(trade, active):
    return norm(trade) + '|' + norm(active)
for p in PROD:
    for c in p.get('crops', []):
        k = c.get('crop_key') or key_for_label(c.get('crop') or '')
        if k:
            prod_ids[k].add(pkey(p.get('trade'), p.get('active')))
for r in BOOK:
    for c in r['crops']:
        k = key_for_label(c.get('crop') or '') or (c.get('crop_key') or '')
        if k:
            prod_ids[k].add(pkey(r.get('trade'), r.get('active')))

def is_weed(row):
    f = row.get('file') or ''
    return f.startswith('wd_') or f.startswith('wd-')

def build_cards(key):
    c = by_key[key]
    name = c['name']
    cd = [x for x in (c.get('cardData') or []) if not str(x.get('id') or '').startswith('gen-')]
    have = {x.get('pdf') for x in cd}
    rows = lib_rows.get(key, [])
    # جداول المبيدات (ملفات pest-*) مجمّعة على الملف
    per_file = collections.OrderedDict()
    for r in rows:
        if is_weed(r):
            continue
        f = pdf_of(r.get('file') or '')
        if not f:
            continue
        per_file.setdefault(f, []).append(r)
    covered = set()
    for x in cd:
        pass
    for f, rs in per_file.items():
        pdf = 'pdf/' + f
        if pdf in have:
            covered |= {r.get('pest') for r in rs if r.get('pest')}
            continue
        pests = {r.get('pest') for r in rs if r.get('pest')}
        if pests and pests <= covered:
            continue
        lblc = collections.Counter(r.get('crop') for r in rs if r.get('crop'))
        lbl = lblc.most_common(1)[0][0] if lblc else name
        title_name = name if norm(lbl) == norm(name) else lbl
        if norm(title_name) == norm(name) and 0 < len(pests) <= 4:
            title_name = name + ' — ' + ' · '.join(sorted(pests)[:2])
        acts = {r.get('active') for r in rs if r.get('active')}
        covered |= pests
        cd.append({'id': 'gen-%s-%s' % (key, re.sub(r'[^a-z0-9]+', '', f.lower())),
                   'title': 'جدول المبيدات المعتمدة — ' + title_name,
                   'desc': '%d سطر توصية على %d آفة/مرض · %d مادة فعالة — من كتاب لجنة المبيدات 2025.' % (len(rs), len(pests), len(acts)),
                   'pdf': pdf, 'tag': 'جدول مبيدات', 'count': '%d صف' % len(rs),
                   'download': 'agrotech-%s-pesticides.pdf' % key})
        have.add(pdf)
    # الحشائش
    weed_rows = [r for r in rows if is_weed(r)]
    if weed_rows:
        f = pdf_of(weed_rows[0].get('file') or '')
        pdf = ('pdf/' + f) if f else ''
        if pdf and pdf not in have:
            cd.append({'id': 'gen-%s-weeds' % key, 'title': 'حشائش %s — الأسماء والمكافحة' % name,
                       'desc': '%d سطر توصية لمكافحة الحشائش في %s — من كتاب لجنة المبيدات 2025.' % (len(weed_rows), name),
                       'pdf': pdf, 'tag': 'حشائش', 'count': '%d صف' % len(weed_rows),
                       'download': 'agrotech-%s-weeds.pdf' % key})
            have.add(pdf)
    # طبقة 2026
    has26 = any(str(x).startswith('book2026.html?crop=') for x in have)
    if book_rows.get(key) and not has26:
        n = len(book_rows[key])
        cd.append({'id': 'gen-%s-2026' % key, 'title': 'فهرس ٢٠٢٦ — ' + name,
                   'desc': '%d سطر توصية من كتاب التوصيات المعتمدة 2026 (صفحات الكتاب والمعدلات كما هي مطبوعة).' % n,
                   'pdf': 'book2026.html?crop=' + name, 'tag': '٢٠٢٦', 'count': '%d سطر' % n,
                   'download': 'agrotech-%s-2026.html' % key})
    seenpdf=set(); uniq=[]
    for x in cd:
        k=(x.get('pdf') or x.get('id'))
        if k in seenpdf: continue
        seenpdf.add(k); uniq.append(x)
    cd=uniq
    c['cardData'] = cd
    c['cards'] = [x['id'] for x in cd]
    if not c.get('intro') or 'مستحضر مسجّل على المحصول' in (c.get('intro') or ''):
        c['introGen']=True
        np = len(prod_ids.get(key, ()))
        nb = len(book_rows.get(key, []))
        if np or nb:
            c['intro'] = '%s: %d مستحضر مسجّل على المحصول%s.' % (name, np, (' و%d سطر في كتاب 2026' % nb) if nb else '')
    return c

for k in list(by_key):
    if k in NEW or lib_rows.get(k) or book_rows.get(k):
        build_cards(k)

# إزالة المحاصيل اللي ملهاش أي صف في أي مصدر (ما عدا الأصلية المحفوظة)
out = [c for c in by_key.values()]
out.sort(key=lambda c: ({'veg': 0, 'field': 1, 'fruit': 2}.get(c.get('section') or 'veg', 3), c['name']))
wr('data/crops.json', out)

counts = {}
for c in out:
    counts[c['key']] = {'n': len(prod_ids.get(c['key'], ())), 'name': c['name'], 'section': c.get('section') or 'veg'}
wr('data/crop-counts.json', counts)

print('crops: before %d -> after %d' % (len(CROPS), len(out)))
print('sections:', collections.Counter(c.get('section') for c in out))
print('crops with 2026 rows:', sum(1 for k in book_rows if k in by_key))
print('crops with product counts >0:', sum(1 for v in counts.values() if v['n']))
print('unmapped labels:', unmapped.most_common(20))
print('unmapped total rows:', sum(unmapped.values()))
