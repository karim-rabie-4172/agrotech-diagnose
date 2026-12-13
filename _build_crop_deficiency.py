# -*- coding: utf-8 -*-
"""يبني بيانات «نقص العناصر» لكل محصول من صفحة deficiency.html نفسها.

المصدر الوحيد للربط بين العنصر والمحصول هو صور deficiency.html (اللي راجعها
المحرر ورخصها مسموحة تجارياً) + أسماء المحاصيل من data/crops.json.
مفيش ربط بين عنصر ومحصول بيتكتب باليد هنا.

المخرجات:
  data/crop-deficiency.json  — عناصر كل محصول + الصور والكريدت
  js/deficiency-crops.js     — خريطة اسم المحصول → القسم (لأزرار الفلتر)

التشغيل: python3 _build_crop_deficiency.py
"""
import datetime
import html
import io
import json
import os
import re

ROOT = os.path.dirname(os.path.abspath(__file__)) or '.'


def P(*a):
    return os.path.join(ROOT, *a)


def norm(s):
    s = re.sub(r'[\u064B-\u0652\u0640]', '', str(s or ''))
    return re.sub(r'\s+', ' ', s).strip()


def bare(s):
    # شيل «ال» التعريف من أول كل كلمة: «الفول البلدي» → «فول بلدي»
    return re.sub(r'(^|\s)ال', r'\1', norm(s))


def read(fn):
    return io.open(P(fn), encoding='utf-8').read()


def strip_tags(s):
    return re.sub(r'<[^>]+>', ' ', str(s or ''))


def parse_deficiency():
    """كل كارت عنصر في deficiency.html → العنصر + صوره على المحاصيل.

    بلوكات «من المراجع» (<!-- book:X --> ... <!-- /book:X -->) مستثناة،
    عشان لوحات الكتب بتتضاف من data/deficiency-book.json ومش تتكرر.
    """
    s = read('deficiency.html')
    s = re.sub(r'<!-- book:[A-Za-z]+ -->.*?<!-- /book:[A-Za-z]+ -->', '', s, flags=re.S)
    arts = re.findall(r'<article class="nut-card" id="([^"]+)">(.*?)</article>', s, re.S)
    out = []
    for eid, body in arts:
        m = re.search(r'<h3>(.*?)</h3>', body, re.S)
        name = norm(strip_tags(m.group(1))) if m else eid
        name = re.sub(r'\(\s*[A-Za-z]{1,2}\s*\)', '', name).strip()
        figs = []
        for fm in re.finditer(r'<figure class="ph">(.*?)</figure>', body, re.S):
            fig = fm.group(1)
            im = re.search(r'<img src="([^"]+)"', fig)
            if not im:
                continue
            am = re.search(r'alt="([^"]*)"', fig)
            cm = re.search(r'<figcaption>(.*?)</figcaption>', fig, re.S)
            cap = cm.group(1) if cm else ''
            bm = re.search(r'<b>(.*?)</b>', cap, re.S)
            crop = norm(strip_tags(bm.group(1))) if bm else ''
            rest = cap[bm.end():] if bm else cap
            cr = re.search(r'<span class="cr">(.*?)</span>', rest, re.S)
            credit = norm(strip_tags(cr.group(1))) if cr else ''
            sym = re.sub(r'<span class="cr">.*?</span>', '', rest, flags=re.S)
            sym = norm(strip_tags(sym))
            sym = re.sub(r'^[\s—–\-·]+', '', sym).strip()
            figs.append(dict(crop=crop, img=im.group(1).split('?')[0],
                             alt=html.unescape(am.group(1)) if am else '',
                             sym=sym, credit=credit))
        out.append(dict(el=eid, name=name, figs=figs))
    return out


EL_AR = dict(N='النيتروجين', P='الفوسفور', K='البوتاسيوم', Mg='الماغنسيوم', S='الكبريت',
             Mn='المنجنيز', Zn='الزنك', Fe='الحديد', Ca='الكالسيوم', B='البورون',
             Cu='النحاس', Mo='الموليبدنم')


