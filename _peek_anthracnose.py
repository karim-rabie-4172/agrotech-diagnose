# -*- coding: utf-8 -*-
"""يطبع كارت الأنثراكنوز في العنب وصوره."""
import json

d = json.load(open('data/amrad/grape.json', encoding='utf-8'))
for c in d:
    if 'نثراكنوز' in c['name'] or 'عين الطائر' in c['name']:
        print(repr(c['name']), '| bulletin', c.get('bulletin'), '| imgs', len(c.get('images') or []))
        for s in (c.get('img_srcs') or []):
            print('   ', s[:80])
