# -*- coding: utf-8 -*-
"""أرقام هيرو الرئيسية بتتحسب من بيانات الريبو وقت البناء — مفيش رقم مكتوب بالإيد."""
import json, re, os
BASE = os.path.dirname(os.path.abspath(__file__))
AR = '٠١٢٣٤٥٦٧٨٩'
def ar(n): return ''.join(AR[int(c)] if c.isdigit() else c for c in str(n))

crops = [c for c in json.load(open(f'{BASE}/data/amrad/index.json', encoding='utf-8'))['crops'] if c['key'] != 'x00']
entries = sum(c['n'] for c in crops)
products = len(json.load(open(f'{BASE}/data/book2026.json', encoding='utf-8'))['products'])

ICON_CROP = '<path d="M12 21V11"/><path d="M12 13C9 13 6.5 11 6.5 7.5 10 7.5 12 9.5 12 13zM12 13c3 0 5.5-2 5.5-5.5C14 7.5 12 9.5 12 13z"/>'
ICON_CHART = '<path d="M4 20V10M10 20V5M16 20v-7M22 20H2"/>'
ICON_BOOK = '<path d="M4 5.5A2.5 2.5 0 0 1 6.5 3H20v15H6.5A2.5 2.5 0 0 0 4 20.5z"/><path d="M4 20.5A2.5 2.5 0 0 0 6.5 23H20v-5"/>'
ICON_SHIELD = '<path d="M12 3l7 3v6c0 4-3 7-7 9-4-2-7-5-7-9V6z"/><path d="M9 12l2 2 4-4"/>'

stats = [
    (ar(entries), 'مدخل مرض وآفة في قاعدة البيانات', ICON_CHART),
    (ar(products), 'مستحضر مسجّل في توصيات اللجنة', ICON_BOOK),
    (ar(len(crops)), 'محصول بصفحة مستقلة', ICON_CROP),
    ('٢٠٢٦', 'إصدار توصيات لجنة المبيدات', ICON_SHIELD),
]
html = ''.join(
    f'<div><svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">{ic}</svg><b>{num}</b><span>{lbl}</span></div>'
    for num, lbl, ic in stats)

p = f'{BASE}/index-v2.html'
s = open(p, encoding='utf-8').read()
new, n = re.subn(r'<div class="v2-stats">.*?</div></div>', '<div class="v2-stats">' + html + '</div>', s, count=1, flags=re.S)
if n:
    open(p, 'w', encoding='utf-8').write(new)
    print(f'index-v2.html: stats updated | entries={entries} products={products} crops={len(crops)}')
else:
    print('WARN: v2-stats block not found')
