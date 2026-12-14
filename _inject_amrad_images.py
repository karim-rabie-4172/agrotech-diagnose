# -*- coding: utf-8 -*-
"""يحقن صور كروت amrad (من data/amrad.json) في amrad.html وبلوكات المحاصيل.
المطابقة بتربط اسم المرض + المحصول (data-name + data-crop) عشان الأسماء المتكررة بين المحاصيل ماتتلخبطش.
"""
import glob, io, json, os, re, sys

ROOT = os.path.dirname(os.path.abspath(__file__))


def load():
    d = json.load(io.open(os.path.join(ROOT, 'data', 'amrad.json'), encoding='utf-8'))
    cards = []
    for sec in d.get('sections', []):
        cards += sec.get('cards', [])
    return cards


def inject(html, cards, media_cls, btn_cls, src_cls, body_cls, stats):
    for card in cards:
        imgs = [p for p in (card.get('images') or []) if p]
        if not imgs:
            # كارت اتشالت صوره (مراجعة بصرية): بنشيل مربع الصور القديم عشان مايفضلش مسار 404
            name0 = card.get('name') or ''
            crop0 = card.get('crop') or ''
            for mm in re.finditer(r'<article class="[^"]*" data-name="%s"[^>]*>' % re.escape(name0), html):
                if crop0 and 'data-crop=' in mm.group(0) and ('data-crop="%s"' % crop0) not in mm.group(0):
                    continue
                se = html.find('</article>', mm.end())
                seg = html[mm.end():se]
                seg2 = re.sub(r'<div class="%s">.*?</div>' % media_cls, '', seg, count=1, flags=re.S)
                if seg2 != seg:
                    html = html[:mm.end()] + seg2 + html[se:]
                    stats['injected'] += 1
                break
            continue
        name = card.get('name') or ''
        crop = card.get('crop') or ''
        pat = re.compile(r'<article class="[^"]*" data-name="%s"(?: data-crop="%s")?[^>]*>'
                         % (re.escape(name), re.escape(crop)))
        m = pat.search(html)
        if not m:
            stats['missing'] += 1
            continue
        # لو فيه أكتر من كارت بنفس الاسم، اختار اللي crop بتاعه مطابق
        best = None
        for mm in re.finditer(r'<article class="[^"]*" data-name="%s"[^>]*>' % re.escape(name), html):
            tag = mm.group(0)
            if crop and ('data-crop="%s"' % crop) in tag:
                best = mm
                break
        m = best or m
        seg_start = m.end()
        seg_end = html.find('</article>', seg_start)
        seg = html[seg_start:seg_end]
        cur = re.findall(r'data-full="([^"]+)"', seg) or re.findall(r'<img[^>]+src="(images/[^"]+)"', seg)
        if cur == imgs and (card.get('img_src') or '') in seg and (not card.get('illus') or card['illus'] in seg):
            stats['already'] += 1
            continue
        media = ''.join(
            '<button type="button"%s data-full="%s" aria-label="تكبير الصورة"><img src="%s" alt="%s"></button>'
            % (' class="am-z"' if btn_cls else '', p, p, name) for p in imgs)
        src = '<p class="%s">%s</p>' % (src_cls, card.get('img_src') or '')
        if card.get('illus'):
            src += '<p class="am-illus">%s</p>' % card['illus']
        if media_cls in seg:
            seg = re.sub(r'<p class="%s">.*?</p>' % re.escape(src_cls), '', seg)
            seg = re.sub(r'<p class="am-illus">.*?</p>', '', seg)
            a = seg.find('<div class="%s">' % media_cls)
            b = seg.find('</div>', a) + len('</div>')
            rest = seg[b:]
            rest = re.sub(r'<p class="%s">.*?</p>' % re.escape(src_cls), '', rest, flags=re.S)
            rest = re.sub(r'<p class="am-illus">.*?</p>', '', rest, flags=re.S)
            newseg = seg[:a] + '<div class="%s">%s</div>%s' % (media_cls, media, src) + rest
        else:
            newseg = seg.replace('<div class="%s">' % body_cls,
                                 '<div class="%s">%s</div>%s<div class="%s">' % (media_cls, media, src, body_cls), 1)
        html = html[:seg_start] + newseg + html[seg_end:]
        stats['injected'] += 1
    return html


BADGE_FIX = {"مرض الفطرية": "مرض فطري", "مرض البكتيرية": "مرض بكتيري",
             "مرض الفيروسية": "مرض فيروسي", "النيماتودا": "نيماتودا", "أخرى": "غير مصنّف"}


def fix_badges(s):
    for bad, good in BADGE_FIX.items():
        s = s.replace('class="am-b k">%s<' % bad, 'class="am-b k">%s<' % good)
    return s


def main():
    cards = load()
    st = {'injected': 0, 'already': 0, 'missing': 0}
    p = os.path.join(ROOT, 'amrad.html')
    s = io.open(p, encoding='utf-8').read()
    s2 = inject(s, cards, 'fg-media', False, 'fg-src', 'fg-body', st)
    io.open(p, 'w', encoding='utf-8').write(s2)
    print('amrad.html injected:', st['injected'], 'already:', st['already'], 'missing card:', st['missing'])
    st2 = {'injected': 0, 'already': 0, 'missing': 0}
    for f in glob.glob(os.path.join(ROOT, 'amrad-crop-*.html')):
        s = io.open(f, encoding='utf-8').read()
        cm = re.search(r'<span class="am-b"[^>]*>([^<]+)</span>', s)
        page_crop = cm.group(1).strip() if cm else ''
        page_cards = [c for c in cards if not page_crop or c.get('crop') == page_crop]
        s2 = inject(s, page_cards, 'am-media', True, 'am-src', 'am-body', st2)
        if s2 != s:
            io.open(f, 'w', encoding='utf-8').write(s2)
    print('crop blocks injected:', st2['injected'], 'already:', st2['already'], 'missing:', st2['missing'])


if __name__ == '__main__':
    main()