def merge_book(data):
    """يضيف لوحات الكتب (data/deficiency-book.json) على نفس المحصول."""
    fn = P('data', 'deficiency-book.json')
    if not os.path.exists(fn):
        return 0
    book = json.load(io.open(fn, encoding='utf-8'))
    n = 0
    for it in book.get('items', []):
        key = it.get('crop')
        node = data['crops'].get(key)
        if not node:
            c = next((x for x in json.load(io.open(P('data', 'crops.json'), encoding='utf-8')) if x['key'] == key), None)
            if not c:
                continue
            node = data['crops'].setdefault(key, dict(name=c['name'], section=c['section'], items=[]))
        page_ar = ''.join('٠١٢٣٤٥٦٧٨٩'[int(d)] for d in str(it['page']))
        el_ar = EL_AR.get(it['el'], it['el'])
        node['items'].append(dict(
            el=it['el'], el_name=el_ar, crop=it.get('crop_ar', ''),
            sym=it.get('sym', ''), img=it['img'],
            alt='نقص %s على %s — من دليل BFS' % (el_ar, it.get('crop_ar', '')),
            credit='المصدر: %s — صفحة %s' % (book['source']['short'], page_ar),
            book=True))
        n += 1
    return n


def find_crop(name, crops):
    """اسم المحصول في الكابشن → مدخل data/crops.json."""
    b = bare(name)
    if not b:
        return None
    exact = [c for c in crops if bare(c['name']) == b]
    if exact:
        return exact[0]
    subs = [c for c in crops if b in bare(c['name']) or bare(c['name']) in b]
    if len(subs) == 1:
        return subs[0]
    return None


def main():
    crops = json.load(io.open(P('data', 'crops.json'), encoding='utf-8'))
    elements = parse_deficiency()

    data = dict(generated=datetime.date.today().isoformat(),
                source='deficiency.html',
                elements=[dict(el=e['el'], name=e['name']) for e in elements],
                crops={}, captions={})
    unmapped = []
    for e in elements:
        for f in e['figs']:
            if not f['crop']:
                unmapped.append((e['el'], f['img']))
                continue
            c = find_crop(f['crop'], crops)
            if not c:
                unmapped.append((e['el'], f['crop']))
                continue
            data['captions'][f['crop']] = c['section']
            data['captions'].setdefault(bare(f['crop']), c['section'])
            node = data['crops'].setdefault(c['key'], dict(name=c['name'], section=c['section'], items=[]))
            node['items'].append(dict(el=e['el'], el_name=e['name'], crop=f['crop'],
                                      sym=f['sym'], img=f['img'], alt=f['alt'],
                                      credit=f['credit']))

    added = merge_book(data)

    # خريطة الأقسام: أسماء المحاصيل كلها كمان (لما صورة جديدة تتحط باسم المحصول الكامل)
    for c in crops:
        data['captions'].setdefault(bare(c['name']), c['section'])

    with io.open(P('data', 'crop-deficiency.json'), 'w', encoding='utf-8') as fh:
        json.dump(data, fh, ensure_ascii=False, indent=1)

    js = ['/* مولّد من _build_crop_deficiency.py — متعدلش باليد */',
          'window.AG_DEF_CAT = %s;' % json.dumps(data['captions'], ensure_ascii=False, sort_keys=True)]
    with io.open(P('js', 'deficiency-crops.js'), 'w', encoding='utf-8') as fh:
        fh.write('\n'.join(js) + '\n')

    print('لوحات كتب اتضافت: %d' % added)
    print('محاصيل ليها نقص موثق: %d' % len(data['crops']))
    for k, v in data['crops'].items():
        els = []
        for it in v['items']:
            if it['el_name'] not in els:
                els.append(it['el_name'])
        print('  %-14s %-16s %-6s %d صورة — %s' % (k, v['name'], v['section'], len(v['items']), '، '.join(els)))
    if unmapped:
        print('مش لاقي لها محصول في crops.json: %s' % unmapped)


if __name__ == '__main__':
    main()
