# -*- coding: utf-8 -*-
"""يحط صور المراجع الجديدة (صور amrad-ref-*) على الـ34 صفحة مرض.

بياخد كارت المرض من data/amrad.json (نفس الماب بتاع _build_amrad_disease_pages.py)
وبيستبدل سكشن «صورة المرض» اللي في الصفحة بصور الكارت الحالية (لحد 3 صور)
مع سطر المصدر وسطر «الصورة توضيحية للمرض — من <المحصول>» لو الصورة من محصول تاني.

التشغيل: python3 _apply_amrad_images_to_disease_pages.py [--dry]
"""
import html
import io
import json
import os
import re
import sys

import _build_amrad_disease_pages as B

ROOT = B.ROOT


def figure_block(card):
    imgs = [i for i in (card.get('images') or []) if i and os.path.exists(os.path.join(ROOT, i))]
    if not imgs:
        return ''
    src = html.escape(card.get('img_src') or '')
    note = html.escape(card.get('illus') or '')
    alt = html.escape(card.get('name') or '')
    cells = ''.join(
        '<a href="%s" target="_blank" rel="noopener" style="flex:0 1 420px;max-width:420px">'
        '<img src="%s" alt="%s" loading="lazy" style="display:block;width:100%%;height:230px;object-fit:contain;background:#fff;border:1.5px solid var(--line);border-radius:14px"></a>'
        % (html.escape(i), html.escape(i), alt) for i in imgs[:3])
    cap = ' · '.join([x for x in (src, note) if x])
    return ('<section class="s"><h2>صورة المرض</h2><div style="display:flex;gap:8px;flex-wrap:wrap;justify-content:center">%s</div>'
            '%s</section>' % (cells, ('<p class="muted" style="margin-top:8px">%s</p>' % cap) if cap else ''))


SEC = re.compile(r'<section class="s"><h2>صورة المرض</h2>.*?</section>', re.S)

# الصفحات اللي كارت محصولها ملوش صورة: بناخد صورة توضيحية لنفس المرض من محصول تاني
# (قرار كريم: مسموح، بشرط سطر «الصورة توضيحية للمرض — من <المحصول>» تحت الصورة)
BORROW = {
    'disease-eggplant-1.html': ('القطن', 'أمراض بادرات القطن (موت البادرات)'),
    'disease-eggplant-3.html': ('الحمص', 'الذبول الفيوزاريومي في الحمص'),
    'disease-eggplant-7.html': ('الطماطم', 'العفن الرمادي على الطماطم'),
    'disease-lettuce-1.html': ('القطن', 'أمراض بادرات القطن (موت البادرات)'),
    'disease-lettuce-3.html': ('الطماطم', 'العفن الرمادي على الطماطم'),
    'disease-lettuce-4.html': ('البصل', 'العفن الأبيض'),
    'disease-lettuce-8.html': ('البصل', 'العفن البكتيري الطري في البصل (Bacterial soft rot)'),
    'disease-cucumber-8.html': ('الحمص', 'الذبول الفيوزاريومي في الحمص'),
    'disease-zucchini-1.html': ('القطن', 'أمراض بادرات القطن (موت البادرات)'),
    'disease-zucchini-6.html': ('الجزر', 'العفن الطري البكتيري'),
    'disease-zucchini-7.html': ('البصل', 'العفن الأبيض'),
}


def main():
    dry = '--dry' in sys.argv
    idx = B.card_index(B.load_cards())
    changed = 0
    for fname, cname in B.MAP.items():
        crop = B.CROP_AR[fname.split('-')[1]]
        card = idx.get((crop, B.norm(cname)))
        if not card:
            print('SKIP', fname, 'كارت مش موجود')
            continue
        fig = figure_block(card)
        if not fig and fname in BORROW:
            bcrop, bname = BORROW[fname]
            src = idx.get((bcrop, B.norm(bname)))
            if src:
                fig = figure_block(dict(src, img_src=src.get('img_src') or '',
                                        illus='الصورة توضيحية للمرض — من %s' % bcrop))
        p = os.path.join(ROOT, fname)
        s = io.open(p, encoding='utf-8').read()
        before = s
        if SEC.search(s):
            s = SEC.sub(lambda m: fig, s, count=1)
        elif fig:
            s = s.replace('<section class="s"><h2>الأعراض اللي تشوفها</h2>',
                          fig + '<section class="s"><h2>الأعراض اللي تشوفها</h2>', 1)
        if s != before:
            changed += 1
            if not dry:
                io.open(p, 'w', encoding='utf-8').write(s)
        print(('عدّلت ' if s != before else 'مفيش تغيير ') + fname)
    print('pages changed:', changed)


if __name__ == '__main__':
    main()
