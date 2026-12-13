# -*- coding: utf-8 -*-
"""يبني صفحات «أمراض المحاصيل من المراجع» (diseases.html / diseases-2 / diseases-3)
من data/dz.json — كل اللوحات اللي في الداتا تظهر، وفلتر المحاصيل بيتولد من اللوحات نفسها.
"""
import json, io, os, html, math, sys

BASE = os.path.dirname(os.path.abspath(__file__))
PAGES = ['diseases.html', 'diseases-2.html', 'diseases-3.html']

HEAD = u'''<!DOCTYPE html><html lang="ar" dir="rtl"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>أمراض المحاصيل من المراجع — اجرو تيك</title>
<meta name="description" content="لوحات أمراض المحاصيل مقصوصة من كتب المراجع، مع المصدر ورقم الصفحة لكل صورة. إعداد م. كريم ربيع — اجرو تيك.">
<link rel="stylesheet" href="fonts/cairo.css"><link rel="stylesheet" href="dz.css">
</head><body>
<header><div class="wrap"><a href="index.html"><b>اجرو تيك</b> جروب</a>
<nav><a href="index.html">الرئيسية</a> <a href="videos.html">الفيديوهات</a> <a href="guide.html">دليل المبيدات</a> <a href="deficiency.html?v=567">نقص العناصر</a> <a href="images.html?v=568">مكتبة الصور</a> <a href="diseases.html">أمراض من المراجع</a> <a href="amrad.html">أمراض المحاصيل</a></nav></div></header>
<div class="hero"><div class="wrap"><h1>أمراض المحاصيل من المراجع</h1>
<p>لوحات الأمراض زي ما هي مقصوصة من كتب المراجع العالمية (CIMMYT، ICAR، SDSU، OMAF، NMSU، Purdue، CABI)، وكل صورة تحت مصدرها ورقم صفحتها. اضغط أي صورة للتكبير.</p></div></div>
<div class="wrap">
<div class="filters"><select id="fc"><option value="">كل المحاصيل</option>%s</select>
<select id="fk"><option value="">كل الأنواع</option>%s</select>
<input id="fq" placeholder="ابحث باسم المرض…"></div>
<div class="count" id="cnt"></div>
'''

TAIL = u'''
</div>
<div class="pager">%s</div>
</div>
<div id="lb"><img src="" alt=""><div class="cap"></div></div>
<footer>إعداد وتجميع: م. كريم ربيع — مهندس مكافحة آفات · اجرو تيك جروب · الصور من الكتب المذكورة تحت كل لوحة، والحقوق لأصحابها.</footer>
<script src="dz.js"></script></body></html>
'''


def card_html(c):
    ar = html.escape(c.get('ar') or '')
    en = html.escape(c.get('en') or '')
    crop = html.escape(c.get('crop') or '')
    kind = html.escape(c.get('kind') or '')
    book = html.escape(c.get('book') or '')
    page = c.get('page')
    img = c.get('img') or ''
    name_attr = html.escape(((c.get('ar') or '') + ' ' + (c.get('en') or '')).strip())
    cap = u'%s — %s · %s · ص %s' % (ar, crop, book, page)
    cap_js = cap.replace('\\', '\\\\').replace("'", "\\'")
    return (u'<article class="card" data-crop="%s" data-kind="%s" data-name="%s">\n'
            u'<img loading="lazy" src="%s" alt="%s" onclick="openLb(\'%s\',\'%s\')">\n'
            u'<div class="b"><h3>%s<span class="tag">%s</span></h3><p class="en">%s</p>\n'
            u'<p class="meta">%s</p>\n'
            u'<p class="src">المصدر: %s · ص %s</p></div></article>\n'
            % (crop, kind, name_attr, img, ar, img, cap_js, ar, kind, en, crop, book, page))


def main():
    data = json.load(io.open(os.path.join(BASE, 'data', 'dz.json'), encoding='utf-8'))
    cards = data['cards']
    missing = [c['img'] for c in cards if not os.path.exists(os.path.join(BASE, c['img']))]
    if missing:
        sys.exit('صور ناقصة: %s' % missing[:5])

    # ترتيب: المحاصيل بالعدد (الأكثر الأول) وبعدين نوع المرض، عشان الصفحات تبقى متجمعة منطقيًا
    order = {}
    for c in cards:
        order.setdefault(c['crop'], len(order))
    cards = sorted(cards, key=lambda c: (order[c['crop']], c.get('kind') or '', c.get('ar') or ''))

    crop_opts = u''.join(u'<option value="%s">%s</option>' % (html.escape(k), html.escape(k)) for k in order)
    kinds = []
    for c in cards:
        if c.get('kind') and c['kind'] not in kinds:
            kinds.append(c['kind'])
    kind_opts = u''.join(u'<option value="%s">%s</option>' % (html.escape(k), html.escape(k)) for k in kinds)

    n = len(PAGES)
    per = int(math.ceil(len(cards) / float(n)))
    for i, fname in enumerate(PAGES):
        chunk = cards[i * per:(i + 1) * per]
        pager = u''.join(
            u'<a class="%s" href="%s">%d</a>' % ('on' if j == i else '', PAGES[j], j + 1)
            for j in range(n))
        out = HEAD % (crop_opts, kind_opts)
        out += u'<div class="grid">' + u''.join(card_html(c) for c in chunk) + u'</div>'
        out += TAIL % pager
        io.open(os.path.join(BASE, fname), 'w', encoding='utf-8').write(out)
        print(fname, 'cards', len(chunk))


if __name__ == '__main__':
    main()
