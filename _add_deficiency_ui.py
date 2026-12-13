# -*- coding: utf-8 -*-
"""يضيف سكربتات تكبير الصور وأزرار التصنيف لصفحة deficiency.html (idempotent).

لو الصفحة اتبنت من جديد وضاعت السكربتات، شغّل الملف ده تاني:
    python3 _add_deficiency_ui.py
"""
import io
import os
import sys

ROOT = os.path.dirname(os.path.abspath(__file__)) or '.'
FN = os.path.join(ROOT, 'deficiency.html')

TAGS = ('<script src="js/deficiency-crops.js?v=1" defer></script>\n'
        '<script src="js/deficiency-filter.js?v=1" defer></script>\n'
        '<script src="js/img-zoom.js?v=1" defer></script>\n')


def main():
    if not os.path.exists(FN):
        print('مفيش deficiency.html')
        return
    s = io.open(FN, encoding='utf-8').read()
    add = [t for t in TAGS.strip().split('\n') if t.split('"')[1] not in s]
    if not add:
        print('السكربتات موجودة خلاص')
        return
    if '</body>' not in s:
        print('مفيش </body> في الصفحة')
        return
    s = s.replace('</body>', '\n'.join(add) + '\n</body>', 1)
    io.open(FN, 'w', encoding='utf-8').write(s)
    print('اتضاف: %d سكربت' % len(add))


if __name__ == '__main__':
    main()
