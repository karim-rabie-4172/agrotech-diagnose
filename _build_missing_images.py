#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يبني missing-images.html من data/amrad.json — كل كارت من غير صورة، مجمّع بالمحصول.
بيتنادى أوتوماتيك في .github/workflows/pages.yml مع باقي الـbuild.
"""
import io, json, re, html
from collections import OrderedDict

DATA = 'data/amrad.json'
OUT = 'missing-images.html'
SITE = 'https://karim-rabie-4172.github.io/agrotech-diagnose/'

KIND_CLASS = {
    'مرض فطري': 'k-fungal',
    'مرض بكتيري': 'k-bact',
    'فيروس': 'k-viral',
    'مرض فيروسي': 'k-viral',
    'فيتوبلازما': 'k-viral',
    'نيماتودا': 'k-nem',
    'غير مصنّف': 'k-other',
}
KIND_ORDER = ['مرض فطري', 'مرض بكتيري', 'فيروس', 'مرض فيروسي', 'فيتوبلازما', 'نيماتودا', 'غير مصنّف']


def esc(s):
    return html.escape(str(s if s is not None else ''), quote=True)


def build():
    d = json.load(io.open(DATA, encoding='utf-8'))
    cards = [c for s in d['sections'] for c in s['cards']]

    per_crop = OrderedDict()
    for c in cards:
        crop = (c.get('crop') or '').strip() or 'غير محدد'
        row = per_crop.setdefault(crop, {'total': 0, 'missing': []})
        row['total'] += 1
        if not (c.get('images') or []):
            row['missing'].append({
                'name': (c.get('name') or '').strip(),
                'kind': (c.get('kind') or 'غير مصنّف').strip(),
            })

    crops = [(k, v) for k, v in per_crop.items() if v['missing']]
    total_missing = sum(len(v['missing']) for _, v in crops)
    total_cards = len(cards)

    def sort_key(item):
        k, v = item
        return (-len(v['missing']), k)

    crops.sort(key=sort_key)

    blocks = []
    for crop, v in crops:
        rows = []
        for m in sorted(v['missing'], key=lambda x: (KIND_ORDER.index(x['kind']) if x['kind'] in KIND_ORDER else 99, x['name'])):
            rows.append(
                '<div class="mi-row" data-s="{s}">'
                '<b class="mi-name">{name}</b>'
                '<span class="mi-kind {kc}">{kind}</span>'
                '</div>'.format(
                    s=esc(m['name'] + ' ' + crop),
                    name=esc(m['name']),
                    kc=KIND_CLASS.get(m['kind'], 'k-other'),
                    kind=esc(m['kind']),
                )
            )
        blocks.append(
            '<section class="mi-crop" data-crop="{crop}" data-s="{cs}">'
            '<div class="mi-head"><h2>{crop}</h2>'
            '<span class="mi-chip">{n} ناقص من {t}</span></div>'
            '<div class="mi-rows">{rows}</div>'
            '</section>'.format(
                crop=esc(crop),
                cs=esc(crop),
                n=len(v['missing']),
                t=v['total'],
                rows=''.join(rows),
            )
        )

    kind_totals = OrderedDict()
    for _, v in crops:
        for m in v['missing']:
            kind_totals[m['kind']] = kind_totals.get(m['kind'], 0) + 1
    chips = ''.join(
        '<a href="#" class="mi-f" data-kind="{k}">{k} <em>{n}</em></a>'.format(k=esc(k), n=n)
        for k, n in sorted(kind_totals.items(), key=lambda x: -x[1])
    )

    page = TEMPLATE.format(
        site=SITE,
        total_missing=total_missing,
        total_cards=total_cards,
        crop_count=len(crops),
        chips=chips,
        blocks='\n'.join(blocks),
        updated=esc(d.get('updated') or ''),
    )
    io.open(OUT, 'w', encoding='utf-8').write(page)
    print('missing-images.html: %d كارت ناقص من %d، %d محصول' % (total_missing, total_cards, len(crops)))


def patch_amrad():
    """يحط لينك الصفحة في amrad.html مرة واحدة (idempotent)."""
    try:
        src = io.open('amrad.html', encoding='utf-8').read()
    except IOError:
        return
    if 'missing-images.html' in src:
        return
    m = re.search(r'(<div class="crop-index">)(.*?)(</div>)', src, re.S)
    if not m:
        print('amrad.html: مفيش crop-index، اللينك مااتحطش')
        return
    link = '<a href="missing-images.html">كروت من غير صورة</a>'
    src = src[:m.end(2)] + link + src[m.end(2):]
    io.open('amrad.html', 'w', encoding='utf-8').write(src)
    print('amrad.html: اللينك اتضاف')


TEMPLATE = u"""<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>كروت من غير صورة — أمراض المحاصيل | اجرو تيك جروب</title>
<meta name="description" content="كل كروت أمراض المحاصيل اللي لسه من غير صورة، مجمّعة بالمحصول: اسم المرض ونوعه وعداد الناقص من إجمالي كروت المحصول. م. كريم ربيع، مكافحة آفات.">
<link rel="canonical" href="{site}missing-images.html">
<meta name="theme-color" content="#0b2e22">
<link rel="icon" href="/agrotech-diagnose/favicon-2026.ico?v=570" sizes="any">
<link rel="stylesheet" href="fonts/cairo.css?v=567">
<link rel="stylesheet" href="styles.css?v=567">
<style>
.mi-main{{max-width:1180px;margin:0 auto;padding:22px 16px 60px}}
.mi-bar{{position:sticky;top:0;z-index:5;background:rgba(247,244,236,.96);backdrop-filter:blur(6px);border-bottom:1px solid #e3ddca;padding:10px 0;margin:0 0 16px;display:flex;gap:10px;align-items:center;flex-wrap:wrap}}
.mi-bar input{{flex:1 1 240px;min-width:0;border:1.5px solid #dcd7c6;border-radius:999px;padding:10px 16px;font:inherit;font-size:14px;background:#fff;color:#0b2e22}}
.mi-bar input:focus{{outline:2px solid #c8a24a;outline-offset:1px}}
.mi-stat{{font-size:13px;font-weight:800;color:#14503a;background:#eef3ea;border-radius:999px;padding:8px 14px;white-space:nowrap}}
.mi-main .crop-index a.mi-f{{font-size:12.5px;font-weight:800;color:#0b2e22;background:#fff;border:1px solid #cfe0d0;border-radius:999px;padding:6px 12px;text-decoration:none}}
.mi-main .crop-index a.mi-f em{{font-style:normal;color:#8a6d1f;margin-inline-start:5px}}
.mi-main .crop-index a.mi-f:hover{{background:#eef3ea}}
.mi-main .crop-index a.mi-f[aria-pressed="true"]{{background:#0b2e22;color:#fff;border-color:#0b2e22}}
.mi-main .crop-index a.mi-f[aria-pressed="true"] em{{color:#e6cd8d}}
.mi-crop{{background:#fff;border:1px solid #e3e0d3;border-radius:16px;margin:0 0 14px;overflow:hidden;padding:0}}
.mi-head{{display:flex;align-items:center;gap:10px;padding:12px 14px;background:#0b2e22;color:#fff}}
.mi-head h2{{margin:0;font-size:16px;font-weight:900;flex:1;color:#fff !important}}
.mi-chip{{font-size:12px;font-weight:900;background:rgba(230,205,141,.18);border:1px solid rgba(230,205,141,.4);color:#f2ecdc;border-radius:999px;padding:4px 11px;white-space:nowrap}}
.mi-rows{{display:grid;grid-template-columns:repeat(auto-fill,minmax(280px,1fr));gap:0}}
.mi-row{{display:flex;align-items:center;gap:8px;padding:9px 14px;border-bottom:1px solid #f0ecdf;font-size:13.5px}}
.mi-name{{flex:1;color:#1f2a24;line-height:1.45;font-weight:700}}
.mi-kind{{font-size:11px;font-weight:900;border-radius:999px;padding:2px 9px;white-space:nowrap}}
.k-fungal{{background:#fbf3dd;color:#7a4a12}}
.k-bact{{background:#fdeaea;color:#8a2b2b}}
.k-viral{{background:#f3ecfa;color:#5b2a86}}
.k-nem{{background:#eaf5ee;color:#1f5f3a}}
.k-other{{background:#eee;color:#4a4a4a}}
.mi-row[hidden],.mi-crop[hidden]{{display:none !important}}
.mi-empty{{padding:26px 14px;text-align:center;color:#6b7a70;font-size:14px}}
.mi-note{{font-size:12.5px;color:#6b7a70;margin:0 0 14px}}
@media (max-width:520px){{.mi-row{{font-size:13px;padding:8px 11px}}}}
</style>
</head>
<body>
<header>
  <div class="wrap nav">
    <a class="brand" href="index.html">
      <img class="brand-logo" src="images/brand/logo-2026-group.jpg" alt="اجرو تيك جروب" width="88" height="88" decoding="async"><span class="brand-name"><b>اجرو تيك</b> جروب</span>
    </a>
    <div class="nav-right">
      <a class="nav-cta" href="amrad.html">أمراض المحاصيل</a>
      <a class="nav-cta" href="crops.html">المحاصيل</a>
      <a class="nav-cta" href="index.html">الرئيسية</a>
    </div>
  </div>
</header>

<div class="page-hero">
  <div class="wrap">
    <p class="kicker">قائمة العمل — الصور الناقصة</p>
    <h1>كروت من غير صورة</h1>
    <p>{total_missing} كارت من {total_cards} على الموقع لسه من غير صورة، في {crop_count} محصول. كل كارت هنا بياناته كاملة (أعراض ومكافحة ومواد فعالة)، الناقص بس الصورة.</p>
    <div class="crop-index"><a href="amrad.html">كل الأمراض</a><a href="gallery.html">مكتبة الصور</a><a href="crops.html">المحاصيل</a></div>
  </div>
</div>

<main class="mi-main">
  <div class="mi-bar">
    <input id="mi-q" type="search" placeholder="ابحث باسم المرض أو المحصول…" aria-label="بحث">
    <div class="mi-stat">ظاهر <b id="mi-shown">{total_missing}</b> من <b>{total_missing}</b></div>
  </div>
  <div class="crop-index" style="margin:0 0 16px">{chips}</div>
  <p class="mi-note">مجمّعة بالمحصول، والأكتر نقصاً الأول. العداد جنب كل محصول: كام كارت ناقص من إجمالي كروت المحصول.</p>
  <div id="mi-list">
{blocks}
  </div>
  <p class="mi-empty" id="mi-none" hidden>مفيش نتائج مطابقة.</p>
</main>

<script>
(function(){{
  var q=document.getElementById('mi-q'),list=document.getElementById('mi-list'),
      shown=document.getElementById('mi-shown'),none=document.getElementById('mi-none'),
      crops=[].slice.call(list.querySelectorAll('.mi-crop')),
      rows=[].slice.call(list.querySelectorAll('.mi-row'));
  function norm(s){{
    return String(s||'').replace(/[\\u064B-\\u065F\\u0670\\u06D6-\\u06ED]/g,'')
      .replace(/[أإآٱ]/g,'ا').replace(/ى/g,'ي').replace(/ة/g,'ه').replace(/\\s+/g,' ').trim().toLowerCase();
  }}
  rows.forEach(function(r){{ r.setAttribute('data-n',norm(r.getAttribute('data-s')||r.textContent)); }});
  var kindFilter='';
  function apply(){{
    var t=norm(q.value),n=0;
    rows.forEach(function(r){{
      var ok=(!t||r.getAttribute('data-n').indexOf(t)>-1)&&(!kindFilter||(r.querySelector('.mi-kind')||{{}}).textContent===kindFilter);
      r.hidden=!ok; if(ok)n++;
    }});
    crops.forEach(function(c){{
      c.hidden=![].some.call(c.querySelectorAll('.mi-row'),function(r){{return !r.hidden;}});
    }});
    shown.textContent=n; none.hidden=n>0;
  }}
  q.addEventListener('input',apply);
  [].forEach.call(document.querySelectorAll('.mi-f'),function(a){{
    a.addEventListener('click',function(e){{
      e.preventDefault();
      var k=a.getAttribute('data-kind');
      kindFilter=(kindFilter===k)?'':k;
      [].forEach.call(document.querySelectorAll('.mi-f'),function(x){{
        x.setAttribute('aria-pressed',(x===a&&kindFilter)?'true':'false');
      }});
      apply();
    }});
  }});
}})();
</script>
</body>
</html>
"""


if __name__ == '__main__':
    build()
    patch_amrad()
