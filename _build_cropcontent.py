# -*- coding: utf-8 -*-
import json, os, re
SRC = '/downloads/crop-content-cfa41de2.json'
OUT = 'data/crop-content.json'
KEEP_PROD = ('trade', 'active', 'active_ar', 'form', 'conc', 'rate', 'phi', 'reg_no')
SRC_PAREN = re.compile(r'\s*\([^)]*(?:بيانات الموقع|التوصيات|كتاب|لجنة|ص\s*[٠-٩0-9]+)[^)]*\)')
WORDS = re.compile(r'كتاب|لجنة|٢٠٢٦|2026')
def clean(t):
    if not isinstance(t, str):
        return ''
    return SRC_PAREN.sub('', t).strip()

AUTH = [(r'\s*أو\s*لجنة مبيدات الآفات الزراعية', ''), (r'\s*من\s*لجنة مبيدات الآفات الزراعية', '')]
def clean2(t):
    t = clean(t)
    for a, b in AUTH:
        t = re.sub(a, b, t)
    t = re.sub(r'\s+([.,،])', r'\1', t)
    return re.sub(r'\s{2,}', ' ', t).strip()

d = json.load(open(SRC, encoding='utf-8'))
out = {}
for ck, c in d['crops'].items():
    entries = []
    for e in c.get('entries', []):
        ctl = e.get('control') or {}
        if isinstance(ctl, str):
            ctl = {'cultural': ctl}
        name = (e.get('name_ar') or '').strip()
        if name == 'أعراض مصوّرة من الكتاب (من غير اسم مرض)':
            name = 'أعراض مصوّرة (من غير اسم مرض)'
        prods = []
        for p in (e.get('products') or []):
            if not isinstance(p, dict):
                continue
            q = {k: p.get(k) for k in KEEP_PROD if p.get(k) not in (None, '')}
            if q.get('trade') or q.get('active'):
                prods.append(q)
        entries.append({
            'id': e.get('id'),
            'name_ar': name,
            'name_en': e.get('name_en') or '',
            'scientific': e.get('scientific') or '',
            'kind': e.get('kind') or '',
            'symptoms': clean2(e.get('symptoms_ar')),
            'timing': clean2(e.get('timing_ar')),
            'control': {k: clean2(ctl.get(k)) for k in ('cultural', 'biological', 'chemical') if clean2(ctl.get(k))},
            'control_extra': [clean2(x) for x in (e.get('book_control') or []) if clean2(x)],
            'products': prods,
            'products_note': clean2(e.get('no_registered_product_note')),
        })
    out[ck] = {'name_ar': c.get('name_ar') or '', 'section': c.get('section') or '', 'status': c.get('status') or '', 'entries': entries}
raw = json.dumps(out, ensure_ascii=False, separators=(',', ':'))
bad = WORDS.findall(raw)
open(OUT, 'w', encoding='utf-8').write(raw)
n = sum(len(v['entries']) for v in out.values())
sym = sum(1 for v in out.values() for e in v['entries'] if e['symptoms'])
ctl = sum(1 for v in out.values() for e in v['entries'] if e['control'] or e['control_extra'])
pro = sum(1 for v in out.values() for e in v['entries'] if e['products'])
print('crops', len(out), 'entries', n, 'symptoms', sym, 'control', ctl, 'products', pro)
print('size', os.path.getsize(OUT), 'source-words left', len(bad), set(bad))
