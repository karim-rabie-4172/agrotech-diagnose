# -*- coding: utf-8 -*-
"""يفحص زرار «كل المحاصيل» في صفحة الأمراض: هل ليه data-key وملف بيانات؟"""
import json
import os
import re

idx = json.load(open('data/amrad/index.json', encoding='utf-8'))
for c in idx['crops']:
    if 'كل' in c['ar']:
        key = c['key']
        print('crop:', c['ar'], '| key:', key, '| n:', c['n'],
              '| file:', os.path.exists('data/amrad/%s.json' % key))

h = open('amrad.html', encoding='utf-8').read()
m = re.search(r'<button class="am-crop"[^>]*data-crop="كل المحاصيل"[^>]*>', h)
print('button:', m.group(0) if m else 'NOT FOUND')
print('has data-key on it:', 'data-key' in (m.group(0) if m else ''))
