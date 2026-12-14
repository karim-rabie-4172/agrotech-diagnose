#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يبني index-v2.html — أقسام الرئيسية تحت الهيدر الحالي (مرجع كريم ٢٠٢٦).
الهيدر + الشريط العلوي يُنسخان حرفيًا من index.html بتاع shop-ref.
كل النصوص عربي في مكان واحد (هذا الملف) عشان التعديل يبقى في دقيقة.
"""
import re, pathlib

ROOT = pathlib.Path(__file__).resolve().parent
src = (ROOT / "index.html").read_text(encoding="utf-8")

# --- 1) اقتطاع الهيدر كما هو بالحرف ---
start = src.index("<!-- ===== orange top bar ===== -->")
end = src.index("</header>") + len("</header>")
HEADER = src[start:end]


def header_for(active_href):
    """الهيدر منسوخ حرفيًا، بس العنصر النشط بيتحول للصفحة الحالية."""
    i = HEADER.index('<nav class="hd-nav">')
    j = HEADER.index('</nav>', i)
    nav = HEADER[i:j]
    nav2 = nav.replace('<a class="on" href="index.html">', '<a href="index.html">')
    if active_href:
        nav2 = nav2.replace('<a href="%s">' % active_href, '<a class="on" href="%s">' % active_href, 1)
    return HEADER[:i] + nav2 + HEADER[j:]

T = {
    "title": "اجرو تيك جروب | AgroTech Group — إرشاد زراعي ومكافحة آفات",
    "desc": "اجرو تيك جروب: ٦٩ محصول، ١٧٤ مرض، ٢٠٥٩ بطاقة تشخيص، ٢٤٤٩ مستحضر مسجّل، و٢٣٣ مادة فعالة — إرشاد زراعي من م. كريم ربيع.",
    "badge": "إرشاد زراعي ومكافحة آفات — م. كريم ربيع",
    "h1a": "شخّص الإصابة.",
    "h1b": "اعرف العلاج.",
    "lede": "دليل أجروتك بيجمع أمراض المحاصيل وآفاتها والمستحضرات المسجّلة وفترات الأمان في مكان واحد — من غير تخمين.",
    "btn1": "افتح دليل الأمراض",
    "btn2": "شخّص من صورة",
    "stats": [
        ("٦٩", "محصول"),
        ("١٧٤", "مرض"),
        ("٢٤٤٩", "مستحضر"),
        ("٢٣٣", "مادة فعالة"),
    ],
    "glass_b": "معًا نحو زراعة أفضل",
    "glass_s": "إنتاج أقوى ومستقبل أخضر",
    "feats": [
        ("book", "مصدر البيانات", "توصيات لجنة المبيدات ٢٠٢٥"),
        ("clock", "فترة أمان", "لكل مستحضر ومحصول"),
        ("cam", "تشخيص بالصور", "٢٠٥٩ صورة إصابة"),
        ("chat", "دعم مباشر", "واتساب ٠١١٠١٨٧١١٨٥"),
    ],
    "f_kick": "تعرّف على المؤسس",
    "f_h2": "مهندس مكافحة آفات — إرشاد من الأرض",
    "f_p": "بشخّص أمراض وآفات المحاصيل في الأرض، وببني برنامج الرش على التشخيص مش على التخمين. مهندس زراعي، الثاني على دفعة الإنتاج النباتي بكلية الزراعة جامعة الإسكندرية ٢٠٢٣.",
    "f_li": [
        "خبرة في الإدارة المتكاملة للآفات IPM وكيمياء المبيدات",
        "تشخيص ميداني وخطة مكافحة وتسميد لكل محصول",
    ],
    "f_sign": "م. كريم ربيع",
    "f_role": "المؤسس — اجرو تيك جروب",
    "photo": "images/brand/kareem-advice-2026.jpg",
    "cards": [
        ("مكتبة أمراض المحاصيل", "١٧٤ مرض · ٢٠٥٩ بطاقة تشخيص", "amrad.html", "images/home/sec-amrad.webp", "book"),
        ("مكافحة الآفات الحشرية", "تشخيص الأعراض وخطة المكافحة", "enemies.html", "images/home/sec-insects.webp", "bug"),
        ("المستحضرات والتوصيات", "٢٤٤٩ مستحضر · ٢٣٣ مادة فعالة", "actives.html", "images/home/sec-products.webp", "flask"),
        ("نقص العناصر", "تشخيص الأعراض بالصور", "deficiency.html", "images/home/sec-deficiency.webp", "leaf"),
        ("دليل المحاصيل", "٦٩ محصول — أمراض وآفات وبرامج رش", "crops.html", "images/heroes/potato.jpg", "crop"),
        ("المكتبة والمقالات", "٨٥ مقالة في المبيدات والأمراض", "articles.html", "images/heroes/cucumber.jpg", "news"),
    ],
    "card_go": "افتح القسم ←",
    "cta_b": "مش عارف الإصابة إيه؟",
    "cta_s": "ابعت صورة الورقة أو الثمرة على واتساب، وابدأ من الاحتمالات.",
    "cta_btn": "اسأل مهندس",
    "cta_img": "images/hero-home.webp",
    "ft_slogan": "معًا نحو زراعة أفضل، وإنتاج أقوى، ومستقبل أخضر.",
    "ft_owner": "م. كريم ربيع — مهندس مكافحة آفات",
    "ft_c1": "أقسام الموقع",
    "ft_c1_links": [("المحاصيل", "crops.html"), ("الأمراض", "amrad.html"), ("الحشائش", "weeds.html"),
                    ("المستحضرات", "actives.html"), ("نقص العناصر", "deficiency.html"), ("المكتبة", "articles.html")],
    "ft_c2": "تواصل",
    "ft_c2_links": [("واتساب ٠١١٠١٨٧١١٨٥", "https://wa.me/201101871185"), ("اتصال مباشر", "tel:+201101871185"),
                    ("عن أجروتك", "about.html"), ("خطوات التشخيص", "diagnose.html")],
    "ft_c3": "ابدأ من هنا",
    "ft_c3_links": [("شخّص من صورة", "camera.html"), ("إمتى ترش؟", "when.html"),
                    ("دليل المستحضرات", "actives.html"), ("الحشائش — جديد", "weeds.html")],
    "copy": "© ٢٠٢٦ اجرو تيك جروب — جميع الحقوق محفوظة",
    "tags": ["زراعة أفضل", "إنتاج أقوى", "مستقبل أخضر"],
}

ICONS = {
    "book": '<path d="M4 5h11a3 3 0 0 1 3 3v11H7a3 3 0 0 1-3-3z"/><path d="M8 9h7M8 13h5"/>',
    "clock": '<circle cx="12" cy="12" r="8"/><path d="M12 8v4l3 2"/>',
    "cam": '<path d="M3 8h3l2-2h8l2 2h3v11H3z"/><circle cx="12" cy="13" r="3.2"/>',
    "chat": '<path d="M4 6h16v10H9l-5 4z"/>',
    "bug": '<circle cx="12" cy="13" r="4"/><path d="M12 9V6M8 11l-2-1M16 11l2-1M8 15l-2 1M16 15l2 1M9 6h6"/>',
    "flask": '<path d="M9 3h6v4l4 12H5L9 7z"/><path d="M7.5 15h9"/>',
    "leaf": '<path d="M5 19c0-8 6-14 14-14 0 8-6 14-14 14z"/><path d="M5 19l7-7"/>',
    "crop": '<path d="M12 21V9"/><path d="M12 12C9 12 7 10 7 7c3 0 5 2 5 5zM12 12c3 0 5-2 5-5-3 0-5 2-5 5z"/>',
    "news": '<path d="M4 5h13v14H4z"/><path d="M17 9h3v8a2 2 0 0 1-3 2"/><path d="M7 9h7M7 13h7"/>',
    "shield": '<path d="M12 3l7 3v6c0 4-3 7-7 9-4-2-7-5-7-9V6z"/><path d="M9 12l2 2 4-4"/>',
    "check": '<path d="M5 12l4 4 9-9"/>',
    "head": '<path d="M4 13a8 8 0 0 1 16 0"/><rect x="2.5" y="13" width="4.5" height="7" rx="2"/><rect x="17" y="13" width="4.5" height="7" rx="2"/>',
}


def svg(name, size=18, sw=1.9):
    return (f'<svg viewBox="0 0 24 24" width="{size}" height="{size}" fill="none" stroke="currentColor" '
            f'stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round">{ICONS[name]}</svg>')


stats = "".join(
    f'<div>{svg(["leaf","bug","flask","crop"][i],20,1.7)}<div><b>{n}</b><span>{l}</span></div></div>'
    for i, (n, l) in enumerate(T["stats"]))

feats = "".join(
    f'<div class="f"><span class="ic">{svg(k,17)}</span><div><b>{b}</b><span>{s}</span></div></div>'
    for k, b, s in T["feats"])

cards = ""
for i, (name, desc, href, img, ic) in enumerate(T["cards"]):
    cls = "v2-card"
    cards += (f'<a class="{cls}" href="{href}"><div class="th"><img src="{img}" alt="{name}" loading="lazy"></div>'
              f'<div class="bd"><span class="ic">{svg(ic,14,2)}</span><b>{name}</b>'
              f'<span class="d">{desc}</span><span class="go">{T["card_go"]}</span></div></a>')
cards += (f'<a class="v2-cta" href="https://wa.me/201101871185"><img src="{T["cta_img"]}" alt="" loading="lazy">'
          f'<div class="in"><b>{svg("head",16)} {T["cta_b"]}</b><span>{T["cta_s"]}</span>'
          f'<span class="btn">{T["cta_btn"]}</span></div></a>')

lis = "".join(f'<li><span class="b">{svg("check",11,2.6)}</span><span>{t}</span></li>' for t in T["f_li"])


def links(items):
    return "".join(f'<a href="{h}">{t}</a>' for t, h in items)


HTML = f"""<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{T["title"]}</title>
<meta name="description" content="{T["desc"]}">
<meta name="theme-color" content="#085715">
<link rel="stylesheet" href="fonts/cairo.css?v=567">
<link rel="stylesheet" href="fonts/serif.css?v=1">
<link rel="stylesheet" href="shop.css?v=3">
<link rel="stylesheet" href="home-v2.css?v=1">
</head>
<body class="sr">

