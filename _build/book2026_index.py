# -*- coding: utf-8 -*-
"""يبني طبقة بيانات كتاب التوصيات 2026 (data/book2026.json) من فهرس مستخرج آليًا.
مايلمسش data/products.json (بيانات 2025) — بيقرأها بس للمطابقة.
الاستخدام: python3 _build/book2026_index.py [/downloads/rec-book-2026.json]
"""
import json, sys, re, hashlib, collections

SRC = sys.argv[1] if len(sys.argv) > 1 else '/downloads/rec-book-2026-ccfb2e47.json'

# --- تطبيع (نفس منطق الموقع في js/agro-search.js) ---
DIAC = re.compile(r'[\u064B-\u0652\u0670\u0640]')
def norm(s):
    s = DIAC.sub('', str(s or ''))
    s = re.sub(r'[أإآٱ]', 'ا', s).replace('ى', 'ي').replace('ة', 'ه')
    s = s.replace('ؤ', 'و').replace('ئ', 'ي')
    s = re.sub(r'[^\w\u0621-\u064A0-9%\.\+\s\-/]', ' ', s)
    return re.sub(r'\s+', ' ', s).strip().lower()
def basekey(s):
    x = re.sub(r'\d+(\.\d+)?\s*%', '', str(s or ''))
    x = re.sub(r'[\(\)\+\-/,]', ' ', x)
    return norm(x)

# --- المحاصيل: اسم الكتاب -> مفتاح صفحة الموقع (لو موجودة) ---
SITE = {
 'الطماطم':'tomato','البطاطس':'potato','الفاصوليا':'beans','الكرنب':'cabbage','القرنبيط':'cauliflower',
 'الخيار':'cucumber','الفلفل':'pepper','الباذنجان':'eggplant','الكوسة':'zucchini','البصل':'onion',
 'الثوم':'garlic','الجزر':'carrot','الفول البلدي':'faba','القمح':'wheat','السمسم':'sesame',
 'الحمص':'chickpea','بنجر السكر':'sugarbeet','البرسيم':'berseem','القطن':'cotton','الأرز':'rice',
 'الذرة الشامية':'maize','الذرة الصفراء':'maize','الموالح':'citrus','الموالح (البرتقال)':'citrus',
 'العنب':'grape','المانجو':'mango','التفاح':'apple','الكمثرى':'pear','الموز':'banana','النخيل':'datepalm',
 'الزيتون':'olive','الخوخ':'peach','المشمش':'apricot','الفراولة':'strawberry',
 'البطيخ':'melon-watermelon','الشمام':'melon-watermelon','الكانتالوب':'melon-watermelon',
 'الرمان':'pomegranate','الجوافة':'guava',
}
# الأقسام السبعة اللي مش موجودة في الموقع خالص
SECTIONS = [
 {'key':'turf','name':'المسطحات الخضراء','books':['المسطحات الخضراء'],'note':'قسم كامل في الكتاب — ٢٠٢٦'},
 {'key':'greenhouse','name':'الزراعات المحمية','books':['الزراعات المحمية'],'note':'قسم كامل في الكتاب — ٢٠٢٦'},
 {'key':'snails','name':'القواقع','books':['القواقع'],'note':'قسم كامل في الكتاب — ٢٠٢٦'},
 {'key':'flax','name':'الكتان','books':['الكتان'],'note':'قسم كامل في الكتاب — ٢٠٢٦'},
 {'key':'orchards','name':'الحقول والمزارع وحدائق الفاكهة','books':['الحقول والمزارع وحدائق الفاكهة'],'note':'قسم كامل في الكتاب — ٢٠٢٦'},
 {'key':'orchard-weeds','name':'حشائش حدائق الفاكهة','books':['حدائق الفاكهة الحلويات وذات النواه الحجرية'],'note':'باب الحشائش — ٢٠٢٦'},
 {'key':'berseem-weeds','name':'حشائش البرسيم المصري','books':['البرسيم المصري'],'note':'باب الحشائش — ٢٠٢٦'},
]
SEC_BY_BOOK = {b: s for s in SECTIONS for b in s['books']}

