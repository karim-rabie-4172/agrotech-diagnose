# -*- coding: utf-8 -*-
"""يضيف قسم «من المراجع» في كارت كل عنصر في deficiency.html (لوحات الكتب).

البيانات من data/deficiency-book.json. السكربت idempotent: بيستبدل البلوك لو موجود.
التشغيل: python3 _add_book_plates.py
"""
import html
import io
import json
import os
import re

try:
    from PIL import Image
except Exception:
    Image = None

ROOT = os.path.dirname(os.path.abspath(__file__)) or '.'
FN = os.path.join(ROOT, 'deficiency.html')
DATA = os.path.join(ROOT, 'data', 'deficiency-book.json')


def esc(t):
    return html.escape(str(t or ''))


EL_AR = dict(N='النيتروجين', P='الفوسفور', K='البوتاسيوم', Mg='الماغنسيوم', S='الكبريت',
             Mn='المنجنيز', Zn='الزنك', Fe='الحديد', Ca='الكالسيوم', B='البورون',
             Cu='النحاس', Mo='الموليبدنم')


def ar(n):
    return str(n).translate(str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩'))


def dims(rel):
    if Image is None:
        return ''
    p = os.path.join(ROOT, rel)
    try:
        with Image.open(p) as im:
            return ' width="%d" height="%d"' % im.size
    except Exception:
        return ''


def block_for(items):
    figs = []
    for it in items:
        el_ar = EL_AR.get(it['el'], it['el'])
        figs.append(
            '<figure class="ph"><img src="%s" alt="%s"%s loading="lazy" decoding="async">'
            '<figcaption><b>%s</b> — %s<br><span class="cr">%s</span></figcaption></figure>' % (
                esc(it['img']), esc('نقص %s على %s' % (el_ar, it.get('crop_ar', ''))), dims(it['img']),
                esc(it.get('crop_ar', '')), esc(it.get('sym', '')),
                esc('المصدر: %s' % ''.join(ar(ch) if ch.isdigit() else ch for ch in str(it.get('src') or '')))))
    return ('<h4>من المراجع</h4>\n'
            '<div class="nut-grid def-book">%s</div>' % ''.join(figs))


def main():
    if not os.path.exists(FN) or not os.path.exists(DATA):
        print('مفيش deficiency.html أو data/deficiency-book.json')
        return
    data = json.load(io.open(DATA, encoding='utf-8'))
    by_el = {}
    for it in data.get('items', []):
        by_el.setdefault(it['el'], []).append(it)
    s = io.open(FN, encoding='utf-8').read()
    added = 0
    for el, items in by_el.items():
        art = re.search(r'<article class="nut-card" id="%s">(.*?)</article>' % re.escape(el), s, re.S)
        if not art:
            print('كارت مش موجود:', el)
            continue
        body = art.group(1)
        block = '<!-- book:%s -->\n%s\n<!-- /book:%s -->' % (el, block_for(items), el)
        old = re.search(r'<!-- book:%s -->.*?<!-- /book:%s -->' % (re.escape(el), re.escape(el)), body, re.S)
        if old:
            new_body = body[:old.start()] + block + body[old.end():]
        else:
            m = re.search(r'\n?\s*<p class="nut-src">', body)
            if not m:
                print('مفيش مكان للبلوك في', el)
                continue
            new_body = body[:m.start()] + '\n ' + block + body[m.start():]
        s = s[:art.start(1)] + new_body + s[art.end(1):]
        added += 1
    io.open(FN, 'w', encoding='utf-8').write(s)
    print('اتضاف «من المراجع» في %d كارت عنصر' % added)


if __name__ == '__main__':
    main()
