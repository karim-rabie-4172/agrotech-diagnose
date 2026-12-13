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
    '#deficiency .def-cph-x{display:flex;flex-wrap:wrap;gap:4px;padding:5px 6px 0}'
    '#deficiency .def-cph-x a{display:block}'
    '#deficiency .def-cph-x img{width:82px;height:62px;object-fit:cover;border-radius:8px;border:1px solid #dcd7c6;background:#efe9d8}'
    '#deficiency .def-cph figcaption{padding:7px 8px;font-size:11.5px;line-height:1.5;color:#0b2e22}'
    '#deficiency .def-cph figcaption b{display:block;font-size:12.5px;font-weight:900}'
    '#deficiency .def-cph figcaption span{display:block;color:#4b6b57}'
    '#deficiency .def-cph figcaption em{display:block;font-style:normal;color:#8a6d00;font-size:10px;margin-top:2px}'
    '#deficiency .def-ctx{background:#fbf9f1;border-style:dashed}'
    '#deficiency .def-ctag{display:inline-block;background:#facc15;color:#0b2e22;font-weight:900;font-size:10px;border-radius:999px;padding:2px 8px;margin-bottom:5px}'
    '#deficiency .def-ctx figcaption{padding:9px 10px}'
    '#deficiency .def-ctx span{display:block;margin-top:4px}'
    '#deficiency .def-ctx .def-ck{color:#0b2e22;font-weight:700}'
    '#deficiency .def-ctx .def-cw{color:#2f6b3a}'
    '#deficiency .def-cmore{display:inline-block;background:#0b2e22;color:#f4e4b6;font-weight:900;text-decoration:none;border-radius:999px;padding:10px 18px;font-size:13px}'
    '#deficiency .def-cnote{margin:0 0 10px;font-size:12.5px;line-height:1.8;color:#4b6b57;font-weight:700}'
)


def load(path=None):
    path = path or os.path.join(ROOT, 'data', 'crop-deficiency.json')
    try:
        return json.load(io.open(path, encoding='utf-8'))
    except Exception:
        return dict(crops={})


def load_text(path=None):
    path = path or os.path.join(ROOT, 'data', 'crop-deficiency-text.json')
    try:
        return json.load(io.open(path, encoding='utf-8')).get('crops', {})
    except Exception:
        return dict()


ORDER = ['N', 'P', 'K', 'Mg', 'S', 'Ca', 'Fe', 'Mn', 'Zn', 'Cu', 'B', 'Mo']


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


def strip_src_prefix(c):
    t = clean_credit(c)
    for pre in ('المصدر:', 'المصدر :', 'Source:'):
        if t.startswith(pre):
            t = t[len(pre):].strip()
    return t


def text_cards(key):
    """كروت نصية للعناصر اللي مفيش لها صورة موثقة على المحصول ده."""
    node = load_text().get(key)
    if not node:
        return []
    out = []
    for it in node.get('items', []):
        key_line = ' · '.join(it.get('key') or [])
        sym_line = ' · '.join(it.get('sym') or [])
        treat_line = ' · '.join(it.get('treat') or [])
        out.append(
            '<figure class="def-cph def-ctx" id="tx-%s-%s">'
            '<figcaption>'
            '<span class="def-ctag">كارت نصي — مفيش صورة موثقة</span>'
            '<b>%s (%s)</b>'
            '%s%s%s'
            '<em>المصدر: %s</em>'
            '<em>الأعراض والعلاج من '
            '<a href="deficiency.html#%s" style="color:#8a6d00">صفحة نقص العناصر</a></em>'
            '</figcaption></figure>' % (
                esc(key), esc(it['el']), esc(it.get('el_name', it['el'])), esc(it['el']),
                ('<span class="def-ck">مفتاح: %s</span>' % esc(key_line)) if key_line else '',
                ('<span>الأعراض: %s</span>' % esc(sym_line)) if sym_line else '',
                ('<span class="def-cw">العلاج: %s</span>' % esc(treat_line)) if treat_line else '',
                esc(strip_src_prefix(it.get('src')) or node.get('name', '')), esc(it['el'])))
    return out


def crop_meta(key):
    """اسم المحصول وقسمه من data/crops.json."""
    try:
        crops = json.load(io.open(os.path.join(ROOT, 'data', 'crops.json'), encoding='utf-8'))
        c = next((x for x in crops if x.get('key') == key), None)
        return (c or {}).get('name', key), (c or {}).get('section', '')
    except Exception:
        return key, ''


