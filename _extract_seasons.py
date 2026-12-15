# -*- coding: utf-8 -*-
"""Draft extractor: season / water / tips lines for each crop from our own guide PDFs.
Writes data/crop-season.json (draft for review, not published)."""
import io, json, os, re, subprocess

ROOT = os.path.dirname(os.path.abspath(__file__))
os.chdir(ROOT)

crops = json.load(io.open('data/crops.json', encoding='utf-8'))

SEASON = ['عروة', 'عروات', 'عروتين', 'ميعاد الزراعة', 'مواعيد الزراعة', 'مشتل', 'الشتل', 'زراعة البذور', 'العروة']
WATER = ['الاحتياج المائي', 'احتياج مائي', 'م³', 'م3', 'الري', 'الرى', 'ري ', 'تنقيط', 'الرية']
TIPS = ['يراعى', 'يجب', 'تجنب', 'يفضل', 'أهم', 'ننصح', 'احرص', 'لا تزرع', 'ملاحظة']


def pdf_text(path):
    try:
        out = subprocess.run(['pdftotext', '-layout', path, '-'], capture_output=True, text=True).stdout
    except Exception:
        return ''
    return out


def sentences(text):
    text = re.sub(r'[ \t]+', ' ', text)
    parts = re.split(r'(?<=[.:؛!؟])\s+|\n+', text)
    return [p.strip() for p in parts if len(p.strip()) > 25]


def pick(sents, keys, limit=3, used=None):
    out = []
    for s in sents:
        if used and s in used:
            continue
        if any(k in s for k in keys):
            out.append(s)
            if used is not None:
                used.add(s)
            if len(out) >= limit:
                break
    return out


res = {}
for c in crops:
    k = c['key']
    cand = [f for f in sorted(os.listdir('pdf')) if re.match(r'^%s-guide' % re.escape(k), f)]
    if not cand:
        res[k] = {'name': c['name'], 'guide': '', 'season': [], 'water': [], 'tips': []}
        continue
    f = 'pdf/' + cand[0]
    txt = pdf_text(f)
    sents = sentences(txt)
    used = set()
    res[k] = {
        'name': c['name'],
        'guide': f,
        'season': pick(sents, SEASON, 2, used),
        'water': pick(sents, WATER, 2, used),
        'tips': pick(sents, TIPS, 2, used),
    }

json.dump(res, io.open('data/crop-season.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

n = len(res)
withg = sum(1 for v in res.values() if v['guide'])
print('crops:', n, 'with guide:', withg)
for fld in ('season', 'water', 'tips'):
    print(fld, 'filled:', sum(1 for v in res.values() if v[fld]))
for k in ('tomato', 'potato', 'wheat', 'apple'):
    v = res.get(k)
    if not v:
        continue
    print('\n==', k, v['guide'])
    for fld in ('season', 'water', 'tips'):
        for s in v[fld]:
            print('  [%s] %s' % (fld, s[:180]))
