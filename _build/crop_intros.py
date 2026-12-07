#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يسحب فقرة «نظرة سريعة» من دليل الزراعة PDF لكل محصول مالوش intro، ويكتبها زي ما هي."""
import json, os, re, subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
crops = json.load(open(os.path.join(ROOT,'data','crops.json'), encoding='utf-8'))
OUT = os.path.join(ROOT,'data','crop-intros.json')
BIDI = dict.fromkeys(map(ord, '\u200e\u200f\u202a\u202b\u202c\u202d\u202e\u2066\u2067\u2068\u2069'), None)

def clean(t):
    t = t.translate(BIDI).replace('\u00a0',' ')
    return re.sub(r'[ \t]+', ' ', t).strip()

def grab(pdf):
    p = os.path.join(ROOT, pdf)
    if not os.path.exists(p): return ''
    try:
        txt = subprocess.run(['pdftotext','-f','1','-l','2', p, '-'], capture_output=True, text=True, timeout=30).stdout
    except Exception:
        return ''
    txt = clean(txt)
    i = txt.find('نظرة سريعة')
    if i < 0: return ''
    body = txt[i+len('نظرة سريعة'):]
    stops = ['الأصناف','المواعيد','التقاوي','التأسيس','الزراعة','الأساسيات','الري','التسميد','الحصاد','المكافحة','الشتل']
    cut = len(body)
    for w in stops:
        j = body.find(w)
        if 20 < j < cut: cut = j
    body = body[:min(cut, 1400)]
    body = re.sub(r'\s+', ' ', body)
    body = re.sub(r'\s+([،.:؛])', r'\1', body)
    body = re.sub(r'([،.:؛])(?=\S)', r'\1 ', body)
    body = re.sub(r'\s{2,}', ' ', body).strip()
    # إصلاحات استخراج معروفة: حرف مقطوع بعد شدة، و«الت» في آخر الكلمة = «لات»
    body = re.sub(r'([\u0621-\u064A]{3,})\s([\u0621-\u064A])(?=\s|$|[.،])',
                  lambda m: m.group(1)+m.group(2) if m.group(2) not in 'وفبلك' else m.group(0), body)
    def fixword(m):
        w = m.group(0)
        return w[:-3] + 'لات' if len(w) > 4 and w.endswith('الت') else w
    body = re.sub(r'[\u0621-\u064A]+', fixword, body)
    sents = [x.strip() for x in re.split(r'(?<=\.)\s+', body) if x.strip().endswith('.')]
    def ok(x):
        if re.search(r'[0-9\u0660-\u0669]', x) or len(x) < 30: return False
        if re.search(r'\(\s*\)', x): return False
        parts = x.rstrip('. ').split()
        if not parts or len(parts[-1]) < 3: return False
        return True
    keep = [x for x in sents if ok(x)][:3]
    out = ' '.join(keep).strip()
    # إصلاحات استخراج معروفة (كلمة اتقطعت في الـPDF)
    FIXES = {'بيمّو ت': 'بيموّت', 'الشجرة': 'الشجرة'}
    for a, b in FIXES.items():
        out = out.replace(a, b)
    return out

out = {}
for c in crops:
    if c.get('intro'): continue
    card = next((k for k in (c.get('cardData') or []) if k.get('id') == c.get('guide')), None)
    pdf = (card or {}).get('pdf','')
    out[c['key']] = {'name': c['name'], 'pdf': pdf, 'intro': grab(pdf) if pdf else ''}
json.dump(out, open(OUT,'w',encoding='utf-8'), ensure_ascii=False, indent=1)
for k, v in out.items():
    print(k, '|', len(v['intro']), '|', v['intro'][:160])
