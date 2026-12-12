#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""صفحات مجاميع HRAC / FRAC / IRAC: صفحة رئيسية لكل نظام + صفحة لكل مجموعة."""
import io, json, os, re, html

_CAND = {
    'HRAC': ('data/groups-hrac.json', '/downloads/groups-hrac-2026-3619cd47.json'),
    'FRAC': ('data/groups-frac.json', '/downloads/groups-frac-2026-05e91d79.json'),
    'IRAC': ('data/groups-irac.json', '/downloads/groups-irac-2026-ad7e9dd2.json'),
}
SRC = {k: (a if os.path.exists(a) else b) for k, (a, b) in _CAND.items()}
ACCENT = {'HRAC': '#2f6d3a', 'FRAC': '#1f4e79', 'IRAC': '#8a4b1e'}
TITLE = {'HRAC': 'مجاميع HRAC — مقاومة الحشائش', 'FRAC': 'مجاميع FRAC — مقاومة الفطريات',
         'IRAC': 'مجاميع IRAC — مقاومة الحشرات والأكاروس'}


def esc(x):
    return html.escape(str(x if x is not None else ''))


AR = str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩')


def ar(n):
    return str(n).translate(AR)


def is_reg(g):
    if 'registered' in g:
        return bool(g.get('registered'))
    return bool(g.get('trade_names') or g.get('products_count'))


def reg_badge(g):
    if is_reg(g):
        return '<span class="badge ok">مسجّل في التوصيات ٢٠٢٦</span>'
    return '<span class="badge no">مفيش مستحضر مسجّل في مصر</span>'


def slug(code):
    return re.sub(r'[^a-z0-9]+', '-', str(code).lower()).strip('-')


def split_crops(crops):
    """يفصل أسماء المحاصيل المدموجة زي «حدائق الفاكهة الحلويات وذات النواه الحجرية»."""
    out = []
    for c in crops or []:
        c = str(c).strip()
        if len(c) > 30 and ' و' in c:
            out.extend([p.strip() for p in re.split(r'\s+و(?=\S)', c) if p.strip()])
        else:
            out.append(c)
    seen, res = set(), []
    for c in out:
        if c and c not in seen:
            seen.add(c)
            res.append(c)
    return res


CSS = '''
*{box-sizing:border-box}
body{margin:0;background:#f7f4ec;color:#0b2e22;font-family:Cairo,system-ui,-apple-system,"Segoe UI",sans-serif;line-height:1.75}
a{color:inherit}
.w{max-width:900px;margin:0 auto;padding:0 14px}
header{background:#0b2e22;color:#f4e4b6;padding:11px 0}
header .w{display:block}
header b{display:block;font-size:15px;color:#fff;margin-bottom:7px;white-space:nowrap}
header nav{display:flex;flex-wrap:wrap;gap:6px}
header nav a{color:#f4e4b6;font-weight:800;font-size:11.5px;text-decoration:none;border:1.5px solid #2c5a48;border-radius:999px;padding:5px 10px}
h1{font-size:22px;margin:18px 0 4px;line-height:1.4}
.sub{color:#5d6f64;font-size:13.5px;margin:0 0 14px}
.grid{display:grid;grid-template-columns:minmax(0,1fr);gap:10px}
@media(min-width:680px){.grid{grid-template-columns:1fr 1fr}}
.card{display:flex;gap:11px;background:#fff;border:1.5px solid #e3ddcc;border-radius:16px;padding:11px;text-decoration:none}
.code{flex:0 0 54px;height:54px;border-radius:12px;color:#fff;display:flex;align-items:center;justify-content:center;font-weight:900;font-size:17px}
.cb{min-width:0;flex:1}
.cb b{display:block;font-size:14.5px;margin-bottom:2px}
.cb p{margin:0 0 3px;font-size:12px;color:#4d6156}
.thumb{width:100%;height:auto;max-height:220px;object-fit:contain;background:#f4f1e6;border-radius:12px;display:block;margin:10px 0 6px}
.credit{font-size:11px;color:#6b7a70;margin:0 0 10px}
.credit a{color:#2f6d3a}
.blk{background:#fff;border:1.5px solid #e3ddcc;border-radius:16px;padding:12px 14px;margin:0 0 10px}
.blk h2{margin:0 0 6px;font-size:14px;color:#2c5a48}
.chips{display:flex;flex-wrap:wrap;gap:6px;margin:0}
.chips span{background:#eef3ea;border:1px solid #dbe6db;border-radius:999px;padding:4px 11px;font-size:12.5px;font-weight:700}
table{width:100%;border-collapse:collapse;font-size:12.5px}
th,td{text-align:right;padding:7px 8px;border-bottom:1px solid #eee8d8}
th{background:#f4f1e6;font-weight:900}
.badge{display:inline-block;margin-inline-end:5px;border-radius:999px;padding:3px 11px;font-size:12px;font-weight:900}
.hi{background:#fbe4e0;color:#8a2b1e}.mid{background:#fbf3e2;color:#8a5b1e}.lo{background:#e7efe7;color:#2c5a48}
footer{background:#0b2e22;color:#f4e4b6;padding:18px 0;font-size:12.5px;text-align:center;margin-top:26px}
footer b{color:#fff}
.note{font-size:12.5px;color:#4d6156}
.fbtn{background:#fff;border:1.5px solid #e3ddcc;border-radius:999px;padding:6px 12px;font-family:inherit;font-weight:800;font-size:12px;color:#0b2e22;margin:0 0 10px 0;cursor:pointer}
.fbtn.on{background:#0b2e22;color:#f4e4b6;border-color:#0b2e22}
.card[hidden]{display:none}
.ok{background:#eef3ea;color:#2c5a48}.no{background:#f1efe7;color:#7a6b4d}
'''

