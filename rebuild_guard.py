# -*- coding: utf-8 -*-
"""حراسة إعادة البناء: بتتأكد إن جداول الأمراض المعاد بناؤها من الكتاب موجودة في الصفحات
بعد أي توليد. بتقرا data/amrad.json (كارت فيه rebuild:{page,rows}) وبتستبدل بلوك
«المواد الفعالة» في الكارت المطابق بنفس الجدول ٦ أعمدة.

بتشتغل على crop-*.html و amrad-crop-*.html. آمنة تتشغّل كذا مرة (idempotent).
الاستخدام: python3 rebuild_guard.py [--check]
  --check  ما بيكتبش؛ بيرجع كود ١ لو فيه صفحة لسه فيها الجدول القديم.
"""
import glob
import io
import json
import os
import re
import sys

from _rebuild_crop_pages import rebuild_html

ROOT = os.path.dirname(os.path.abspath(__file__))


def rebuild_cards():
    d = json.load(io.open(os.path.join(ROOT, 'data', 'amrad.json'), encoding='utf-8'))
    out = []
    for sec in d.get('sections') or []:
        for c in sec.get('cards') or []:
            if (c.get('rebuild') or {}).get('rows'):
                out.append(c)
    return out


def crop_keys():
    import json as _j
    fp = os.path.join(ROOT, 'data', 'crops.json')
    if not os.path.exists(fp):
        return {}
    idx = _j.load(io.open(fp, encoding='utf-8'))
    crops = idx if isinstance(idx, list) else (idx.get('crops') or [])
    return {c.get('name'): c.get('key') for c in crops if c.get('name') and c.get('key')}


def patch_page(path, cards, key_of=None):
    s = io.open(path, encoding='utf-8').read()
    orig = s
    changed = []
    base = os.path.basename(path)
    for c in cards:
        name = c.get('name') or ''
        if not name:
            continue
        # الصفحة لازم تكون بتاعة نفس المحصول — عشان مرض بنفس الاسم في محصول تاني ما يتلمسش
        if key_of:
            k = key_of.get(c.get('crop') or '')
            if k and base not in ('crop-%s.html' % k, 'amrad-crop-%s.html' % k):
                continue
        i = s.find('data-name="%s"' % name)
        if i < 0:
            continue
        a = s.find('</article>', i)
        if a < 0:
            continue
        st = s.find('<!--rb:start-->', i)
        if 0 <= st < a:
            en = s.find('<!--rb:end-->', st)
            if en < 0 or en > a:
                continue
            h, end = st, en + len('<!--rb:end-->')
        else:
            h = s.find('<h4>المواد الفعالة</h4>', i)
            if h < 0 or h > a:
                continue
            t = s.find('</table>', h)
            if t < 0 or t > a:
                continue
            end = t + len('</table>')
            if s.startswith('<p class="am-note">', end):
                q = s.find('</p>', end)
                if 0 < q < a:
                    end = q + 4
        new = rebuild_html(c)
        if s[h:end] != new:
            s = s[:h] + new + s[end:]
            changed.append(name)
    if s != orig:
        io.open(path, 'w', encoding='utf-8').write(s)
    return changed


def main():
    check = '--check' in sys.argv
    cards = rebuild_cards()
    if not cards:
        print('مفيش كروت فيها rebuild في data/amrad.json')
        return 0
    pages = sorted(set(glob.glob(os.path.join(ROOT, 'crop-*.html')) +
                       glob.glob(os.path.join(ROOT, 'amrad-crop-*.html'))))
    key_of = crop_keys()
    dirty = 0
    for p in pages:
        ch = patch_page(p, cards, key_of)
        if ch:
            dirty += 1
            print('%s: %s' % (os.path.basename(p), ' | '.join(ch)))
    if check:
        print('CHECK: %d صفحة محتاجة تحديث' % dirty)
        return 1 if dirty else 0
    print('اتظبطت %d صفحة' % dirty)
    return 0


if __name__ == '__main__':
    sys.exit(main())
