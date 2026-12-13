#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يضيف «المواد الفعالة» و«العلاج — تعمل إيه» لكل كارت عنصر في deficiency.html.

البيانات من data/element-treatment.json. السكربت idempotent (بعلامات treat:EL).
التشغيل: python3 _add_element_treatment.py
"""
import html
import io
import json
import os
import re

ROOT = os.path.dirname(os.path.abspath(__file__)) or '.'
FN = os.path.join(ROOT, 'deficiency.html')
DATA = os.path.join(ROOT, 'data', 'element-treatment.json')

CSS = (
    '.etab{width:100%;border-collapse:collapse;margin:6px 0 2px;font-size:12.5px}'
    '.etab th{background:#eef4ea;color:#0b2e22;font-weight:900;text-align:right;padding:6px 7px;border:1px solid #d7dfd0}'
    '.etab td{padding:6px 7px;border:1px solid #e2e7dd;vertical-align:top;line-height:1.6}'
    '.etsrc{margin:2px 0 12px;font-size:11px;color:#6b7a66;font-weight:700}'
    '.esteps{margin:6px 0 2px;padding-inline-start:20px}'
    '.esteps li{margin-bottom:6px;line-height:1.8}'
)
MARK_CSS = '/* treat-css */'


def esc(t):
    return html.escape(str(t or ''))


def block_for(el, d):
    rows = ''.join(
        '<tr><td>%s</td><td>%s</td><td>%s</td></tr>' % (esc(m['name']), esc(m['content']), esc(m['use']))
        for m in d['materials'])
    steps = ''.join('<li>%s</li>' % esc(s) for s in d['steps'])
    return (
        '<!-- treat:%s -->\n'
        '<h4>المواد الفعالة</h4>\n'
        '<table class="etab"><thead><tr><th>المادة</th><th>نسبة العنصر</th><th>الاستخدام</th></tr></thead>'
        '<tbody>%s</tbody></table>\n'
        '<p class="etsrc">المصدر: %s</p>\n'
        '<h4>خطوات العلاج — تعمل إيه</h4>\n'
        '<ol class="esteps">%s</ol>\n'
        '<p class="etsrc">المصدر: %s</p>\n'
        '<!-- /treat:%s -->' % (el, rows, esc(d['msrc']), steps, esc(d['ssrc']), el))


def main():
    if not os.path.exists(FN) or not os.path.exists(DATA):
        print('مفيش deficiency.html أو data/element-treatment.json')
        return
    data = json.load(io.open(DATA, encoding='utf-8')).get('elements', {})
    s = io.open(FN, encoding='utf-8').read()
    added = 0
    for el, d in data.items():
        m = re.search(r'<article class="nut-card" id="%s">(.*?)</article>' % re.escape(el), s, re.S)
        if not m:
            print('كارت مش موجود:', el)
            continue
        body = m.group(1)
        block = block_for(el, d)
        old = re.search(r'<!-- treat:%s -->.*?<!-- /treat:%s -->' % (re.escape(el), re.escape(el)), body, re.S)
        if old:
            new_body = body[:old.start()] + block + body[old.end():]
        else:
            anchor = body.find('<h4>صور</h4>')
            if anchor < 0:
                print('مفيش مكان للبلوك في', el)
                continue
            new_body = body[:anchor] + block + '\n ' + body[anchor:]
        s = s[:m.start(1)] + new_body + s[m.end(1):]
        added += 1
    # CSS مرة واحدة
    if MARK_CSS not in s:
        s = s.replace('</style>', CSS + '\n' + MARK_CSS + '\n</style>', 1)
    io.open(FN, 'w', encoding='utf-8').write(s)
    print('اتضاف «المواد الفعالة» و«العلاج» في %d كارت' % added)


if __name__ == '__main__':
    main()
