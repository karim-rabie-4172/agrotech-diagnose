# -*- coding: utf-8 -*-
"""يقارن صور كروت العنب قبل وبعد آخر كوميت."""
import json
import subprocess

old = json.loads(subprocess.run(['git', 'show', 'HEAD~1:data/amrad/grape.json'],
                                capture_output=True, text=True).stdout)
new = json.load(open('data/amrad/grape.json', encoding='utf-8'))
o = {c['name']: len(c.get('images') or []) for c in old}
n = {c['name']: len(c.get('images') or []) for c in new}
print('old images total', sum(o.values()), '| new', sum(n.values()))
for k in n:
    if o.get(k) != n.get(k):
        print('  ', k, o.get(k), '->', n.get(k))