def main():
    src = json.load(open(SRC, encoding='utf-8'))
    rows = src['rows']
    ar = json.load(open('data/actives-ar.json', encoding='utf-8'))
    ar_by = {}
    for k, v in ar.items():
        for a in v: ar_by[norm(a)] = v[0]
        ar_by[norm(k)] = v[0]
    p25 = json.load(open('data/products.json', encoding='utf-8'))['products']
    m25 = {norm(p['trade']) + '|' + basekey(p['active']): p['id'] for p in p25}
    m25_trade = collections.defaultdict(list)
    for p in p25: m25_trade[norm(p['trade'])].append(p)

    # نوع الآفة تصنيف للآفة نفسها: نوحّده بالأغلبية بدل ما يورّث غلط من القسم
    import collections as _c
    _pt=_c.defaultdict(_c.Counter)
    for r in rows:
        if r.get('pest'): _pt[r['pest']][r.get('pest_type')]+=1
    PTYPE={k:(v.most_common(1)[0][0] if v.most_common(1)[0][0] else None) for k,v in _pt.items()}
    prods, bykey = {}, {}
    sec_counts = collections.Counter()
    for r in rows:
        trade = (r.get('trade_name') or '').strip()
        ais = r.get('active_ingredients') or []
        en = ' + '.join((a.get('en') or '').strip() for a in ais if a.get('en'))
        ars = []
        for a in ais:
            name = (a.get('ar') or '').strip() or ar_by.get(norm(a.get('en') or ''), '')
            if name: ars.append(name)
        crop = (r.get('crop') or '').strip()
        sec = SEC_BY_BOOK.get(crop)
        if sec and r.get('chapter') == 'herbicides':
            sec = next((s for s in SECTIONS if s['key'] in ('orchard-weeds','berseem-weeds') and crop in s['books']), sec)
        crop_key = sec['key'] if sec else SITE.get(crop, '')
        if not trade and not en:
            continue
        k = norm(trade) + '|' + basekey(en) if trade else 'ai|' + basekey(en) + '|' + basekey(r.get('formulation'))
        p = bykey.get(k)
        if not p:
            p = {'id': 'b6-' + hashlib.sha1(k.encode()).hexdigest()[:8],
                 'trade': trade or '—', 'active': en or '—', 'active_ar': ' + '.join(dict.fromkeys(ars)),
                 'form': (r.get('formulation') or ''), 'conc': (r.get('concentration') or ''),
                 'yr': 2026, 'crops': [], 'match25': None}
            mid = m25.get(norm(trade) + '|' + basekey(en)) if trade else None
            if mid: p['match25'] = mid
            elif trade and m25_trade.get(norm(trade)): p['match25'] = m25_trade[norm(trade)][0]['id']
            prods[k] = p; bykey[k] = p
        p['crops'].append({
            'crop': crop, 'crop_key': crop_key,
            'section': sec['key'] if sec else '',
            'pest': (r.get('pest') or ''),
            'pest_type': (PTYPE.get(r.get('pest')) or r.get('pest_type') or ('حشائش' if r.get('chapter')=='herbicides' else '')),
            'chapter': r.get('chapter') or '',
            'rate': (r.get('rate_raw') or r.get('rate') or ''), 'rate_calc': (r.get('rate') or ''),
            'phi': r.get('phi_days'), 'who': r.get('who_class'),
            'reg_no': (r.get('registration_no') or ''), 'page': r.get('page'),
            'conf': r.get('confidence') or 'high',
        })
        if sec: sec_counts[sec['key']] += 1

    out = []
    for p in prods.values():
        p['n_crops'] = len({c['crop'] for c in p['crops']})
        p['crop_names'] = sorted({c['crop'] for c in p['crops']})
        p['reg_no'] = next((c['reg_no'] for c in p['crops'] if c['reg_no']), '')
        p['who'] = next((c['who'] for c in p['crops'] if c['who']), '')
        p['pest_types'] = sorted({c['pest_type'] for c in p['crops'] if c['pest_type']})
        p['conf'] = 'low' if any(c['conf'] == 'low' for c in p['crops']) else ('medium' if any(c['conf'] == 'medium' for c in p['crops']) else 'high')
        out.append(p)
    out.sort(key=lambda p: (-p['n_crops'], p['trade']))

    crops_all = collections.Counter(c['crop'] for p in out for c in p['crops'])
    pests = collections.Counter(c['pest'] for p in out for c in p['crops'] if c['pest'])
    acts = collections.Counter(a.strip() for p in out for a in p['active'].split('+') if a.strip() and a.strip() != '—')
    matched = sum(1 for p in out if p['match25'])

    db = {
        'meta': {
            'title_ar': 'فهرس كتاب التوصيات 2026',
            'note': 'الطبقة دي منفصلة عن بيانات 2025: كل صف هنا منقول من كتاب التوصيات المعتمدة لمكافحة الآفات الزراعية 2026 (لجنة مبيدات الآفات الزراعية — ٤١٧ صفحة). المعدل معروض زي ما مطبوع في الكتاب (rate_raw). الصفوف المعلّمة «محتاج مراجعة» استخراجها من نص PDF مش مضمون.',
            'edition': 2026, 'pages': 417, 'source_file': SRC.split('/')[-1],
            'counts': {'rows': len(rows), 'products': len(out), 'crops': len(crops_all), 'pests': len(pests),
                       'actives': len(acts), 'matched_2025': matched},
            'sections': [dict(s, rows=sec_counts[s['key']]) for s in SECTIONS],
            'confidence': dict(collections.Counter(p['conf'] for p in out)),
            'updated_at': '2026-12-07',
        },
        'products': out,
    }
    json.dump(db, open('data/book2026.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print('rows', len(rows), '| products', len(out), '| matched 2025', matched, '| sections', dict(sec_counts))
    print('crops', len(crops_all), '| pests', len(pests), '| actives', len(acts))

if __name__ == '__main__':
    main()
