# -*- coding: utf-8 -*-
"""يبني data/pesticides.json من الملف الموسّع لتوصيات ٢٠٢٦ (CSV)."""
import csv, json, io, os, collections

SRC = '/downloads/agrotech-pesticides-2026-extended-e5b4a7f4.csv'
ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, 'data/pesticides.json')

rows = list(csv.DictReader(io.open(SRC, encoding='utf-8-sig')))
out = []
skipped_incomplete = skipped_unverified = 0
for r in rows:
    trade = (r.get('trade_name') or '').strip()
    active = (r.get('active_ingredient') or '').strip()
    rate = (r.get('rate') or '').strip()
    if not (trade and active and rate):
        skipped_incomplete += 1
        continue
    flags = (r.get('flags') or '') + ' ' + (r.get('verification') or '')
    if 'row_unverified' in flags:
        skipped_unverified += 1
        continue
    out.append([
        trade, active, (r.get('crop') or '').strip(), rate,
        (r.get('source_page') or '').strip(), (r.get('pest') or '').strip(),
        (r.get('phi_days') or '').strip(), (r.get('registration_no') or '').strip(),
        (r.get('formulation') or '').strip(), (r.get('rate_note') or '').strip(),
    ])

out.sort(key=lambda x: (x[2], x[1], x[0]))
data = {
    'src': 'التوصيات المعتمدة لمكافحة الآفات الزراعية في مصر ٢٠٢٦ — لجنة مبيدات الآفات الزراعية',
    'pdf': 'downloads/altawsiyat-2026.pdf',
    'rows': out,
}
with io.open(OUT, 'w', encoding='utf-8') as f:
    json.dump(data, f, ensure_ascii=False, separators=(',', ':'))

crops = sorted({x[2] for x in out})
actives = sorted({x[1] for x in out})
print('published rows', len(out), '| skipped incomplete', skipped_incomplete,
      '| skipped unverified', skipped_unverified, '| crops', len(crops), '| actives', len(actives),
      '| KB', os.path.getsize(OUT) // 1024)
print('top crops', collections.Counter(x[2] for x in out).most_common(5))