{header_for("index.html")}

<main>

<!-- ===== hero ===== -->
<section class="v2-hero">
  <div class="v2-hero-media">
    <img src="images/hero-home.webp" alt="حقل أخضر — صورة من مكتبة أجروتك">
  </div>
  <svg class="v2-arc" viewBox="0 0 200 400" preserveAspectRatio="none" aria-hidden="true">
    <defs><linearGradient id="arcg" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#F2D48A"/><stop offset=".5" stop-color="#C9A227"/><stop offset="1" stop-color="#F2D48A"/>
    </linearGradient></defs>
    <path d="M184 -12 C 26 92, 26 308, 184 412" fill="none" stroke="url(#arcg)" stroke-width="3.2" opacity=".95"/>
    <path d="M199 -12 C 44 92, 44 308, 199 412" fill="none" stroke="url(#arcg)" stroke-width="1.3" opacity=".5"/>
  </svg>
  <div class="v2-dots"></div>
  <svg class="v2-leaf" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M4 20c0-9 7-16 16-16 0 9-7 16-16 16z"/><path d="M4 20L13 11" stroke="#0B2E1A" stroke-width=".7" fill="none"/></svg>
  <div class="v2-glass">
      <span class="sh">{svg("shield",19,1.9)}</span>
      <div><b>{T["glass_b"]}</b><span>{T["glass_s"]}</span></div>
  </div>
  <div class="v2-wrap">
    <div class="v2-hero-in">
      <div class="v2-hero-txt">
        <span class="v2-badge"><i></i>{T["badge"]}</span>
        <h1>{T["h1a"]}<em>{T["h1b"]}</em></h1>
        <p>{T["lede"]}</p>
        <div class="v2-btns">
          <a class="v2-btn-o" href="amrad.html">{T["btn1"]}
            <svg viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round"><path d="M15 6l-6 6 6 6"/></svg>
          </a>
          <a class="v2-btn-w" href="camera.html"><span class="pl">{svg("cam",13,2)}</span>{T["btn2"]}</a>
        </div>
        <div class="v2-stats">{stats}</div>
      </div>
    </div>
  </div>
