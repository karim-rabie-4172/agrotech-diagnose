#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يبني formulations.html — دليل المستحضرات (٦ أنواع) على أساس ريفنس كريم.
المحتوى كله من guide-3.html (صفحة 14-19 من كتاب أجروتك) + أرقام من data/products.json.
الهيدر منسوخ حرفيًا من index.html."""
import re, pathlib

ROOT = pathlib.Path(__file__).resolve().parent
src = (ROOT / "index.html").read_text(encoding="utf-8")
HEADER = src[src.index("<!-- ===== orange top bar ===== -->"):src.index("</header>") + len("</header>")]

def header_for(active_href):
    """الهيدر منسوخ حرفيًا، بس العنصر النشط بيتحول للصفحة الحالية."""
    i = HEADER.index('<nav class="hd-nav">'); j = HEADER.index('</nav>', i)
    nav = HEADER[i:j].replace('<a class="on" href="index.html">', '<a href="index.html">')
    if active_href:
        nav = nav.replace('<a href="%s">' % active_href, '<a class="on" href="%s">' % active_href, 1)
    return HEADER[:i] + nav + HEADER[j:]

I = {
 "book": '<path d="M4 5h11a3 3 0 0 1 3 3v11H7a3 3 0 0 1-3-3z"/><path d="M8 9h7M8 13h5"/>',
 "leaf": '<path d="M5 19c0-8 6-14 14-14 0 8-6 14-14 14z"/><path d="M5 19l7-7"/>',
 "shield": '<path d="M12 3l7 3v6c0 4-3 7-7 9-4-2-7-5-7-9V6z"/><path d="M9 12l2 2 4-4"/>',
 "drop": '<path d="M12 3c4 5 6 8 6 11a6 6 0 0 1-12 0c0-3 2-6 6-11z"/>',
 "mix": '<path d="M6 3h12l-4 8v7a2 2 0 0 1-2 2h0a2 2 0 0 1-2-2v-7z"/><path d="M8 15h8"/>',
 "chart": '<path d="M4 19V5M4 19h16"/><path d="M8 15l3-4 3 2 4-6"/>',
 "check": '<path d="M5 12l4 4 9-9"/>',
 "info": '<circle cx="12" cy="12" r="9"/><path d="M12 11v6M12 7.6v.2"/>',
 "glove": '<path d="M7 20v-6l-2-2v-3a2 2 0 0 1 4 0V5a2 2 0 0 1 4 0v4a2 2 0 0 1 4 0v7a4 4 0 0 1-4 4z"/>',
}
def svg(n, s=17, w=1.9):
    return (f'<svg viewBox="0 0 24 24" width="{s}" height="{s}" fill="none" stroke="currentColor" '
            f'stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round">{I[n]}</svg>')

CARDS = [
 ("EC", "مركز قابل للاستحلاب", "سائل زيتي، بيتحول لباني مع المية",
  ["قوي على الورق ونفاذيته عالية", "بيرفع خطر الحرق في الحر", "خد بالك على الأوراق الغضة"],
  ["مبيدات حشرية", "مبيدات فطرية"], "٦٢٥"),
 ("SC", "معلق مركز", "سائل فيه حبيبات معلقة، لونه غالبًا أبيض",
  ["أخف على الورق من EC", "لازم رج العبوة قبل الاستخدام", "مناسب للجو الحار"],
  ["مبيدات فطرية", "مبيدات حشرية"], "٤٩٨"),
 ("WP", "مسحوق قابل للبلل", "بودرة بتعمل معلق في المية",
  ["بيحتاج خلط مستمر", "بيترك أثر أبيض على الثمرة", "أسهل في التخزين"],
  ["مبيدات فطرية", "مبيدات حشرية"], "٢٨٧"),
 ("WG", "حبيبات قابلة للتشتت", "حبيبات بتدوب في المية",
  ["أسهل في الوزن والتخزين", "محتاج تحريك كويس", "انجراف أقل في الخلط"],
  ["مبيدات فطرية", "مبيدات حشائش"], "٣٣٨"),
 ("SL", "محلول سائل", "سائل مذاب في المية تمامًا",
  ["أسهل نوع في الخلط", "مفيش حبيبات تسد البشابير", "توزيع متساوي في الحلة"],
  ["مبيدات حشرية", "منظمات نمو"], "١٨٤"),
 ("GR", "حبيبات", "حبيبات جاهزة للتربة",
  ["للتربة والجذور، مش للرش الورقي", "بيحتاج رطوبة بعد التطبيق", "مناسب للسرسبة"],
  ["مبيدات تربة", "مبيدات حشائش"], "٢١"),
]

cards = ""
for code, name, desc, pts, tags, cnt in CARDS:
    cards += (f'<article class="fg-card"><div class="hd"><img src="images/form/{code.lower()}.webp" alt="{code} — {desc}" width="900" height="405" loading="lazy" decoding="async"></div><div class="bd">'
              f'<span class="code">{code}</span><b class="nm">{name}</b>'
              f'<span class="d">{desc}</span><ul>{"".join(f"<li>{p}</li>" for p in pts)}</ul>'
              f'<div class="tags">{"".join(f"<i>{t}</i>" for t in tags)}</div>'
              f'<a class="go" href="guide-3.html">اعرف أكتر ←</a></div></article>')

FEATS = [("chart", "فاعلية أعلى", "المستحضر الصح للآفة الصح"),
         ("drop", "تعامل أأمن", "خلط ورش صح للمستحضر"),
         ("leaf", "إنتاج أعلى", "حماية أطول للمحصول")]
feats = "".join(f'<div class="f"><span class="ic">{svg(k,18)}</span><div><b>{b}</b><span>{s}</span></div></div>'
                for k, b, s in FEATS)

WHAT = [("drop", "المادة الفعالة", "اللي بتقتل الآفة فعليًا"),
        ("mix", "المواد المساعدة", "مذيبات وحاملات ومساعدات"),
        ("glove", "سلوك الخلط", "بيشتت أو بيعلق أو بيذوب في المية"),
        ("chart", "الأداء في الحقل", "تغطية ونفاذية وبقاء على الورق")]
what = "".join(f'<div class="i"><span class="ic">{svg(k,15)}</span><div><b>{b}</b><span>{s}</span></div></div>'
               for k, b, s in WHAT)

CHOOSE = ["الآفة المستهدفة والمحصول ومرحلة النمو",
          "المعدات المتاحة — مرشة ظهرية أو موتور أو سرسبة",
          "جودة المية وحجمها في الحلة",
          "التخزين والتعامل والأمان في الاستخدام"]
choose = "".join(f'<li><span class="c">{svg("check",11,2.6)}</span><span>{t}</span></li>' for t in CHOOSE)

ROWS = [("EC", "سائل", "مستحلب لبني", "قوي — خطر حرق أعلى", "رش ورقي"),
        ("SC", "سائل معلق", "معلق لبني", "متوسط — أخف على الورق", "رش ورقي"),
        ("WP", "بودرة", "معلق", "بيترك أثر أبيض", "رش ورقي"),
        ("WG", "حبيبات", "تشتت", "أثر أقل من WP", "رش ورقي"),
        ("SL", "سائل", "محلول تمامًا", "الأخف أثرًا", "رش ورقي"),
        ("GR", "حبيبات", "مش للخلط", "لازم رطوبة", "سرسبة للتربة")]
rows = "".join(f'<tr><td class="k">{c}</td><td>{f}</td><td>{m}</td><td>{e}</td><td>{a}</td></tr>'
               for c, f, m, e, a in ROWS)

CHECK = ["البس الواقي: جوانتي، ماسك، نظارة — قبل ما تفتح العبوة",
         "اقيس الجرعة بالعدة — التركيز مش هو المعدل",
         "حط المية الأول، وبعدين المستحضر مع التقليب",
         "نضّف المعدات بعد الرش، واتخلص من الفاضل صح"]
check = "".join(f'<li><span class="c">{svg("check",11,2.6)}</span><span>{t}</span></li>' for t in CHECK)

HTML = f"""<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>دليل المستحضرات — أنواع المستحضرات الستة | اجرو تيك جروب</title>
<meta name="description" content="دليل المستحضرات في أجروتك: EC، SC، WP، WG، SL، GR — شكل كل مستحضر، طريقة خلطه، وسلوكه في الحقل، من صفحات كتاب م. كريم ربيع.">
<meta name="theme-color" content="#085715">
<link rel="stylesheet" href="fonts/cairo.css?v=567">
<link rel="stylesheet" href="shop.css?v=3">
<link rel="stylesheet" href="fonts/serif.css?v=1">
<link rel="stylesheet" href="formulations.css?v=4">
</head>
<body class="sr">

