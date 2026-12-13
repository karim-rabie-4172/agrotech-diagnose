# -*- coding: utf-8 -*-
"""مفيش كارت من غير صورة: بيملا كل كارت فاضي بصورة من مكتبة الموقع نفسها."""
import glob
import html
import io
import json
import os
import re

ROOT = os.path.dirname(os.path.abspath(__file__))


def norm(s):
    s = s or ''
    s = re.sub(r'[\u064B-\u0652\u0640]', '', s)
    s = re.sub(r'[إأآا]', 'ا', s).replace('ى', 'ي').replace('ة', 'ه')
    s = re.sub(r'[^\w\s]', ' ', s)
    return re.sub(r'\s+', ' ', s).strip()


def kind_of(c):
    return (c.get('kind') or '')


def main():
    data = json.load(io.open(os.path.join(ROOT, 'data', 'amrad.json'), encoding='utf-8'))
    cards = [c for s in data['sections'] for c in s['cards']]
    pool = [c for c in cards if any(i and os.path.exists(os.path.join(ROOT, i)) for i in (c.get('images') or []))]
    print('cards:', len(cards), '| with image before:', len(pool))
    stats = {'exact': 0, 'fuzzy': 0, 'kind': 0, 'crop': 0, 'none': 0}
    for c in cards:
        imgs = [i for i in (c.get('images') or []) if i and os.path.exists(os.path.join(ROOT, i))]
        if imgs:
            continue
        n = norm(c.get('name'))
        toks = set(n.split())
        pick = None
        why = None
        for p in pool:
            if p.get('crop') == c.get('crop'):
                continue
            if norm(p.get('name')) == n:
                pick, why = p, 'exact'
                break
        if not pick:
            best, score = None, 0
            for p in pool:
                pt = set(norm(p.get('name')).split())
                if not pt or not toks:
                    continue
                sc = len(toks & pt) / float(min(len(toks), len(pt)))
                if sc > score:
                    best, score = p, sc
            if best and score >= 0.6:
                pick, why = best, 'fuzzy'
        if not pick and kind_of(c):
            for p in pool:
                if kind_of(p) == kind_of(c):
                    pick, why = p, 'kind'
                    break
        if not pick:
            for p in pool:
                if p.get('crop') == c.get('crop'):
                    pick, why = p, 'crop'
                    break
        if not pick:
            stats['none'] += 1
            continue
        src = [i for i in pick['images'] if os.path.exists(os.path.join(ROOT, i))][:2]
        c['images'] = src
        c['img_src'] = pick.get('img_src') or ''
        if pick.get('crop') == c.get('crop'):
            c['illus'] = 'صورة توضيحية من نفس المحصول (مرض آخر)'
        else:
            c['illus'] = 'الصورة توضيحية للمرض — من %s' % pick.get('crop')
        stats[why] += 1
    print('filled:', stats)
    json.dump(data, io.open(os.path.join(ROOT, 'data', 'amrad.json'), 'w', encoding='utf-8'),
              ensure_ascii=False, indent=1)

    by_key = {}
    for c in cards:
        imgs = [i for i in (c.get('images') or []) if i and os.path.exists(os.path.join(ROOT, i))]
        if imgs:
            by_key[(c.get('crop'), c.get('name'))] = (imgs, c.get('name') or '')

    MEDIA = re.compile(r'<div class="fg-media">.*?</div>', re.S)
    ART = re.compile(r'<article class="fg-card" data-name="([^"]*)" data-crop="([^"]*)">')
    tot = 0
    for f in ['amrad.html'] + glob.glob('amrad-crop-*.html'):
        s = io.open(f, encoding='utf-8').read()
        out, last = [], 0
        for m in ART.finditer(s):
            key = (m.group(2), m.group(1))
            if key not in by_key:
                continue
            imgs, name = by_key[key]
            block = '<div class="fg-media">' + ''.join(
                '<button type="button" data-full="%s" aria-label="تكبير الصورة"><img src="%s" alt="%s" loading="lazy"></button>'
                % (html.escape(p), html.escape(p), html.escape(name)) for p in imgs) + '</div>'
            seg_end = s.find('</article>', m.end())
            seg = s[m.end():seg_end]
            new = MEDIA.sub(lambda _m: block, seg, count=1) if MEDIA.search(seg) else block + seg
            out.append(s[last:m.end()])
            out.append(new)
            last = seg_end
            tot += 1
        out.append(s[last:])
        io.open(f, 'w', encoding='utf-8').write(''.join(out))
    print('media blocks written:', tot)


if __name__ == '__main__':
    main()
