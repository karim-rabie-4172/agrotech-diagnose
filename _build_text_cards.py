#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""كروت نصية للعناصر اللي مفيش لها صورة موثقة على محصول معيّن.

المحتوى كله مأخوذ من كارت العنصر في deficiency.html نفسه (مفتاح تشخيص + أعراض + علاج)،
مفيش معلومة مضافة. الناتج: data/crop-deficiency-text.json
"""
import html
import io
import json
import os
import re

ROOT = os.path.dirname(os.path.abspath(__file__)) or '.'
DEF = os.path.join(ROOT, 'deficiency.html')
PHOTOS = os.path.join(ROOT, 'data', 'crop-deficiency.json')
OUT = os.path.join(ROOT, 'data', 'crop-deficiency-text.json')
def all_crops():
    try:
        data = json.load(io.open(os.path.join(ROOT, 'data', 'crops.json'), encoding='utf-8'))
        return [c['key'] for c in data if c.get('key')]
    except Exception:
        return ['wheat', 'maize', 'sugarbeet', 'potato']
ORDER = ['N', 'P', 'K', 'Mg', 'S', 'Ca', 'Fe', 'Mn', 'Zn', 'Cu', 'B', 'Mo']


def strip_tags(s):
    s = re.sub(r'<br\s*/?>', ' ', s)
    s = re.sub(r'<[^>]+>', '', s)
    return html.unescape(re.sub(r'\s+', ' ', s)).strip()


def parse_cards():
    src = io.open(DEF, encoding='utf-8').read()
    out = {}
    for m in re.finditer(r'<article class="nut-card" id="([A-Za-z]+)">(.*?)</article>', src, re.S):
        el, body = m.group(1), m.group(2)
        name = re.search(r'<h3>(.*?)</h3>', body, re.S)
        lead = re.search(r'<p class="nut-lead">(.*?)</p>', body, re.S)
        sections = {}
        parts = re.split(r'<h4>(.*?)</h4>', body)
        # parts: [قبل, عنوان1, محتوى1, عنوان2, محتوى2, ...]
        for i in range(1, len(parts) - 1, 2):
            title = strip_tags(parts[i])
            sections[title] = parts[i + 1]
        def items(title):
            frag = sections.get(title, '')
            return [strip_tags(x) for x in re.findall(r'<li>(.*?)</li>', frag, re.S)]
        src_line = re.search(r'<p class="nut-src">(.*?)</p>', body, re.S)
        out[el] = dict(
            el=el,
            name=re.sub(r'\s*\([A-Za-z]{1,2}\)\s*$', '', strip_tags(name.group(1))) if name else el,
            lead=strip_tags(lead.group(1)) if lead else '',
            key=items('مفتاح تشخيص سريع'),
            sym=items('الأعراض بالتفصيل'),
            treat=items('العلاج'),
            src=strip_tags(src_line.group(1)) if src_line else '',
        )
    return out


def main():
    cards = parse_cards()
    data = json.load(io.open(PHOTOS, encoding='utf-8'))
    have = {}
    for key, node in (data.get('crops') or {}).items():
        have[key] = {it['el'] for it in node.get('items', [])}
    out = dict(crops={})
    total = 0
    for key in all_crops():
        node = (data.get('crops') or {}).get(key)
        if node:
            name, section = node['name'], node.get('section', '')
        else:
            c = next((x for x in json.load(io.open(os.path.join(ROOT, 'data', 'crops.json'), encoding='utf-8'))
                      if x.get('key') == key), None)
            name, section = (c or {}).get('name', key), (c or {}).get('section', '')
        items = []
        for el in ORDER:
            if el in have.get(key, set()):
                continue
            c = cards.get(el)
            if not c:
                continue
            items.append(dict(el=el, el_name=c['name'], lead=c['lead'],
                              key=c['key'][:2], sym=c['sym'][:2], treat=c['treat'][:2],
                              src=c['src']))
        if items:
            out['crops'][key] = dict(name=name, section=section, items=items)
            total += len(items)
            print('%-11s %d كارت نصي: %s' % (key, len(items), '، '.join(i['el'] for i in items)))
    json.dump(out, io.open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('إجمالي %d كارت نصي -> %s' % (total, OUT))


if __name__ == '__main__':
    main()