</section>

<!-- ===== features ===== -->
<div class="v2-wrap" style="position:relative;z-index:5">
  <div class="v2-feats">{feats}</div>
</div>

<!-- ===== founder + cards ===== -->
<section class="v2-founder">
  <div class="v2-wrap">
    <div class="v2-fgrid">
      <div class="v2-founder-side">
        <div class="v2-photo">
          <img src="{T["photo"]}" alt="م. كريم ربيع — مؤسس اجرو تيك جروب">
          <div class="plate"><b>{T["f_sign"]}</b><span>{T["f_role"]}</span></div>
        </div>
        <div class="v2-ftxt">
          <span class="kick">{T["f_kick"]}</span>
          <h2>{T["f_h2"]}</h2>
          <p>{T["f_p"]}</p>
          <ul>{lis}</ul>
        </div>
      </div>
      <div class="v2-cards">{cards}</div>
    </div>
  </div>
</section>

</main>

<!-- ===== footer ===== -->
<footer class="v2-ft">
  <div class="v2-wrap">
    <div class="v2-ft-grid">
      <div>
        <div class="brandline">
          <img src="images/brand/logo-2026-group.jpg" alt="اجرو تيك جروب">
          <div><b>اجرو تيك جروب</b><i>AGROTECH GROUP</i></div>
        </div>
        <p class="slogan">{T["ft_slogan"]}</p>
        <p class="slogan" style="margin-top:8px;color:#9DBB86">{T["ft_owner"]}</p>
      </div>
      <div><h3>{T["ft_c1"]}</h3>{links(T["ft_c1_links"])}</div>
      <div><h3>{T["ft_c2"]}</h3>{links(T["ft_c2_links"])}</div>
      <div><h3>{T["ft_c3"]}</h3>{links(T["ft_c3_links"])}</div>
    </div>
    <div class="bottom">
      <span>{T["copy"]}</span>
      <div class="tags">{"".join(f"<span>{t}</span>" for t in T["tags"])}</div>
    </div>
  </div>
</footer>

<a class="wa" href="https://wa.me/201101871185" rel="noopener" aria-label="واتساب">
  <svg viewBox="0 0 24 24" width="22" height="22" fill="currentColor"><path d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2m0 18a8 8 0 0 1-4.1-1.1l-.3-.2-3 .8.8-2.9-.2-.3A8 8 0 1 1 12 20"/></svg>
</a>

</body>
</html>
"""

(ROOT / "index-v2.html").write_text(HTML, encoding="utf-8")
print("index-v2.html:", len(HTML), "bytes; header block", len(HEADER), "bytes")