{header_for("actives.html")}

<!-- breadcrumb -->
<div class="fg-crumb"><div class="fg-wrap">
  <a href="index.html">الرئيسية</a><i>›</i><a href="library.html">المكتبة</a><i>›</i><b>دليل المستحضرات</b>
</div></div>

<!-- hero -->
<section class="fg-hero">
  <div class="fg-hero-media"><img src="images/hero-home.webp" alt="حقل أخضر — صورة من مكتبة أجروتك"></div>
  <div class="fg-wrap">
    <div class="fg-hero-txt">
      <h1>دليل <em>المستحضرات</em></h1>
      <p>فهم إزاي المستحضر بيتحضّر وبيتخلط بيساعدك تختار المنتج الصح، تخلطه صح، وتحمي محصولك والبيئة.</p>
      <div class="fg-feats">{feats}</div>
    </div>
  </div>
  <div class="fg-side">
    <span class="t">٦ أكواد أساسية</span>
    <div class="codes"><b>EC</b><b>SC</b><b>WP</b><b>WG</b><b>SL</b><b>GR</b></div>
    <p>سائل، بودرة، وحبيبات — مشروحة ببساطة للمهندس الزراعي.</p>
  </div>
</section>

<main>
<div class="fg-wrap">

  <!-- 6 types -->
  <section class="fg-sec">
    <div class="fg-sec-h">
      <div>
        <span class="kick">اعرف قبل ما ترش</span>
        <h2>أنواع المستحضرات الستة</h2>
      </div>
      <div>
        <p>كل مستحضر شكله وطريقة خلطه وسلوكه في الحقل مختلف. قارنهم في نظرة واحدة، واختار الأنسب لمنتجك وللمرشة.</p>
      </div>
      <a class="fg-dl" href="downloads/guide-3.pdf" download>{svg("book",15)} تحميل القسم PDF</a>
    </div>
    <div class="fg-cards">{cards}</div>
    <p class="fg-note">عدد المستحضرات المسجّلة بكل كود من ٢٤٤٩ مستحضر في قاعدة الموقع — والشرح من صفحات كتاب «المستحضرات: العبوة بتقولك كل حاجة».</p>
  </section>

  <!-- what is a formulation -->
  <section class="fg-sec">
    <div class="fg-what">
      <div>
        <h3>{svg("info",18)} يعني إيه مستحضر؟</h3>
        <p>المستحضر هو الشكل اللي بتوصّل بيه المادة الفعالة للنبات. المادة الفعالة هي اللي بتقتل الآفة، والمستحضر هو الشكل اللي بيوصلها — وده اللي بيفرق في الخلط والرش والحرق.</p>
        <div class="fg-4">{what}</div>
        <div class="fg-choose">
          <h4>إزاي تختار المستحضر المناسب؟</h4>
          <ul>{choose}</ul>
        </div>
      </div>
      <div>
        <div class="fg-mix">
          <img src="images/home/sec-products.webp" alt="مستحضرات — صورة من مكتبة أجروتك">
          <div class="cap">الخلط الصح في الحلة هو اللي بيدي رشة متساوية على كل الورق.</div>
        </div>
        <div class="fg-tip">
          <span class="ic">{svg("shield",17)}</span>
          <div><b>نصيحة الحقل</b><span>اقرا بطاقة المستحضر قبل ما تختار، ومتخلطش مستحضرين مش متوافقين. في الجو الحار وفوق الأوراق الغضة اختار SC أو WG أو SL قبل EC، إلا لو البطاقة أو المهندس قال غير كده.</span></div>
        </div>
      </div>
    </div>
  </section>

  <!-- table -->
  <section class="fg-sec">
    <div class="fg-sec-h"><div><span class="kick">نظرة سريعة</span><h2>المقارنة في جدول واحد</h2></div></div>
    <table class="fg-table">
      <tr><th>الكود</th><th>الشكل</th><th>الخلط في المية</th><th>الأثر على الورق</th><th>طريقة الاستخدام</th></tr>
      {rows}
    </table>
  </section>

  <!-- bottom -->
  <div class="fg-bottom">
    <div class="fg-ban">
      <img src="images/heroes/wheat.jpg" alt="حقل قمح — صورة من مكتبة أجروتك">
      <div class="in">
        <b>من الخلط للحقل</b>
        <span>المستحضر الصح بيدي تغطية أحسن، وانجراف أقل، ونتيجة أطول — والفرق بيبان في أول رشة.</span>
        <a class="btn" href="when.html">إمتى ترش؟ {svg("check",13)}</a>
      </div>
    </div>
    <div class="fg-check">
      <h4>{svg("shield",16)} تشيك ليست السلامة</h4>
      <ul>{check}</ul>
    </div>
  </div>

</div>
</main>

<a class="wa" href="https://wa.me/201101871185" rel="noopener" aria-label="واتساب">
  <svg viewBox="0 0 24 24" width="22" height="22" fill="currentColor"><path d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2m0 18a8 8 0 0 1-4.1-1.1l-.3-.2-3 .8.8-2.9-.2-.3A8 8 0 1 1 12 20"/></svg>
</a>

</body>
</html>
"""
(ROOT / "formulations.html").write_text(HTML, encoding="utf-8")
print("formulations.html", len(HTML), "bytes")
