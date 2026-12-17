# -*- coding: utf-8 -*-
"""يلاقي كروت النشرات اللي ليها كارت قديم تاني في نفس المحصول باسم قريب (تكرار محتمل)."""
import glob
import json
import os
import re


def nrm(s):
    s = str(s or '')
    s = re.sub(r'[\u064B-\u0652\u0640]', '', s)
    s = s.replace('أ', 'ا').replace('إ', 'ا').replace('آ', 'ا').replace('ى', 'ي').replace('ة', 'ه')
    s = re.sub(r'[\(\)\-–—،,\.]', ' ', s)
    return re.sub(r'\s+', ' ', s).strip()


pairs = []
for f in glob.glob('data/amrad/*.json'):
    if f.endswith('index.json'):
        continue
    cards = json.load(open(f, encoding='utf-8'))
    bulls = [c for c in cards if c.get('bulletin')]
    olds = [c for c in cards if not c.get('bulletin')]
    for b in bulls:
        nb = nrm(b['name'])
        bt = set(nb.split())
        for o in olds:
            no = nrm(o['name'])
            if no == nb:
                continue
            ot = set(no.split())
            inter = bt & ot
            # تطابق قوي: اسم أحدهما جوه التاني، أو تشابه كلمات ≥ 60% مع كلمة مميزة مشتركة
            if nb in no or no in nb or (inter and len(inter) / min(len(bt), len(ot)) >= 0.6):
                pairs.append((os.path.basename(f)[:-5], b['name'], o['name']))
print('possible duplicate pairs:', len(pairs))
for p in pairs:
    print('  [%s] نشرة: %s  <>  قديم: %s' % p)
