# -*- coding: utf-8 -*-
"""بلوك «نقص العناصر» لصفحة المحصول — بيقرا من data/crop-deficiency.json.

بيستخدمه:
  _add_crop_deficiency.py  (باتش للصفحات الموجودة)
  _build_crop_page.py      (لما الصفحة تتبني من جديد)
"""
import html
import io
import json
import os

ROOT = os.path.dirname(os.path.abspath(__file__)) or '.'

MARK_OPEN = '<!-- def-block:crop-deficiency -->'
MARK_CLOSE = '<!-- /def-block:crop-deficiency -->'

CSS = (
    '#deficiency .def-cgrid{column-width:186px;column-gap:9px}'
    '#deficiency .def-cph{margin:0 0 9px;break-inside:avoid;-webkit-column-break-inside:avoid;background:#fff;border:1.5px solid #dcd7c6;border-radius:14px;overflow:hidden;display:flex;flex-direction:column}'
    '#deficiency .def-cph img{width:100%;height:132px;object-fit:cover;display:block;cursor:zoom-in;background:#efe9d8}'
    '#deficiency .def-cph-bk img{height:auto;object-fit:contain;background:#efe9d8}'
    '#deficiency .def-cph figcaption{padding:7px 8px;font-size:11.5px;line-height:1.5;color:#0b2e22}'
    '#deficiency .def-cph figcaption b{display:block;font-size:12.5px;font-weight:900}'
    '#deficiency .def-cph figcaption span{display:block;color:#4b6b57}'
    '#deficiency .def-cph figcaption em{display:block;font-style:normal;color:#8a6d00;font-size:10px;margin-top:2px}'
    '#deficiency .def-cmore{display:inline-block;background:#0b2e22;color:#f4e4b6;font-weight:900;text-decoration:none;border-radius:999px;padding:10px 18px;font-size:13px}'
    '#deficiency .def-cnote{margin:0 0 10px;font-size:12.5px;line-height:1.8;color:#4b6b57;font-weight:700}'
)


def load(path=None):
    path = path or os.path.join(ROOT, 'data', 'crop-deficiency.json')
    try:
        return json.load(io.open(path, encoding='utf-8'))
    except Exception:
        return dict(crops={})


def esc(t):
    return html.escape(str(t or ''))


def ar(n):
    return str(n).translate(str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩'))


def plural(n, one, two, few, many):
    """صيغة الجمع العربي: 1 / 2 / 3-10 / 11+"""
    if n == 1:
        return one
    if n == 2:
        return two
    if 3 <= n <= 10:
        return '%s %s' % (ar(n), few)
    return '%s %s' % (ar(n), many)


def clean_credit(c):
    return (c or '').strip().lstrip('·—–-').strip()


def crop_section(key, data=None):
    """HTML السكشن لو المحصول ليه نقص موثق، وإلا سلسلة فاضية."""
    data = data if data is not None else load()
    node = (data.get('crops') or {}).get(key)
    if not node or not node.get('items'):
        return ''
    items = node['items']
    els = []
    for it in items:
        if it['el'] not in els:
            els.append(it['el'])
    first = items[0]['el']
    cards = []
    for it in items:
        sym = it.get('sym') or ''
        if sym == it.get('el_name'):
            sym = ''
        cards.append(
            '<figure class="def-cph%s">' % (' def-cph-bk' if it.get('book') else '') + 
            '<a href="%s" data-zoom="1" aria-label="تكبير صورة نقص %s على %s">'
            '<img src="%s" alt="%s" loading="lazy" decoding="async"></a>'
            '<figcaption><b>%s (%s)</b>%s<em>%s</em></figcaption>'
            '</figure>' % (
                esc(it['img']), esc(it['el_name']), esc(node['name']),
                esc(it['img']), esc(it.get('alt') or ('نقص %s على %s' % (it['el_name'], node['name']))),
                esc(it['el_name']), esc(it['el']),
                ('<span>%s</span>' % esc(sym)) if sym else '',
                esc(clean_credit(it.get('credit')))))
    head = 'نقص العناصر على %s — %s بصور' % (
        esc(node['name']), plural(len(els), 'عنصر واحد', 'عنصرين', 'عناصر', 'عنصر'))
    lead = ('%s على %s: صور من صفحة <a href="deficiency.html" style="color:#2f6b3a;font-weight:900">نقص العناصر</a>'
            ' ولوحات من دليل BFS. تحت كل صورة اسم العنصر والشرح والمصدر. '
            'الربط بين العنصر والمحصول من صفحات الصور وأقسام الكتب نفسها، '
            'مفيش حاجة مضافة من عندنا.' % (
                plural(len(items), 'صورة واحدة موثقة', 'صورتين موثقتين', 'صور موثقة', 'صورة موثقة'),
                esc(node['name'])))
    return (
        '%s\n<section class="t-sec" id="deficiency"><div class="w">\n'
        '<details class="t-fold" open><summary><span class="num" style="background:#facc15;color:#0b2e22">عناصر</span> %s</summary>'
        '<div class="t-fold-in">\n'
        '<p class="def-cnote">%s</p>\n'
        '<div class="def-cgrid">%s</div>\n'
        '<p style="margin:12px 0 0"><a class="def-cmore" href="deficiency.html#%s">كل العناصر: الأعراض والفرق بينها والعلاج ←</a></p>\n'
        '<style>%s</style>\n'
        '</div></details>\n'
        '</div></section>\n%s' % (
            MARK_OPEN, head, lead, ''.join(cards), esc(first), CSS, MARK_CLOSE))
