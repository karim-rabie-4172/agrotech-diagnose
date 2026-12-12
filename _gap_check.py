import json, io, re
from collections import defaultdict


def norm(s):
    s = str(s or '')
    s = re.sub(r'[\u064B-\u0652\u0670\u0640]', '', s)
    s = re.sub(r'[أإآٱ]', 'ا', s)
    s = s.replace('ة', 'ه').replace('ى', 'ي').replace('ؤ', 'و').replace('ئ', 'ي')
    s = re.sub(r'[^\w\u0600-\u06FF ]', ' ', s)
    return re.sub(r'\s+', ' ', s).strip()


d = json.load(io.open('data/crop-content.json', encoding='utf-8'))
allnames = []
for k, cv in d.items():
    if not isinstance(cv, dict):
        continue
    for e in (cv.get('entries') or []):
        allnames.append((cv.get('name_ar') or k, norm(e.get('name_ar') or '')))

cands = ['دودة ورق القطن', 'دودة الحشد الخريفية', 'ثاقبات الذرة', 'الدودة القارضة',
         'أعفان الجذور وموت البادرات', 'القواقع', 'النمل الأبيض', 'الفيران',
         'حشرات الحبوب المخزونة', 'ذباب المقات', 'البياض الدقيقي', 'البياض الزغبي',
         'العنكبوت الأحمر', 'لفحة الساق الصمغية', 'حشيشة السعد', 'الهالوك', 'البودرة']
print('%-28s %s' % ('candidate', 'crops that already have an entry matching it'))
for c in cands:
    nc = norm(c)
    key = [t for t in nc.split() if len(t) > 2]
    hits = []
    for crop, n in allnames:
        if nc in n or any(k in n for k in key if len(k) > 3):
            if crop not in hits:
                hits.append(crop)
    print('%-28s %s' % (c, ('— مفيش' if not hits else '، '.join(hits[:6]) + ('…' if len(hits) > 6 else ''))))
