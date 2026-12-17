# -*- coding: utf-8 -*-
"""يبني جدول المواد الفعالة من سطور نص المكافحة في كروت النشرات.
السطر: • المنتج — المادة الفعالة — المعدل — فترة أمان X يوماً
"""
import io, json, os, re
ROOT = os.path.dirname(os.path.abspath(__file__))
for crop in ('barley', 'wheat'):
    p = os.path.join(ROOT, 'data', 'amrad', crop + '.json')
    cards = json.load(io.open(p, encoding='utf-8'))
    changed = 0
    for c in cards:
        if not c.get('bulletin'):
            continue
        rows = []
        ctl = str(c.get('control') or '').replace('\u2013', '\u2014')
        for raw in ctl.split('\n'):
            line = raw.strip().lstrip('•-* ').strip()
            if '\u2014' not in line:
                continue
            seg = [s.strip() for s in line.split('\u2014') if s.strip()]
            if len(seg) < 3:
                continue
            phi = seg[-1]
            if 'أمان' not in phi:
                continue
            rows.append({'actives': seg[0] + ' — ' + seg[1],
                         'rate': ' — '.join(seg[2:-1]),
                         'phi': phi})
        if rows and rows != (c.get('actives') or []):
            c['actives'] = rows
            changed += 1
    json.dump(cards, io.open(p, 'w', encoding='utf-8'), ensure_ascii=False)
    print(crop, 'cards with actives rebuilt:', changed)
