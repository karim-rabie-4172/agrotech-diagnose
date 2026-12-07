# -*- coding: utf-8 -*-
"""صفحة الحشائش: كل صفوف الحشائش في المكتبة (wd_*) — بما فيها حدائق الفاكهة والمسطحات والجسور
اللي مش مربوطة بمحصول. مفيش أي اسم أو رقم مكتوب بالإيد."""
import json, os, re, collections
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIB = json.load(open(os.path.join(ROOT, 'data/library.json'), encoding='utf-8'))
PDFS = set(os.listdir(os.path.join(ROOT, 'pdf')))
src = open(os.path.join(ROOT, 'js/agro-search.js'), encoding='utf-8').read()
FM = dict(re.findall(r"'([^']+\.pdf)'\s*:\s*'([^']*)'", src))
CROPS = {c['name']: c['key'] for c in json.load(open(os.path.join(ROOT, 'data/crops.json'), encoding='utf-8'))}

groups = collections.OrderedDict()
for r in LIB:
    f = r.get('file') or ''
    if not (f.startswith('wd_') or f.startswith('wd-')):
        continue
    pdf = FM.get(f, f)
    if pdf not in PDFS:
        continue
    crop = r.get('crop') or '—'
    g = groups.setdefault(crop, {'crop': crop, 'key': CROPS.get(crop, ''), 'file': pdf, 'rows': []})
    g['rows'].append({'pest': r.get('pest') or '', 'trade': r.get('trade') or '', 'active': r.get('active') or '',
                      'rate': (r.get('rate') or '') if isinstance(r.get('rate'), str) else (r.get('rate') or {}).get('raw', ''),
                      'page': r.get('book_page'), 'pdf_page': r.get('pdf_page')})
data = list(groups.values())
for g in data:
    g['rows'].sort(key=lambda x: (x['pest'], x['trade']))
json.dump({'meta': {'count_crops': len(data), 'count_rows': sum(len(g['rows']) for g in data)},
           'groups': data}, open(os.path.join(ROOT, 'data/weeds.json'), 'w', encoding='utf-8'),
          ensure_ascii=False, separators=(',', ':'))
print('weeds groups', len(data), 'rows', sum(len(g['rows']) for g in data))
print([ (g['crop'], len(g['rows'])) for g in data if not g['key'] ][:8])