def crop_section(key, data=None):
    """HTML السكشن: صور لو موجودة + كروت نصية للباقي. فاضي لو مفيش أي حاجة."""
    data = data if data is not None else load()
    node = (data.get('crops') or {}).get(key)
    if not node:
        name, section = crop_meta(key)
        node = dict(name=name, section=section, items=[])
    items = node.get('items') or []
    if not items and not text_cards(key):
        return ''
    els = []
    for it in items:
        if it['el'] not in els:
            els.append(it['el'])
    items = sorted(items, key=lambda it: (ORDER.index(it['el']) if it['el'] in ORDER else 99))
    if items:
        first = items[0]['el']
    else:
        _tx = (load_text().get(key) or {}).get('items') or [{}]
        first = _tx[0].get('el') or 'all'
    cards = []
    for it in items:
        sym = it.get('sym') or ''
        if sym == it.get('el_name'):
            sym = ''
        extra = it.get('extra') or []
        thumbs = ''.join(
            '<a href="%s" data-zoom="1" title="%s"><img src="%s" alt="%s" loading="lazy" decoding="async"></a>' % (
                esc(x['img']), esc(clean_credit(x.get('credit'))), esc(x['img']),
                esc(x.get('alt') or it.get('alt') or ''))
            for x in extra)
        cards.append(
            '<figure class="def-cph%s">' % (' def-cph-bk' if it.get('book') else '') + 
            '<a href="%s" data-zoom="1" aria-label="تكبير صورة نقص %s على %s">'
            '<img src="%s" alt="%s" loading="lazy" decoding="async"></a>'
            '%s'
            '<figcaption><b>%s (%s)</b>%s<em>%s</em>%s</figcaption>'
            '</figure>' % (
                esc(it['img']), esc(it['el_name']), esc(node['name']),
                esc(it['img']), esc(it.get('alt') or ('نقص %s على %s' % (it['el_name'], node['name']))),
                ('<div class="def-cph-x">%s</div>' % thumbs) if thumbs else '',
                esc(it['el_name']), esc(it['el']),
                ('<span>%s</span>' % esc(sym)) if sym else '',
                esc(clean_credit(it.get('credit'))),
                ('<em>+%s صورة إضافية فوق</em>' % ar(len(extra))) if extra else ''))
    cards.extend(text_cards(key))
    n_tx = len(cards) - len(items)
    n_ph = len(items)
    _txs = plural(n_tx, 'كارت نصي واحد', 'كارتين نصيين', 'كروت نصية', 'كارت نصي')
    _phs = plural(n_ph, 'صورة واحدة موثقة', 'صورتين موثقتين', 'صور موثقة', 'صورة موثقة')
    head = 'نقص العناصر على %s — %s' % (
        esc(node['name']), (_phs + ' + ' + _txs) if (n_ph and n_tx) else (_phs if n_ph else _txs))
    total = len(items) + n_tx
    if not items:
        parts = plural(n_tx, 'كارت نصي واحد', 'كارتين نصيين', 'كروت نصية', 'كارت نصي')
    elif n_tx:
        parts = '%s بصور موثقة و%s' % (ar(len(items)), plural(n_tx, 'كارت نصي واحد', 'كارتين نصيين', 'كروت نصية', 'كارت نصي'))
    else:
        parts = '%s بصور موثقة' % ar(len(items))
    link = '<a href="deficiency.html" style="color:#2f6b3a;font-weight:900">نقص العناصر</a>'
    if not items:
        lead = ('%s على %s: %s. مفيش صور موثقة لنقص العناصر على المحصول ده، فكل كارت فيه مفتاح '
                'التشخيص والأعراض والعلاج من صفحة %s، والمصدر تحت كل كارت.' % (
                    plural(total, 'عنصر واحد', 'عنصرين', 'عناصر', 'عنصر'), esc(node['name']), parts, link))
    else:
        lead = ('%s على %s: %s. صور من صفحة %s ولوحات من أدلة إرشادية، وتحت كل صورة أو كارت '
                'اسم العنصر والشرح والمصدر. الربط بين العنصر والمحصول من صفحات الصور وأقسام '
                'الكتب نفسها، مفيش حاجة مضافة من عندنا.' % (
                    plural(total, 'عنصر واحد', 'عنصرين', 'عناصر', 'عنصر'), esc(node['name']), parts, link))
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