HEAD = '''<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>%s — اجرو تيك جروب</title>
<meta name="description" content="%s">
<link rel="manifest" href="/agrotech-diagnose/manifest.json?v=570">
<link rel="icon" href="/agrotech-diagnose/favicon-2026.ico?v=570" sizes="any">
<link rel="icon" type="image/png" sizes="32x32" href="/agrotech-diagnose/icons/agrotech-32-2026.png?v=570">
<link rel="apple-touch-icon" sizes="180x180" href="/agrotech-diagnose/icons/agrotech-180-2026.png?v=570">
<link href="https://fonts.googleapis.com/css2?family=Cairo:wght@400;700;900&display=swap" rel="stylesheet">
<style>%s</style>
</head>
<body>
<header><div class="w"><b>اجرو تيك جروب</b><nav><a href="index.html">الرئيسية</a><a href="hrac.html">HRAC</a><a href="frac.html">FRAC</a><a href="irac.html">IRAC</a><a href="books.html">الكتب</a></nav></div></header>
'''

FOOT = '<footer><div class="w">اجرو تيك جروب — <b>م. كريم ربيع</b></div></footer>\n</body>\n</html>\n'


def img_block(g, cls='thumb'):
    im = g.get('image') or {}
    f = str(im.get('file') or '')
    p = 'images/weeds/' + f if f else ''
    if not p or not os.path.exists(p):
        return ''
    w = im.get('width') or 0
    h = im.get('height') or 0
    dim = (' width="%s" height="%s" style="max-width:%spx"' % (w, h, w)) if w and h else ''
    cap = 'صورة: %s' % esc(im.get('subject_ar') or '')
    credit = '%s · %s' % (esc(im.get('artist') or 'غير مذكور'), esc(im.get('license') or ''))
    link = im.get('commons_page') or ''
    cl = '<a href="%s" target="_blank" rel="noopener">%s</a>' % (esc(link), credit) if link else credit
    return '<img class="%s" src="%s" alt="%s"%s loading="lazy" decoding="async"><p class="credit">%s — %s</p>' % (
        cls, esc(p), esc(im.get('subject_ar') or ''), dim, cap, cl)


def risk_badge(r):
    r = str(r or '').strip()
    if not r:
        return '<span class="badge mid">خطر المقاومة: غير مصنّف في الملف</span>'
    cls = 'hi' if ('مرتفع' in r or 'عالي' in r) else ('lo' if 'منخفض' in r else 'mid')
    return '<span class="badge %s">خطر المقاومة: %s</span>' % (cls, esc(r))


