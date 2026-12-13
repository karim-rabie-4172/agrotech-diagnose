# -*- coding: utf-8 -*-
"""يحط سكربت تكبير الصور في كل صفحات الموقع اللي فيها صور (idempotent).

الصور اللي بتتكبر: أي صورة محتوى في الصفحة (مش اللوجو والأيقونات)،
وشغّالة على صور الأمراض والآفات في صفحات المحاصيل وصفحات الأمراض.

التشغيل: python3 _add_zoom_all.py
بعد أي إعادة بناء لأي قالب، شغّله تاني — مش بيضيف السكربت مرتين.
"""
import glob
import io
import os
import re

ROOT = os.path.dirname(os.path.abspath(__file__)) or '.'
TAG = '<script src="js/img-zoom.js?v=1" defer></script>'
SKIP_FILES = {'sw.js'}


def main():
    changed = 0
    total = 0
    for fn in sorted(glob.glob(os.path.join(ROOT, '*.html'))):
        base = os.path.basename(fn)
        if base.startswith('_') or base in SKIP_FILES:
            continue
        s = io.open(fn, encoding='utf-8').read()
        if '<img' not in s or 'js/img-zoom.js' in s or '</body>' not in s:
            continue
        total += 1
        s = s.replace('</body>', TAG + '\n</body>', 1)
        io.open(fn, 'w', encoding='utf-8').write(s)
        changed += 1
    print('اتضاف سكربت التكبير في %d صفحة (من %d صفحة فيها صور)' % (changed, total))


if __name__ == '__main__':
    main()
