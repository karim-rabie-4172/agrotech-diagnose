#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يضيف js/acc-static.js لصفحات فهرس المحاصيل الثلاثة."""
import io

anchor = '<script src="js/agro-topsearch.js?v=568" defer></script>'
add = '<script src="js/acc-static.js?v=568" defer></script>\n' + anchor

for f in ['crops-veg.html', 'crops-fruit.html', 'crops-field.html']:
    t = io.open(f, encoding='utf-8').read()
    assert t.count(anchor) == 1, ('anchor', f, t.count(anchor))
    assert 'acc-static.js' not in t, ('already', f)
    io.open(f, 'w', encoding='utf-8').write(t.replace(anchor, add, 1))
    print('patched', f)
