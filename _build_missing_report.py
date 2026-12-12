#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Builds an Arabic HTML report of entries with no image, then prints it to PDF via Chrome."""
import json, io, os, html, datetime, subprocess
from collections import Counter

d = json.load(io.open('data/crop-content.json', encoding='utf-8'))
crops = json.load(io.open('data/crops.json', encoding='utf-8'))
SEC = {c['key']: c.get('section', '') for c in crops if isinstance(c, dict) and 'key' in c}
SEC_AR = {'veg': 'خضار', 'fruit': 'فاكهة وموالح', 'field': 'محاصيل حقلية'}


def img_of(e):
    for f in ('img', 'img2', 'img3'):
        p = (e.get(f) or '').split('?')[0]
        if p and os.path.exists(p):
            return p
    for g in (e.get('imgs') or []):
        p = (g.get('src') if isinstance(g, dict) else g) or ''
        p = p.split('?')[0]
        if p and os.path.exists(p):
            return p
    return ''


total_entries = 0
rows = []
for k, v in d.items():
    if not isinstance(v, dict):
        continue
    cn = v.get('name_ar') or k
    ents = [e for e in (v.get('entries') or []) if isinstance(e, dict) and (e.get('name_ar') or '').strip()]
    total_entries += len(ents)
    miss = [e for e in ents if not img_of(e)]
    if miss:
        rows.append({'crop': cn, 'key': k, 'sec': SEC.get(k, ''), 'items': [(e['name_ar'].strip(), (e.get('kind') or 'غير مصنّف').strip()) for e in miss]})

rows.sort(key=lambda r: (-len(r['items']), r['crop']))
total_missing = sum(len(r['items']) for r in rows)
kinds = Counter(kd for r in rows for _, kd in r['items'])
by_sec = Counter()
for r in rows:
    by_sec[r['sec']] += len(r['items'])

today = datetime.date.today().strftime('%Y-%m-%d')
E = html.escape

parts = []
parts.append('''<!DOCTYPE html><html lang="ar" dir="rtl"><head><meta charset="utf-8">
<title>المداخل من غير صورة</title>
<style>
@page{size:A4;margin:14mm 12mm}
body{font-family:"Cairo","Noto Naskh Arabic",Arial,sans-serif;color:#0b2e22;margin:0;line-height:1.6}
h1{font-size:20px;margin:0 0 4px}
.meta{font-size:12px;color:#4b5f55;margin:0 0 14px}
.sum{display:flex;gap:8px;flex-wrap:wrap;margin:0 0 16px}
.sum div{border:1px solid #cfc9b6;border-radius:8px;padding:6px 10px;font-size:12px;background:#f7f4ec}
.sum b{font-size:15px}
table{width:100%;border-collapse:collapse;margin:0 0 14px;font-size:11.5px}
th,td{border:1px solid #d9d3c1;padding:5px 7px;text-align:right;vertical-align:top}
th{background:#0b2e22;color:#f4e4b6;font-weight:700}
tr:nth-child(even) td{background:#faf8f2}
h2{font-size:15px;margin:18px 0 8px;border-right:4px solid #c8a24a;padding-right:8px}
.kind{font-size:10px;color:#4b5f55}
ul{margin:0;padding:0;list-style:none}
li{margin:0 0 2px}
</style></head><body>''')
parts.append('<h1>المداخل من غير صورة — مكتبة أمراض اجرو تيك</h1>')
parts.append('<p class="meta">تاريخ التقرير: %s · المصدر: data/crop-content.json في الريبو (الملفات اللي مش موجودة على الديسك بتتحسب من غير صورة)</p>' % today)
parts.append('<div class="sum"><div>إجمالي المداخل: <b>%d</b></div><div>المداخل اللي من غير صورة: <b>%d</b></div><div>عدد المحاصيل المتأثرة: <b>%d</b></div></div>'
             % (total_entries, total_missing, len(rows)))
parts.append('<div class="sum">%s</div>' % ''.join('<div>%s: <b>%d</b></div>' % (SEC_AR.get(s, s), n) for s, n in by_sec.most_common()))

parts.append('<h2>ملخص بالأنواع</h2><table><tr><th>النوع</th><th>العدد</th></tr>')
for kd, n in kinds.most_common():
    parts.append('<tr><td>%s</td><td>%d</td></tr>' % (E(kd), n))
parts.append('</table>')

parts.append('<h2>التفصيل حسب المحصول (الأكثر نقصاً الأول)</h2>')
parts.append('<table><tr><th>المحصول</th><th>القسم</th><th>عدد المداخل من غير صورة</th><th>المداخل وأنواعها</th></tr>')
for r in rows:
    items = '<ul>%s</ul>' % ''.join('<li>%s <span class="kind">(%s)</span></li>' % (E(nm), E(kd)) for nm, kd in r['items'])
    parts.append('<tr><td>%s</td><td>%s</td><td>%d</td><td>%s</td></tr>' % (E(r['crop']), E(SEC_AR.get(r['sec'], r['sec'])), len(r['items']), items))
parts.append('</table></body></html>')

io.open('/downloads/missing-images.html', 'w', encoding='utf-8').write('\n'.join(parts))
print('total entries', total_entries, '| missing', total_missing, '| crops', len(rows))
print('by section', dict(by_sec))
print('by kind', kinds.most_common())
