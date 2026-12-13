#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""صفحات مجاميع HRAC / FRAC / IRAC: فهرس لكل نظام + صفحة لكل مجموعة (مسجّلة وغير مسجّلة)."""
import io, json, os, re, html

SRC = {'HRAC': 'data/groups-hrac.json', 'FRAC': 'data/groups-frac.json', 'IRAC': 'data/groups-irac.json'}
ACCENT = {'HRAC': '#2f6d3a', 'FRAC': '#1f4e79', 'IRAC': '#8a4b1e'}
TITLE = {'HRAC': 'مجاميع HRAC — مقاومة الحشائش', 'FRAC': 'مجاميع FRAC — مقاومة الفطريات',
         'IRAC': 'مجاميع IRAC — مقاومة الحشرات والأكاروس'}
KIND = {'weeds': 'حشائش', 'diseases': 'أمراض', 'pests': 'آفات'}
AR = str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩')
CREDITS = {}
try:
    CREDITS = json.load(io.open('data/group-image-credits.json', encoding='utf-8'))
except Exception:
    pass
IMGMAP = {}
try:
    IMGMAP = json.load(io.open('data/group-image-map.json', encoding='utf-8'))
except Exception:
    pass


def ar(n):
    return str(n).translate(AR)


def esc(x):
    return html.escape(str(x if x is not None else ''))


def slug(code):
    return re.sub(r'[^a-z0-9]+', '-', str(code).lower()).strip('-')