def img_one(im, cls='thumb'):
    f = str((im or {}).get('file') or '')
    p = 'images/weeds/' + f if f else ''
    if not p or not os.path.exists(p):
        return ''
    w = im.get('width') or 0
    h = im.get('height') or 0
    dim = (' width="%s" height="%s" style="max-width:%spx"' % (w, h, w)) if w and h else ''
    credit = '%s · %s' % (esc(im.get('artist') or 'غير مذكور'), esc(im.get('license') or ''))
    link = im.get('commons_page') or ''
    cl = '<a href="%s" target="_blank" rel="noopener">%s</a>' % (esc(link), credit) if link else credit
    return '<img class="%s" src="%s" alt="%s"%s loading="lazy" decoding="async"><p class="credit">صورة: %s — %s</p>' % (
        cls, esc(p), esc(im.get('subject_ar') or ''), dim, esc(im.get('subject_ar') or ''), cl)


pages = []
for sysname, path in SRC.items():
    d = json.load(io.open(path, encoding='utf-8'))
    groups = d.get('groups') or []
    acc = ACCENT[sysname]
    # ---------- index ----------
    cards = []
    for g in groups:
        fn = 'group-%s-%s.html' % (sysname.lower(), slug(g.get('code')))
        cards.append(
            '<a class="card" href="%s" data-reg="%d"><span class="code" style="background:%s">%s</span>'
            '<span class="cb"><b>%s</b><p>%s</p><p>%s%s</p></span></a>' % (
                fn, 1 if is_reg(g) else 0, acc, esc(g.get('code')), esc(g.get('name_ar')), esc(g.get('name_en')),
                reg_badge(g),
                (risk_badge(g.get('resistance_risk')) if g.get('resistance_risk') else '')))
    nreg = sum(1 for g in groups if is_reg(g))
    filt = ('<div style="margin:0 0 12px"><button class="fbtn on" data-f="all">الكل (%s)</button> '
            '<button class="fbtn" data-f="1">مسجّل في التوصيات ٢٠٢٦ (%s)</button> '
            '<button class="fbtn" data-f="0">مفيش مستحضر مسجّل في مصر (%s)</button></div>') % (
        ar(len(groups)), ar(nreg), ar(len(groups) - nreg))
    js = ("<script>document.querySelectorAll('.fbtn').forEach(function(b){b.onclick=function(){"
          "document.querySelectorAll('.fbtn').forEach(function(x){x.classList.remove('on')});b.classList.add('on');"
          "var f=b.getAttribute('data-f');document.querySelectorAll('.card').forEach(function(c){"
          "c.hidden=(f!=='all'&&c.getAttribute('data-reg')!==f)})}});</script>")
    body = ('<main><div class="w"><h1>%s</h1><p class="sub">%s مجموعة · كل مجموعة بصفحة لوحدها فيها الشرح والمواد الفعالة '
            'والمستحضرات والمحاصيل المستهدفة.<br>المصدر: %s · المستحضرات: %s</p>%s<div class="grid">%s</div>%s</div></main>') % (
        TITLE[sysname], ar(len(groups)),
        esc((d.get('source') or {}).get('name') or ''),
        esc((d.get('products_source') or {}).get('name') or ''),
        filt, ''.join(cards), js)
    page = HEAD % (TITLE[sysname], TITLE[sysname] + ' — كل مجموعة بصفحتها', CSS) + body + FOOT
    fn = '%s.html' % sysname.lower()
    io.open(fn, 'w', encoding='utf-8').write(page)
    pages.append(fn)

    # ---------- one page per group ----------
    for g in groups:
        fn = 'group-%s-%s.html' % (sysname.lower(), slug(g.get('code')))
        crops = split_crops(g.get('registered_crops'))
        targets = g.get('targets') or {}
        tn = targets.get('names_ar') or []
        trades = g.get('trade_names') or []
        tr_rows = ''.join('<tr><td>%s</td><td>%s</td><td>%s %s</td></tr>' % (
            esc(t.get('name')), esc(t.get('active')),
            esc(t.get('concentration') or ''), esc(t.get('form') or '')) for t in trades if isinstance(t, dict))
        blocks = []
        blocks.append('<div class="blk"><h2>إزاي بتشتغل</h2><p class="note">%s</p></div>' % esc(g.get('how_it_works')))
        if g.get('chemical_families_ar') or g.get('chemical_families_en'):
            fam = '<p class="note">%s</p>' % esc(g.get('chemical_families_ar') or '')
            fam += '<p class="credit">%s</p>' % esc('، '.join(g.get('chemical_families_en') or []))
            blocks.append('<div class="blk"><h2>العائلات الكيميائية</h2>%s</div>' % fam)
        ai = g.get('active_ingredients') or []
        if ai:
            blocks.append('<div class="blk"><h2>المواد الفعالة (%s)</h2><div class="chips">%s</div>%s</div>' % (
                ar(len(ai)), ''.join('<span>%s</span>' % esc(a) for a in ai),
                ('<p class="credit">في التوصيات ٢٠٢٦: %s</p>' % esc('، '.join(g.get('active_ingredients_in_2026_book') or [])))
                if g.get('active_ingredients_in_2026_book') else ''))
        if crops:
            blocks.append('<div class="blk"><h2>المحاصيل المسجّلة (%s)</h2><div class="chips">%s</div></div>' % (
                ar(len(crops)), ''.join('<span>%s</span>' % esc(c) for c in crops)))
        if tn:
            blocks.append('<div class="blk"><h2>الأهداف: %s (%s)</h2><div class="chips">%s</div></div>' % (
                esc({'weeds': 'حشائش', 'diseases': 'أمراض', 'pests': 'آفات'}.get(targets.get('type'), '')),
                ar(len(tn)), ''.join('<span>%s</span>' % esc(t) for t in tn)))
        if tr_rows:
            blocks.append('<div class="blk"><h2>المستحضرات المسجّلة (%s من %s)</h2>'
                          '<table><thead><tr><th>الاسم التجاري</th><th>المادة الفعالة</th><th>التركيز</th></tr></thead>'
                          '<tbody>%s</tbody></table>%s</div>' % (
                              ar(len(trades)), ar(g.get('trade_names_total') or len(trades)), tr_rows,
                              '<p class="credit">الأسماء من كتاب التوصيات ٢٠٢٦. المعدل على العبوة أو في جدول المستحضرات.</p>'))
        blocks.append('<div class="blk"><h2>المقاومة والتبديل</h2><p>%s</p><p class="note">%s</p></div>' % (
            risk_badge(g.get('resistance_risk')), esc(g.get('rotation_rule'))))
        if g.get('egypt_note'):
            blocks.append('<div class="blk"><h2>ملاحظة مصر</h2><p class="note">%s</p></div>' % esc(g.get('egypt_note')))
        legacy = g.get('legacy_code')
        sub = esc(g.get('name_en')) + (' · الكود القديم: %s' % esc(legacy) if legacy else '')
        blocks.insert(0, '<div class="blk">%s</div>' % reg_badge(g))
        if not is_reg(g):
            blocks.insert(1, '<div class="blk"><h2>المستحضرات</h2><p class="note">مفيش مستحضر مسجّل للمجموعة دي في '
                             'كتاب التوصيات المعتمدة ٢٠٢٦، فمفيش أسماء تجارية مصرية أو معدلات هنا. الشرح العلمي بس.</p></div>')
        body = ('<main><div class="w"><p class="sub" style="margin-top:14px"><a href="%s.html">%s</a> › %s</p>'
                '<h1>%s — %s</h1><p class="sub">%s</p>%s%s</div></main>') % (
            sysname.lower(), sysname, esc(g.get('code')),
            esc(g.get('code')), esc(g.get('name_ar')), sub,
            img_block(g) + img_block({'image': g.get('image_secondary') or {}}), ''.join(blocks))
        page = HEAD % ('%s %s — %s' % (sysname, g.get('code'), g.get('name_ar')),
                       '%s %s: %s' % (sysname, g.get('code'), g.get('name_ar')), CSS) + body + FOOT
        io.open(fn, 'w', encoding='utf-8').write(page)
        pages.append(fn)

print('pages written:', len(pages))
for p in pages[:6]:
    print('  ', p, os.path.getsize(p))
