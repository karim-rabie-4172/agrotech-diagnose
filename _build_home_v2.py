#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يبني index-v2.html — نسخة عربية مطابقة لريفنس كريم (الرئيسية).
قرار كريم: «عايزها كده متلعبش ومتغيرش» + «ترجمها فقط» + «حط كل حاجة في مكانها الصح».
الهيدر + الشريط العلوي يُنسخان حرفيًا من index.html (مجمّدين بأمره).
كل النصوص عربي في مكان واحد (هذا الملف) عشان التعديل يبقى في دقيقة.
"""
import pathlib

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

# كل نص هنا ترجمة أمينة لنص الريفنس، بنفس الترتيب ونفس الأماكن.
T = {
    "title": "اجرو تيك جروب | AgroTech Group — أمراض النبات ومكافحة الآفات",
    "desc": "اجرو تيك جروب: مرجعك في أمراض النباتات وإدارة الآفات ومستحضرات المبيدات ومكافحة الآفات الحديثة — للمزارعين والمهندسين الزراعيين.",
    "badge": "أمراض النبات ومكافحة الآفات",
    "h1a": "احمِ محاصيلك.",
    "h1b": "وزرع بمعرفة.",
    "lede": "مرجعك الموثوق في أمراض النباتات وإدارة الآفات ومستحضرات المبيدات ومكافحة الآفات الحديثة — لكل مزارع ومهندس زراعي ومنتج.",
    "btn1": "اكتشف أمراض النباتات",
    "btn2": "اكتشف مكافحة الآفات",
    "stats": [
        ("+٥٠٠", "أمراض وآفات"),
        ("+١٠٠٠", "معلومة ميدانية"),
        ("خبير", "معلومة معتمدة"),
        ("للمزارعين", "والمهندسين الزراعيين"),
    ],
    "glass_b": "محاصيل أصح",
    "glass_s": "زراعة مستدامة",
    "feats": [
        ("shield", "حلول علمية", "معلومة موثوقة ومحدثة"),
        ("leaf", "حماية المحاصيل", "إدارة متكاملة للآفات"),
        ("globe", "دعم المزارعين", "في مصر والشرق الأوسط"),
        ("chart", "محصول أفضل", "حصاد أصح"),
    ],
    "f_kick": "تعرّف على المؤسس",
    "f_h2": "مهندس دعم فني زراعي",
    "f_p": "شغوف بحماية النبات والزراعة المستدامة، أسّست اجرو تيك جروب عشان معرفة حماية المحاصيل العلمية توصل لكل مزارع ومهندس زراعي. ومع بعض نقدر نشخّص المشاكل بدري ونحمي محاصيلنا لمستقبل أفضل.",
    "f_li": [
        "إرشاد متخصص في أمراض النبات ومكافحة الآفات",
        "حلول عملية لمشاكل الحقل الحقيقية",
    ],
    "f_sign": "المؤسس، اجرو تيك جروب",
    "f_note": "كل اللي محتاجه لحماية فعّالة للمحاصيل — مرتّب ومرئي وسهل الاستخدام.",
    "photo": "images/brand/kareem-advice-2026.jpg",
    "plate_b": "م. كريم ربيع",
    "plate_s": "المؤسس — اجرو تيك جروب",
    "cards": [
        ("مكتبة أمراض النبات", "دليل شامل لأمراض المحاصيل بالأعراض والأسباب وخيارات المكافحة.",
         "amrad.html", "images/home/sec-amrad.webp", "book"),
        ("مكافحة الآفات", "دليل شامل للحشرات وغيرها — الاستخدام والتوافق وإرشادات التطبيق الآمن.",
         "enemies.html", "images/home/sec-insects.webp", "bug"),
        ("مستحضرات المبيدات", "اعرف EC وSC وWG وWP وغيرها — الاستخدام والتوافق وإرشادات التطبيق الآمن.",
         "formulations.html", "images/home/sec-products.webp", "flask"),
        ("إدارة المقاومة IRAC", "افهم طرق التأثير ومخاطر المقاومة وبدّل المبيدات بذكاء حسب إرشادات IRAC.",
         "irac.html", "images/heroes/cotton.jpg", "shield"),
        ("دليل المحاصيل", "لكل محصول: مراحل النمو والمشاكل الشائعة والتغذية وبرامج الحماية.",
         "crops.html", "images/heroes/potato.jpg", "crop"),
        ("مقالات", "أحدث التحديثات الميدانية والنصائح والأخبار في حماية النبات والتقنيات الزراعية.",
         "articles.html", "images/heroes/cucumber.jpg", "news"),
    ],
    "card_go": "اكتشف الآن ←",
    "cta_b": "اسأل خبير",
    "cta_s": "عندك مشكلة في حقلك؟ خد استشارة من فريق الدعم الفني.",
    "cta_btn": "اسأل الآن ←",
    "cta_img": "images/hero-home.webp",
    "ft_slogan": "نمكّن المزارعين بمعرفة علمية لمحاصيل أصح وزراعة مستدامة.",
    "ft_c1": "روابط سريعة",
    "ft_c1_links": [("الرئيسية", "index.html"), ("أمراض النبات", "amrad.html"),
                    ("مكافحة الآفات", "enemies.html"), ("دليل المحاصيل", "crops.html"),
                    ("مقالات", "articles.html")],
    "ft_c2": "أقسام الموقع",
    "ft_c2_links": [("مستحضرات المبيدات", "formulations.html"), ("إدارة المقاومة IRAC", "irac.html"),
                    ("اسأل خبير", "https://wa.me/201101871185"), ("من نحن", "about.html"),
                    ("تواصل", "https://wa.me/201101871185")],
    "ft_c3": "خليك على اطلاع",
    "ft_c3_p": "أحدث المقالات ونصائح الحقل على بريدك.",
    "ft_nl_ph": "بريدك الإلكتروني",
    "ft_nl_btn": "اشترك",
    "copy": "© ٢٠٢٦ اجرو تيك جروب — جميع الحقوق محفوظة.",
    "tags": ["احمِ المحاصيل", "انشر المعرفة", "غذّي المستقبل"],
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
    "users": '<circle cx="9" cy="8" r="3"/><path d="M3 20c0-3.3 2.7-6 6-6s6 2.7 6 6"/><path d="M16 5.6a3 3 0 0 1 0 5.8"/><path d="M17.5 14.2c2 .6 3.5 2.4 3.5 4.6"/>',
    "globe": '<circle cx="12" cy="12" r="8.5"/><path d="M3.5 12h17M12 3.5c2.4 2.6 2.4 14.4 0 17M12 3.5c-2.4 2.6-2.4 14.4 0 17"/>',
    "chart": '<path d="M4 20V10M10 20V5M16 20v-7M22 20H2"/>',
}


def svg(name, size=18, sw=1.9):
    return (f'<svg viewBox="0 0 24 24" width="{size}" height="{size}" fill="none" stroke="currentColor" '
            f'stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round">{ICONS[name]}</svg>')


stats = "".join(
    f'<div>{svg(["bug","chart","shield","users"][i],20,1.7)}<b>{n}</b><span>{l}</span></div>'
    for i, (n, l) in enumerate(T["stats"]))

feats = "".join(
    f'<div class="f"><span class="ic">{svg(k,17)}</span><div><b>{b}</b><span>{s}</span></div></div>'
    for k, b, s in T["feats"])

cards = ""
for name, desc, href, img, ic in T["cards"]:
    cards += (f'<a class="v2-card" href="{href}"><div class="th"><img src="{img}" alt="{name}" loading="lazy"></div>'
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
<link rel="stylesheet" href="home-v2.css?v=3">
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
          <a class="v2-btn-w" href="enemies.html"><span class="pl">{svg("leaf",13,2)}</span>{T["btn2"]}</a>
        </div>
        <div class="v2-stats">{stats}</div>
      </div>
    </div>
  </div>
</section>

<!-- ===== شريط الثقة ===== -->
<div class="v2-wrap" style="position:relative;z-index:5">
  <div class="v2-feats">{feats}</div>
</div>

<!-- ===== المؤسس + الكروت ===== -->
<section class="v2-founder">
  <div class="v2-wrap">
    <div class="v2-fgrid">
      <div class="v2-founder-side">
        <div class="v2-photo">
          <img src="{T["photo"]}" alt="م. كريم ربيع — مؤسس اجرو تيك جروب">
          <div class="plate"><b>{T["plate_b"]}</b><span>{T["plate_s"]}</span></div>
        </div>
        <div class="v2-ftxt">
          <span class="kick">{T["f_kick"]}</span>
          <h2>{T["f_h2"]}</h2>
          <p>{T["f_p"]}</p>
          <ul>{lis}</ul>
          <div class="v2-sign"><b>{T["f_sign"]}</b></div>
          <p class="v2-note">{T["f_note"]}</p>
        </div>
      </div>
      <div class="v2-cards">{cards}</div>
    </div>
  </div>
</section>

</main>

<!-- ===== الفوتر ===== -->
<footer class="v2-ft">
  <div class="v2-wrap">
    <div class="v2-ft-grid">
      <div>
        <div class="brandline">
          <img src="images/brand/logo-2026-group.jpg" alt="اجرو تيك جروب">
          <div><b>اجرو تيك جروب</b><i>AGROTECH GROUP</i></div>
        </div>
        <p class="slogan">{T["ft_slogan"]}</p>
      </div>
      <div><h3>{T["ft_c1"]}</h3>{links(T["ft_c1_links"])}</div>
      <div><h3>{T["ft_c2"]}</h3>{links(T["ft_c2_links"])}</div>
      <div>
        <h3>{T["ft_c3"]}</h3>
        <p class="nl-p">{T["ft_c3_p"]}</p>
        <form class="nl" onsubmit="return false">
          <input type="email" placeholder="{T["ft_nl_ph"]}" aria-label="{T["ft_nl_ph"]}">
          <button type="button">{T["ft_nl_btn"]}</button>
        </form>
      </div>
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
