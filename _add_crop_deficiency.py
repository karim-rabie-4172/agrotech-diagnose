# -*- coding: utf-8 -*-
"""يحط بلوك «نقص العناصر» في صفحات المحاصيل اللي ليها نقص موثق على نفس المحصول.

البيانات من data/crop-deficiency.json (مولّدة من deficiency.html).
السكربت idempotent: لو البلوك موجود مش بيضيفه تاني.

التشغيل: python3 _add_crop_deficiency.py
"""
import io
import os
import re
import sys

ROOT = os.path.dirname(os.path.abspath(__file__)) or '.'
sys.path.insert(0, ROOT)
import _deficiency_block as DB  # noqa: E402

ZOOM_TAG = '<script src="js/img-zoom.js?v=1" defer></script>'


def add_zoom_tag(s):
    if 'js/img-zoom.js' in s:
        return s
    if '</body>' in s:
        return s.replace('</body>', ZOOM_TAG + '\n</body>', 1)
    return s + '\n' + ZOOM_TAG + '\n'


def replace_block(s, block):
    """لو البلوك موجود يستبدله في مكانه، وإلا يحطه بعد سكشن الأعراض."""
    i = s.find(DB.MARK_OPEN)
    j = s.find(DB.MARK_CLOSE)
    if i > -1 and j > i:
        return s[:i] + block + s[j + len(DB.MARK_CLOSE):]
    i = s.find('<section class="t-sec" id="symptoms"')
    if i > -1:
        j = s.find('</section>', i)
        if j > -1:
            j += len('</section>')
            return s[:j] + '\n' + block + s[j:]
    for anchor in ('<section class="t-sec" id="cycle"', '<section class="t-sec" id="program"'):
        i = s.find(anchor)
        if i > -1:
            return s[:i] + block + '\n' + s[i:]
    i = s.find('</body>')
    if i > -1:
        return s[:i] + block + '\n' + s[i:]
    return s


def main():
    data = DB.load(os.path.join(ROOT, 'data', 'crop-deficiency.json'))
    crops = data.get('crops') or {}
    done, skipped, missing = [], [], []
    for key, node in crops.items():
        fn = os.path.join(ROOT, 'crop-%s.html' % key)
        if not os.path.exists(fn):
            missing.append(key)
            continue
        s = io.open(fn, encoding='utf-8').read()
        orig = s
        block = DB.crop_section(key, data)
        if not block:
            skipped.append(key)
            continue
        s = replace_block(s, block)
        s = add_zoom_tag(s)
        if s != orig:
            io.open(fn, 'w', encoding='utf-8').write(s)
            done.append((key, len(node['items'])))
        else:
            skipped.append(key)
    print('اتظبط: %d صفحة' % len(done))
    for k, n in done:
        print('  crop-%s.html — %d صورة' % (k, n))
    if skipped:
        print('اتخطى (مش محتاج أو مفيهوش بلوك): %s' % skipped)
    if missing:
        print('ملف المحصول مش موجود: %s' % missing)


if __name__ == '__main__':
    main()
