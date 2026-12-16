# -*- coding: utf-8 -*-
"""يحقن ag-theme-dark.css + cairo.css + اللوجو الشفاف في صفحات الموقع الحقيقية.
شكل فقط: لا يغيّر نصًا ولا لينك.
"""
import io
import os
import sys

PAGES = sys.argv[1:] or ['index.html', 'crops.html', 'amrad.html', 'actives.html', 'library.html',
                         'videos.html', 'about.html', 'contact.html', 'search.html', 'sections.html']
LINKS = ('<link rel="stylesheet" href="fonts/cairo.css">\n'
         '<link rel="stylesheet" href="ag-theme-dark.css">\n')

for p in PAGES:
    if not os.path.exists(p):
        print('SKIP (not found)', p)
        continue
    s = io.open(p, encoding='utf-8').read()
    if 'ag-theme-dark.css' in s:
        print('already', p)
        continue
    if '<link rel="stylesheet" href="fonts/rubik.css">' in s:
        s = s.replace('<link rel="stylesheet" href="fonts/rubik.css">',
                      '<link rel="stylesheet" href="fonts/rubik.css">\n' + LINKS, 1)
    elif '</head>' in s:
        s = s.replace('</head>', LINKS + '</head>', 1)
    else:
        print('NO HEAD', p)
        continue
    n = s.count('images/brand/logo-2026-group.jpg')
    s = s.replace('images/brand/logo-2026-group.jpg', 'images/brand/logo-mark.png')
    io.open(p, 'w', encoding='utf-8').write(s)
    print('OK', p, 'logo-swaps', n)