def split_crops(crops):
    if isinstance(crops, str):
        parts = [p.strip() for p in re.split(r'[،,]', crops) if p.strip()]
    else:
        parts = [str(p).strip() for p in (crops or []) if str(p).strip()]
    out = []
    for c in parts:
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
header b{display:block;font-size:15px;color:#fff;margin-bottom:7px;white-space:nowrap}
header nav{display:flex;flex-wrap:wrap;gap:6px}
header nav a{color:#f4e4b6;font-weight:800;font-size:11.5px;text-decoration:none;border:1.5px solid #2c5a48;border-radius:999px;padding:5px 10px}
h1{font-size:21px;margin:18px 0 4px;line-height:1.45}
.sub{color:#5d6f64;font-size:13.5px;margin:0 0 14px}
.grid{display:grid;grid-template-columns:minmax(0,1fr);gap:10px}
@media(min-width:680px){.grid{grid-template-columns:1fr 1fr}}
.card{display:flex;gap:11px;background:#fff;border:1.5px solid #e3ddcc;border-radius:16px;padding:11px;text-decoration:none}
.card[hidden]{display:none}
.code{flex:0 0 56px;height:56px;border-radius:12px;color:#fff;display:flex;align-items:center;justify-content:center;font-weight:900;font-size:16px;text-align:center;padding:2px}
.cb{min-width:0;flex:1}
.cb b{display:block;font-size:14.5px;margin-bottom:2px}
.cb p{margin:0 0 3px;font-size:12px;color:#4d6156}
.thumb{width:100%;height:auto;max-height:260px;object-fit:contain;background:#f4f1e6;border-radius:12px;display:block;margin:10px 0 6px}
.credit{font-size:11px;color:#6b7a70;margin:0 0 10px}
.credit a{color:#2f6d3a}
.blk{background:#fff;border:1.5px solid #e3ddcc;border-radius:16px;padding:12px 14px;margin:0 0 10px}
.blk h2{margin:0 0 6px;font-size:14px;color:#2c5a48}
.hot{background:#fdf7e6;border-color:#e8d9a8}
.hot h2{color:#7a5b12}
.chips{display:flex;flex-wrap:wrap;gap:6px;margin:0}
.chips span{background:#eef3ea;border:1px solid #dbe6db;border-radius:999px;padding:4px 11px;font-size:12.5px;font-weight:700}
table{width:100%;border-collapse:collapse;font-size:12.5px}
th,td{text-align:right;padding:7px 8px;border-bottom:1px solid #eee8d8}
th{background:#f4f1e6;font-weight:900}
.badge{display:inline-block;margin-inline-end:5px;border-radius:999px;padding:3px 11px;font-size:12px;font-weight:900}
.hi{background:#fbe4e0;color:#8a2b1e}.mid{background:#fbf3e2;color:#8a5b1e}.lo{background:#e7efe7;color:#2c5a48}
.ok{background:#e7efe7;color:#1f4d33}.no{background:#f1efe7;color:#7a6b4d}
footer{background:#0b2e22;color:#f4e4b6;padding:18px 0;font-size:12.5px;text-align:center;margin-top:26px}
footer b{color:#fff}
.note{font-size:12.5px;color:#4d6156}
.fbtn{background:#fff;border:1.5px solid #e3ddcc;border-radius:999px;padding:6px 12px;font-family:inherit;font-weight:800;font-size:12px;color:#0b2e22;cursor:pointer;margin:0 0 8px}
.fbtn.on{background:#0b2e22;color:#f4e4b6;border-color:#0b2e22}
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


def is_reg(g):
    if 'registered' in g:
        return bool(g.get('registered'))
    return bool(g.get('trade_names') or g.get('products_count'))


def reg_badge(g):
    txt = str(g.get('status_ar') or '').strip()
    if not txt:
        txt = 'مسجّل في التوصيات ٢٠٢٦' if is_reg(g) else 'مفيش مستحضر مسجّل في التوصيات ٢٠٢٦'
    return '<span class="badge %s">%s</span>' % ('ok' if is_reg(g) else 'no', esc(txt))


def risk_badge(r):
    r = str(r or '').strip()
    if not r:
        return ''
    cls = 'hi' if ('مرتفع' in r or 'عالي' in r) else ('lo' if 'منخفض' in r else 'mid')
    return '<span class="badge %s">خطر المقاومة: %s</span>' % (cls, esc(r))


def img_one(fn):
    fn = str(fn or '')
    if not fn or not os.path.exists('images/weeds/' + fn):
        return ''
    c = CREDITS.get(fn) or {}
    w, h = c.get('width'), c.get('height')
    if w and w < 700:
        return ''
    dim = (' width="%s" height="%s" style="max-width:%spx"' % (w, h, w)) if w and h else ''
    credit = '%s · %s' % (esc(c.get('artist') or 'غير مذكور'), esc(c.get('license') or ''))
    link = c.get('commons_page') or ''
    cl = '<a href="%s" target="_blank" rel="noopener">%s</a>' % (esc(link), credit) if link else credit
    subj = esc(c.get('subject_ar') or c.get('subject_latin') or '')
    return ('<img class="thumb" src="images/weeds/%s" alt="%s"%s loading="lazy" decoding="async">'
            '<p class="credit">صورة: %s — %s</p>') % (esc(fn), subj, dim, subj, cl)


pages = []
for sysname in ('HRAC', 'FRAC', 'IRAC'):
    d = json.load(io.open(SRC[sysname], encoding='utf-8'))
    groups = d.get('groups') or []
    groups.sort(key=lambda g: (0 if is_reg(g) else 1, str(g.get('code'))))
    acc = ACCENT[sysname]
    nreg = sum(1 for g in groups if is_reg(g))

    # ---------- الفهرس ----------
    cards = []
    for g in groups:
        fn = 'group-%s-%s.html' % (sysname.lower(), slug(g.get('code')))
        name = str(g.get('name_ar') or g.get('name_en') or '')
        cards.append(
            '<a class="card" href="%s" data-reg="%d"><span class="code" style="background:%s">%s</span>'
            '<span class="cb"><b>%s</b><p>%s</p><p>%s%s</p></span></a>' % (
                fn, 1 if is_reg(g) else 0, acc, esc(g.get('code')), esc(name), esc(g.get('name_en') or ''),
                reg_badge(g), risk_badge(g.get('resistance_risk'))))
    filt = ('<div style="margin:0 0 12px"><button class="fbtn on" data-f="all">الكل (%s)</button> '
            '<button class="fbtn" data-f="1">مسجّل في التوصيات ٢٠٢٦ (%s)</button> '
            '<button class="fbtn" data-f="0">مفيش مستحضر مسجّل في مصر (%s)</button></div>') % (
        ar(len(groups)), ar(nreg), ar(len(groups) - nreg))
    js = ("<script>document.querySelectorAll('.fbtn').forEach(function(b){b.onclick=function(){"
          "document.querySelectorAll('.fbtn').forEach(function(x){x.classList.remove('on')});b.classList.add('on');"
          "var f=b.getAttribute('data-f');document.querySelectorAll('.card').forEach(function(c){"
          "c.hidden=(f!=='all'&&c.getAttribute('data-reg')!==f)})}});</script>")
    # زرار تحميل كتاب المرجع (لو الملف موجود في pdf/)
    _refpdf = 'pdf/ref-%s-ar.pdf' % sysname.lower()
    refbtn = ''
    if os.path.exists(_refpdf):
        refbtn = ('<div style="margin:0 0 14px;display:flex;flex-wrap:wrap;gap:8px">'
                  '<a href="%s" download="ref-%s-ar.pdf" style="display:inline-block;background:#0b2e22;color:#f4e4b6;text-decoration:none;border-radius:12px;padding:11px 18px;font-weight:900">تحميل كتاب %s ٢٠٢٦ PDF</a>'
                  '<a href="%s" target="_blank" rel="noopener" style="display:inline-block;background:#fff;color:#0b2e22;border:1.5px solid #0b2e22;text-decoration:none;border-radius:12px;padding:11px 18px;font-weight:900">عرض الكتاب</a></div>') % (
            _refpdf, sysname.lower(), sysname, _refpdf)
    body = ('<main><div class="w"><h1>%s</h1><p class="sub">%s مجموعة · %s مسجّلة في التوصيات و%s ملهاش مستحضر مسجّل. '
            'كل مجموعة بصفحة لوحدها.<br>المصدر: %s · المستحضرات: %s</p>%s%s<div class="grid">%s</div>%s</div></main>') % (
        TITLE[sysname], ar(len(groups)), ar(nreg), ar(len(groups) - nreg),
        esc((d.get('source') or {}).get('name') or ''), esc((d.get('products_source') or {}).get('name') or ''),
        refbtn, filt, ''.join(cards), js)
    fn = '%s.html' % sysname.lower()
    io.open(fn, 'w', encoding='utf-8').write(
        HEAD % (TITLE[sysname], TITLE[sysname] + ' — كل مجموعة بصفحتها', CSS) + body + FOOT)
    pages.append(fn)

    # ---------- صفحة مجموعة ----------
    for g in groups:
        fn = 'group-%s-%s.html' % (sysname.lower(), slug(g.get('code')))
        name = str(g.get('name_ar') or g.get('name_en') or '')
        blocks = []
        blocks.append('<div class="blk">%s%s</div>' % (reg_badge(g), risk_badge(g.get('resistance_risk'))))

        if is_reg(g):
            ta = [str(x) for x in (g.get('top_actives') or []) if str(x).strip()]
            tt = g.get('top_trade_names') or []
            cf = g.get('crop_focus') or {}
            hot = ''
            if ta:
                hot += '<h2>أشهر المواد الفعالة</h2><div class="chips">%s</div>' % ''.join(
                    '<span>%s</span>' % esc(x) for x in ta)
            if tt:
                hot += '<h2 style="margin-top:8px">أشهر الأسماء التجارية</h2><div class="chips">%s</div>' % ''.join(
                    '<span>%s — %s %s</span>' % (esc(t.get('name')), esc(t.get('active')),
                                                 esc(t.get('concentration') or ''))
                    for t in tt if isinstance(t, dict))
            if cf.get('line') or cf.get('crops'):
                hot += ('<h2 style="margin-top:8px">متخصصة على</h2><p class="note">%s</p>'
                        '<div class="chips">%s</div>') % (
                    esc(cf.get('line') or ''), ''.join('<span>%s</span>' % esc(c) for c in (cf.get('crops') or [])))
            if hot:
                blocks.append('<div class="blk hot">%s</div>' % hot)
        else:
            blocks.append('<div class="blk"><h2>المستحضرات</h2><p class="note">مفيش مستحضر مسجّل للمجموعة دي في كتاب '
                          'التوصيات المعتمدة ٢٠٢٦، فمفيش أسماء تجارية مصرية ولا معدلات هنا. الشرح العلمي بس.</p></div>')

        if g.get('how_it_works'):
            blocks.append('<div class="blk"><h2>إزاي بتشتغل</h2><p class="note">%s</p></div>' % esc(g.get('how_it_works')))
        if g.get('chemical_families_ar'):
            blocks.append('<div class="blk"><h2>العائلات الكيميائية</h2><p class="note">%s</p></div>' % esc(g.get('chemical_families_ar')))
        ai = [str(x) for x in (g.get('active_ingredients') or []) if str(x).strip()]
        if ai:
            blocks.append('<div class="blk"><h2>المواد الفعالة (%s)</h2><div class="chips">%s</div></div>' % (
                ar(len(ai)), ''.join('<span>%s</span>' % esc(a) for a in ai)))
        crops = split_crops(g.get('registered_crops'))
        if crops:
            blocks.append('<div class="blk"><h2>المحاصيل المسجّلة (%s)</h2><div class="chips">%s</div></div>' % (
                ar(len(crops)), ''.join('<span>%s</span>' % esc(c) for c in crops)))
        targets = g.get('targets') or {}
        tn = [str(x) for x in (targets.get('names_ar') or []) if str(x).strip()]
        if tn:
            blocks.append('<div class="blk"><h2>الأهداف: %s (%s)</h2><div class="chips">%s</div></div>' % (
                esc(KIND.get(targets.get('type'), '')), ar(len(tn)),
                ''.join('<span>%s</span>' % esc(t) for t in tn)))
        trades = [t for t in (g.get('trade_names') or []) if isinstance(t, dict)]
        if trades:
            rows = ''.join('<tr><td>%s</td><td>%s</td><td>%s %s</td></tr>' % (
                esc(t.get('name')), esc(t.get('active')), esc(t.get('concentration') or ''), esc(t.get('form') or ''))
                for t in trades)
            blocks.append('<div class="blk"><h2>الأسماء التجارية (%s من %s)</h2>'
                          '<table><thead><tr><th>الاسم التجاري</th><th>المادة الفعالة</th><th>التركيز</th></tr></thead>'
                          '<tbody>%s</tbody></table><p class="credit">الأسماء من كتاب التوصيات ٢٠٢٦. المعدل على العبوة أو في جدول المستحضرات.</p></div>' % (
                              ar(len(trades)), ar(g.get('products_count') or len(trades)), rows))
        if g.get('rotation_rule') or g.get('resistance_risk'):
            blocks.append('<div class="blk"><h2>المقاومة والتبديل</h2><p class="note">%s</p></div>' % esc(g.get('rotation_rule') or ''))
        if g.get('egypt_note'):
            blocks.append('<div class="blk"><h2>ملاحظة مصر</h2><p class="note">%s</p></div>' % esc(g.get('egypt_note')))

        imgs = ''.join(img_one(f) for f in (g.get('images') or [])[:2])
        if not imgs:
            m = IMGMAP.get('%s|%s' % (sysname, g.get('code')))
            if m and os.path.exists(str(m.get('src') or '').split('?')[0]):
                _w = 0
                try:
                    from PIL import Image as _I
                    _w = _I.open(str(m.get('src')).split('?')[0]).size[0]
                except Exception:
                    _w = 0
                _dim = (' style="max-width:%dpx"' % _w) if _w else ''
                _subj = '%s على %s' % (m.get('subject') or '', m.get('crop') or '')
                imgs = ('<img class="thumb" src="%s" alt="%s"%s loading="lazy" decoding="async">'
                        '<p class="credit">صورة: %s — %s</p>') % (
                    esc(m.get('src')), esc(_subj), _dim, esc(_subj), esc(m.get('credit') or ''))
        legacy = g.get('legacy_code')
        sub = esc(g.get('name_en') or '') + (' · الكود القديم: %s' % esc(legacy) if legacy else '')
        body = ('<main><div class="w"><p class="sub" style="margin-top:14px"><a href="%s.html">%s</a> › %s</p>'
                '<h1>%s</h1><p class="sub">%s</p>%s%s</div></main>') % (
            sysname.lower(), sysname, esc(g.get('code')), esc(name), sub, imgs, ''.join(blocks))
        io.open(fn, 'w', encoding='utf-8').write(
            HEAD % ('%s %s — %s' % (sysname, g.get('code'), name), '%s %s: %s' % (sysname, g.get('code'), name), CSS) + body + FOOT)
        pages.append(fn)

io.open('/tmp/groups_pages.txt', 'w').write('\n'.join(pages))
print('pages written:', len(pages))
