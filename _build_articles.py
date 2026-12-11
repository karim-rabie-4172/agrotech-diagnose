#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يبني صفحات المقالات (article-<id>.html) وصفحة فهرس المقالات (articles.html)
من data/daily-articles.json. بيقرا البلوكات المرتبة (blocks) ولو مش موجودة
بيرجع للنص العادي (body)."""
import json, html, os

ROOT = os.path.dirname(os.path.abspath(__file__))
BASE = "https://karim-rabie-4172.github.io/agrotech-diagnose/"
V = "568"
SRC_DEFAULT = "م/ محمد داود"
DEFAULT_SERIES = "مقالات يومية من بيانات الموقع"

SERIES_ORDER = [
    "مجاميع FRAC — آليات التأثير والمقاومة",
    "تانك الرش ومحلول الرش",
    "أمراض النبات والآفات",
    "المكافحة الحيوية",
    "فسيولوجيا النبات",
    "التسميد",
    DEFAULT_SERIES,
]

def esc(s):
    return html.escape(str(s), quote=True)

CSS = """
#art-wrap{max-width:760px;margin:0 auto}
.art-card{background:#fff;border:1px solid #dbe4dd;border-radius:18px;padding:18px 16px;box-shadow:0 6px 20px rgba(11,46,34,.06)}
.art-date{color:#6b7f72;font-size:12.5px;font-weight:700;margin-bottom:6px}
.art-title{font-size:23px;line-height:1.5;font-weight:900;color:#0b2e22;margin:0 0 10px}
.art-chips{display:flex;flex-wrap:wrap;gap:7px;margin:0 0 12px}
.art-chips span{background:#eef4ef;color:#0b2e22;border:1px solid #d5e3d8;border-radius:999px;padding:4px 10px;font-size:12px;font-weight:700}
.art-lead{font-size:16px;line-height:1.9;color:#20402f;background:#f6faf6;border-right:4px solid #c9a227;padding:11px 13px;border-radius:10px;margin:0 0 16px}
.art-h{font-size:18px;font-weight:900;color:#0b2e22;margin:22px 0 8px;display:flex;align-items:center;gap:9px}
.art-h::before{content:"";width:6px;height:19px;border-radius:3px;background:#c8a24a;display:inline-block}
.art-p{font-size:15.5px;line-height:2;margin:0 0 12px;color:#1f2f26}
.art-ul{margin:0 0 14px;padding:0 20px 0 0;font-size:15.5px;line-height:1.95;color:#1f2f26}
.art-ul li{margin:0 0 6px}
.art-tblwrap{overflow-x:auto;margin:6px 0 16px;border:1px solid #e2e9e3;border-radius:12px}
.art-tbl{width:100%;border-collapse:collapse;font-size:13.5px;min-width:520px}
.art-tbl caption{caption-side:top;text-align:right;font-weight:900;color:#0b2e22;font-size:13.5px;padding:10px 12px 6px}
.art-tbl th{background:#0b2e22;color:#fff;padding:8px 10px;text-align:right;font-size:12.5px;font-weight:700}
.art-tbl td{border-top:1px solid #e8eee9;padding:8px 10px;line-height:1.7;color:#2a3a2f;vertical-align:top}
.art-tbl tbody tr:nth-child(even) td{background:#f7faf7}
.art-note{font-size:12.5px;color:#6b7f72;line-height:1.85;margin:14px 0 0;border-top:1px dashed #dbe4dd;padding-top:10px}
.art-links{display:flex;flex-wrap:wrap;gap:8px;margin:6px 0 0}
.art-links a{border:1px solid #cfdccf;background:#fff;color:#0b2e22;padding:8px 12px;border-radius:999px;font-size:13px;text-decoration:none;font-weight:700}
.art-links a:hover{border-color:#2f6b45}
.art-more{margin-top:22px}
.art-more a{display:block;text-decoration:none;color:#0b2e22;background:#fff;border:1px solid #e2e9e3;border-radius:12px;padding:11px 12px;margin-bottom:8px;font-size:14px;line-height:1.6}
.art-more a small{display:block;color:#6b7f72;font-size:11.5px;margin-top:3px}

.pg-wrap{max-width:820px;margin:0 auto}
.pg-grid{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin:0 0 12px}
.pg-crops{display:none;grid-template-columns:repeat(3,1fr);gap:8px;margin:0 0 18px}
.pg-crops.on{display:grid}
.pg-group{background:rgba(11,46,34,.08)}
.pg-group.on{background:#0b2e22;color:#f4f1e6}
.pg-btn{display:block;text-align:center;padding:12px 6px;border-radius:14px;background:rgba(244,241,230,.92);border:1px solid rgba(11,46,34,.14);color:#0b2e22;font-weight:700;font-size:13.5px;line-height:1.5;cursor:pointer;font-family:inherit}
.pg-btn span{display:block;font-weight:400;font-size:10.5px;color:#6b7a72;margin-top:3px}
.pg-group.on span{color:#c9d3cc}
@media(max-width:520px){.pg-grid,.pg-crops{grid-template-columns:repeat(2,1fr)}}
.ser-block{margin:0 0 22px}
.ser-h{font-size:17px;font-weight:900;color:#0b2e22;margin:0 0 10px;display:flex;align-items:center;gap:9px}
.ser-h::before{content:"";width:6px;height:19px;border-radius:3px;background:#c8a24a;display:inline-block}
"""

def head(title, desc, canon, extra_ld=""):
    return f"""<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<script>if("serviceWorker" in navigator){{window.addEventListener("load",function(){{navigator.serviceWorker.register("sw.js?v=567").catch(function(){{}})}})}}</script>
<script src="js/pageface.js?v=567"></script>
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{esc(canon)}">
<meta name="robots" content="index,follow,max-image-preview:large">
<meta property="og:type" content="article">
<meta property="og:site_name" content="اجرو تيك جروب | AgroTech Group">
<meta property="og:locale" content="ar_EG">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{esc(canon)}">
<meta name="theme-color" content="#0b2e22">
<link rel="manifest" href="/agrotech-diagnose/manifest.json">
<link rel="icon" href="/agrotech-diagnose/favicon.ico" sizes="any">
<link rel="icon" type="image/png" sizes="32x32" href="/agrotech-diagnose/icons/agrotech-32.png">
<meta name="apple-mobile-web-app-title" content="اجرو تيك">
<link rel="apple-touch-icon" href="/agrotech-diagnose/icons/agrotech-180.png">
<link rel="stylesheet" href="fonts/cairo.css?v=567">
<link rel="stylesheet" href="styles.css?v=567">
<style>{CSS}</style>
{extra_ld}</head>
<body>
<header>
  <div class="wrap nav">
    <a class="brand" href="index.html?v=567">
      <img class="brand-logo" src="images/brand/logo-2026-group.jpg" alt="اجرو تيك جروب" width="88" height="88" decoding="async"><span class="brand-name"><b>اجرو تيك</b> جروب</span>
    </a>
    <div class="nav-right">
      <a class="nav-cam" href="camera.html?v=567"><svg viewBox="0 0 24 24" stroke-linecap="round" stroke-linejoin="round"><path d="M4 8h3l1.6-2.2h6.8L17 8h3v11H4z"/><circle cx="12" cy="13" r="3.4"/></svg><span>شخّص بالكاميرا</span></a>
      <a class="nav-cta" href="articles.html?v={V}">كل المقالات</a>
      <a class="nav-cta" href="index.html?v=567#contact">تواصل معنا</a>
      <span class="nav-quick"><a href="daily.html?v=567">المقال اليومي</a><a href="actives.html?v=567">المواد الفعالة</a><a href="tank.html?v=567">تانك الرش</a><a href="program.html?v=567">برنامج الرش</a><a href="safety.html?v=567">السلامة والإسعاف</a><a href="sources.html?v=567">المراجع</a></span>
      <a class="wx-btn" id="wx-chip" href="today.html?v=567"><span>طقس اليوم</span><b id="wx-chip-t">—</b></a>
    </div>
  </div>
</header>
<main>
"""

FOOT = """
</main>
<footer>
  <div class="wrap foot">
    <img class="foot-logo" src="images/brand/logo-2026-group.jpg" alt="اجرو تيك جروب" width="34" height="33" loading="lazy" decoding="async">
    <span><b>اجرو تيك جروب</b> <b dir="ltr">AgroTech Group</b> — معًا نحو زراعة أفضل.</span>
    <span>م. كريم ربيع</span>
    <span><a href="crops.html?v=567">فهرس المحاصيل</a> · <a href="diseases-index.html?v=567">فهرس الأمراض</a> · <a href="articles.html?v=568">كل المقالات</a></span>
  </div>
  <span class="site-ver" id="site-ver">v=567</span>
</footer>
<script src="js/agro-search.js?v=567"></script>
<script src="js/defs.js?v=567"></script>
<script src="js/site-widgets.js?v=567" defer></script>
<script src="js/pwa-install.js?v=567" defer></script>
<script src="js/share.js?v=567" defer></script>
<script src="js/splash.js?v=567" defer></script>
<script src="js/visits.js?v=567" defer></script>
<script src="js/quickdrawer.js?v=567" defer></script>
<script src="js/bidi.js?v=567" defer></script>
<script src="js/actives-ar.js?v=567" defer></script>
<script src="js/wx-chip.js?v=567" defer></script>
<script src="js/agro-topsearch.js?v=568" defer></script>
</body>
</html>
"""


AR_MON = ["يناير","فبراير","مارس","أبريل","مايو","يونيو","يوليو","أغسطس","سبتمبر","أكتوبر","نوفمبر","ديسمبر"]
AR_DIG = "٠١٢٣٤٥٦٧٨٩"

def ar_date(iso):
    """2026-12-11 -> ١١ ديسمبر ٢٠٢٦"""
    try:
        y, m, d = iso.split("-")
        return f"{''.join(AR_DIG[int(c)] for c in d)} {AR_MON[int(m)-1]} {''.join(AR_DIG[int(c)] for c in y)}"
    except Exception:
        return iso

def render_blocks(a):
    out = []
    blocks = a.get("blocks")
    if not blocks:
        blocks = [{"t": "p", "x": p} for p in a.get("body", [])]
    for b in blocks:
        t = b.get("t")
        if t == "h":
            out.append(f'<h2 class="art-h">{esc(b["x"])}</h2>')
        elif t == "p":
            out.append(f'<p class="art-p">{esc(b["x"])}</p>')
        elif t == "ul":
            lis = "".join(f"<li>{esc(i)}</li>" for i in b.get("items", []))
            out.append(f'<ul class="art-ul">{lis}</ul>')
        elif t == "table":
            th = "".join(f"<th>{esc(h)}</th>" for h in b.get("head", []))
            rows = "".join("<tr>" + "".join(f"<td>{esc(c)}</td>" for c in r) + "</tr>" for r in b.get("rows", []))
            cap = f'<caption>{esc(b["title"])}</caption>' if b.get("title") else ""
            out.append(
                f'<div class="art-tblwrap"><table class="art-tbl">{cap}<thead><tr>{th}</tr></thead><tbody>{rows}</tbody></table></div>'
            )
    return "\n".join(out)

def article_page(a, others):
    aid = a["id"]
    canon = f"{BASE}article-{aid}.html"
    title = a["title"] + " | اجرو تيك جروب"
    desc = a.get("lead", "")[:180]
    series = a.get("series") or DEFAULT_SERIES
    source = a.get("source")
    date = a.get("date", "")
    ld = ""
    if date:
        ld = ('<script type="application/ld+json">' + json.dumps({
            "@context": "https://schema.org",
            "@type": "Article",
            "headline": a["title"],
            "inLanguage": "ar",
            "datePublished": date,
            "dateModified": date,
            "url": canon,
            "author": {"@type": "Organization", "name": "اجرو تيك جروب"},
            "publisher": {"@type": "Organization", "name": "اجرو تيك جروب"},
        }, ensure_ascii=False) + "</script>\n")

    chips = f'<span>{esc(series)}</span>'
    if a.get("crop"):
        chips += f'<span>{esc(a["crop"])}</span>'
    if a.get("pest"):
        chips += f'<span>{esc(a["pest"])}</span>'

    h = [head(title, desc, canon, ld)]
    h.append('<div class="page-hero"><div class="wrap"><div style="max-width:760px;margin:0 auto">')
    h.append(f'<h1 style="font-size:clamp(22px,3vw,31px);line-height:1.5">{esc(a["title"])}</h1>')
    h.append(f'<p>{esc(series)} · <a href="articles.html?v={V}" style="color:inherit;text-decoration:underline">كل المقالات</a></p>')
    h.append('</div></div></div>')
    h.append('<section style="padding:22px 0 40px"><div class="wrap"><div id="art-wrap"><div class="art-card">')
    if date:
        h.append(f'<div class="art-date">نُشر في {esc(ar_date(date))}</div>')
    h.append(f'<div class="art-chips">{chips}</div>')
    if a.get("lead"):
        h.append(f'<p class="art-lead">{esc(a["lead"])}</p>')
    h.append(render_blocks(a))
    if a.get("links"):
        h.append('<h2 class="art-h">صفحات مرتبطة على الموقع</h2><div class="art-links">')
        for name, href in a["links"]:
            h.append(f'<a href="{esc(href)}">{esc(name)}</a>')
        h.append("</div>")
    note = "إعداد: م. كريم ربيع. أي رقم أو اسم مش موجود في البيانات المسجلة مش مكتوب هنا. المقال إرشادي ومش بديل عن استشارة مهندس أو الشركة المصنّعة، والمعدلات وفترات الأمان بترجع لملصق المستحضر والجدول المسجل على المحصول."
    h.append(f'<p class="art-note">{note}</p>')
    h.append("</div>")
    if others:
        h.append('<div class="art-more"><h2 class="art-h">مقالات تانية من نفس السلسلة</h2>')
        for o in others[:8]:
            h.append(f'<a href="article-{esc(o["id"])}.html?v={V}">{esc(o["title"])}<small>{esc(o.get("series") or DEFAULT_SERIES)}</small></a>')
        h.append("</div>")
    h.append("</div></div></section>")
    h.append(FOOT)
    return "".join(h)

IDX_JS = """<script>
(function(){
  var groups=document.querySelectorAll('.pg-group');
  function closeAll(){document.querySelectorAll('.pg-crops').forEach(function(c){c.classList.remove('on')});groups.forEach(function(g){g.classList.remove('on')});}
  groups.forEach(function(g){
    g.addEventListener('click',function(){
      var id=g.getAttribute('data-g'), box=document.querySelector('.pg-crops[data-g="'+id+'"]');
      var open=box.classList.contains('on');
      closeAll();
      if(!open){box.classList.add('on');g.classList.add('on');try{box.scrollIntoView({block:'nearest',behavior:'smooth'})}catch(e){}}
    });
  });
  document.querySelectorAll('.pg-crop').forEach(function(b){
    b.addEventListener('click',function(){ var u=b.getAttribute('data-href'); if(u) location.href=u; });
  });
})();
</script>"""


def index_page(arts):
    canon = f"{BASE}articles.html"
    title = "كل المقالات — مجاميع FRAC وتانك الرش وأمراض النبات | اجرو تيك جروب"
    desc = "مقالات اجرو تيك جروب الزراعية: مجاميع المبيدات الفطرية وآليات تأثيرها والمقاومة، تانك الرش ومحلول الرش، وشرح أمراض النبات والآفات بالعامية. إعداد م. كريم ربيع."
    h = [head(title, desc, canon)]
    h.append('<div class="page-hero"><div class="wrap"><h1>كل المقالات</h1><p>شرح زراعي بالعامية المصرية. اضغط على السلسلة تطلع لك مقالاتها، واضغط على المقال يفتح. إعداد م. كريم ربيع.</p></div></div>')
    h.append('<section style="padding:22px 0 40px"><div class="wrap"><div class="pg-wrap">')
    groups = {}
    for a in arts:
        groups.setdefault(a.get("series") or DEFAULT_SERIES, []).append(a)
    order = [x for x in SERIES_ORDER if x in groups] + [x for x in groups if x not in SERIES_ORDER]
    total = len(arts)
    h.append(f'<p class="pg-lead">{total} مقال — <a href="daily.html?v=567">المقال اليومي</a></p>')
    h.append('<div class="pg-grid">')
    for i, sr in enumerate(order):
        h.append(f'<button type="button" class="pg-btn pg-group" data-g="s{i}">{esc(sr)}<span>{len(groups[sr])} مقال</span></button>')
    h.append('</div>')
    for i, sr in enumerate(order):
        h.append(f'<div class="pg-crops" data-g="s{i}">')
        for a in groups[sr]:
            sub = " · ".join(x for x in [a.get("crop"), a.get("pest")] if x)
            h.append(f'<button type="button" class="pg-btn pg-crop" data-href="article-{esc(a["id"])}.html?v={V}">{esc(a["title"])}<span>{esc(sub)}</span></button>')
        h.append('</div>')
    h.append('</div></div></section>')
    h.append(IDX_JS)
    h.append(FOOT)
    return "".join(h)

def main():
    with open(os.path.join(ROOT, "data", "daily-articles.json"), encoding="utf-8") as f:
        data = json.load(f)
    arts = data["articles"]
    for i, a in enumerate(arts):
        others = [o for o in arts if o["id"] != a["id"] and (o.get("series") or DEFAULT_SERIES) == (a.get("series") or DEFAULT_SERIES)]
        if not others:
            others = [o for o in arts if o["id"] != a["id"]]
        with open(os.path.join(ROOT, f"article-{a['id']}.html"), "w", encoding="utf-8") as f:
            f.write(article_page(a, others))
    with open(os.path.join(ROOT, "articles.html"), "w", encoding="utf-8") as f:
        f.write(index_page(arts))
    print(f"built {len(arts)} article pages + articles.html")

if __name__ == "__main__":
    main()
