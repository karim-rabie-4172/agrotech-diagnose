# -*- coding: utf-8 -*-
"""يبني صفحات «عن أجروتك» و«أقسام الموقع» بنفس هوية الرئيسية الجديدة (لايت)."""
import io, re

idx = io.open('index.html', encoding='utf-8').read()
style = re.search(r'<style>[\s\S]*?</style>', idx).group(0)
tb_start = idx.find('<div class="tb">')
hd_end = idx.find('</header>') + len('</header>')
head_block = idx[tb_start:hd_end]
foot = re.search(r'<footer class="ft">[\s\S]*?</footer>', idx).group(0)

EXTRA_CSS = """
/* page head */
.pg{padding:34px 0 0;background:#fff}
.crumb{display:flex;align-items:center;gap:8px;font-size:12px;color:var(--mut);margin-bottom:16px}
.crumb a:hover{color:#2A5C2C}
.crumb i{font-style:normal;opacity:.5}
.pg-h{display:flex;align-items:flex-start;justify-content:space-between;gap:18px;flex-wrap:wrap}
.pg-h h1{font-size:38px;font-weight:800;color:var(--g);letter-spacing:-.5px;line-height:1.25}
.pg-h .sub{font-size:19px;font-weight:800;color:var(--o);margin-top:4px}
.pg-h p{font-size:13.5px;color:var(--mut);margin-top:10px;max-width:74ch;line-height:1.95}
.back{display:inline-flex;align-items:center;gap:7px;font-size:12.5px;font-weight:800;color:#2A5C2C;white-space:nowrap;margin-top:6px}
.back:hover{color:var(--g)}
/* about */
.about{padding:26px 0 56px}
.def{display:grid;grid-template-columns:1fr 296px;gap:26px;align-items:start;border:1px solid var(--ln);border-radius:16px;padding:26px;background:#fff}
.def h2{font-size:20px;font-weight:800;color:var(--g);margin-bottom:12px}
.def p{font-size:13.5px;line-height:2.05;color:#3B4740}
.pcard{border:1px solid var(--ln);border-radius:14px;padding:20px;text-align:center;background:#FBFCFA}
.pcard img{width:140px;height:104px;border-radius:12px;object-fit:contain;background:#fff;border:1px solid var(--ln);padding:8px;margin:0 auto 12px}
.pcard b{display:block;font-size:15px;color:var(--g)}
.pcard span{display:block;font-size:12px;color:var(--mut);margin-top:4px;line-height:1.7}
.pcard .cv{display:inline-flex;margin-top:12px;font-size:12px;font-weight:800;color:#2A5C2C;border:1px solid #DFEAD8;background:#F1F6EE;padding:6px 12px;border-radius:999px}
.mv{display:grid;grid-template-columns:1fr 1fr;gap:16px;margin-top:18px}
.mv .box{border:1px solid var(--ln);border-radius:14px;padding:20px;display:flex;gap:12px;background:#fff}
.mv .ic{width:42px;height:42px;border-radius:50%;background:#EEF4EA;color:#2A5C2C;display:flex;align-items:center;justify-content:center;flex:0 0 auto}
.mv h3{font-size:16px;font-weight:800;margin-bottom:6px;color:var(--ink)}
.mv p{font-size:12.5px;line-height:1.95;color:var(--mut)}
/* sections page */
.secs{padding:26px 0 56px}
.sgrid{display:grid;grid-template-columns:repeat(3,1fr);gap:16px}
.scard{border:1px solid var(--ln);border-radius:14px;padding:20px;display:flex;flex-direction:column;gap:12px;background:#fff;transition:.18s}
.scard:hover{border-color:#CFDCC9;box-shadow:0 10px 24px rgba(30,70,32,.08);transform:translateY(-2px)}
.scard .top{display:flex;align-items:center;gap:11px}
.scard .ic{width:46px;height:46px;border-radius:50%;background:#EEF4EA;color:#2A5C2C;display:flex;align-items:center;justify-content:center;flex:0 0 auto}
.scard h3{font-size:16px;font-weight:800}
.scard .pill{font-size:11px;font-weight:800;color:#2A5C2C;background:#F1F6EE;border:1px solid #DFEAD8;padding:2px 9px;border-radius:999px;margin-inline-start:6px;white-space:nowrap}
.scard p{font-size:12.5px;line-height:1.9;color:var(--mut);min-height:48px}
.dbtn{display:inline-flex;align-items:center;gap:7px;height:34px;padding:0 14px;border-radius:9px;background:#2A5C2C;color:#fff;font-size:12px;font-weight:800;align-self:flex-start}
.dbtn:hover{background:#356F37}
.cta-bar{background:var(--g);border-radius:14px;padding:22px 26px;display:flex;align-items:center;justify-content:space-between;gap:16px;margin-top:26px;flex-wrap:wrap}
.cta-bar b{color:#fff;font-size:17px;font-weight:800}
.cta-bar .o{display:inline-flex;align-items:center;gap:8px;height:44px;padding:0 20px;border-radius:10px;background:var(--o);color:#fff;font-size:13.5px;font-weight:800}
.cta-bar .o:hover{background:#D9650A}
.map{margin-top:16px;font-size:12px;color:var(--mut)}
.map a{font-weight:800;color:#2A5C2C}
@media (max-width:1080px){
  .def{grid-template-columns:1fr}
  .sgrid{grid-template-columns:repeat(2,1fr)}
}
@media (max-width:640px){
  .pg-h h1{font-size:27px}
  .pg-h .sub{font-size:16px}
  .def{padding:18px}
  .mv{grid-template-columns:1fr}
  .sgrid{grid-template-columns:1fr}
  .scard p{min-height:0}
  .cta-bar{padding:18px;flex-direction:column;align-items:flex-start}
  .pcard img{width:128px;height:96px}
}
"""

def header_for(active=None):
    h = head_block
    if active:
        h = h.replace('<a class="on" href="index.html">الرئيسية</a>',
                      '<a href="index.html">الرئيسية</a>', 1)
        h = h.replace('<a href="%s">' % active, '<a class="on" href="%s">' % active, 1)
    else:
        h = h.replace('<a class="on" href="index.html">الرئيسية</a>',
                      '<a href="index.html">الرئيسية</a>', 1)
    return h

def page(title, desc, active, main, body_class=''):
    return f'''<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="stylesheet" href="cairo.css?v=567">
{style}
<style>{EXTRA_CSS}</style>
</head>
<body{(' class="%s"' % body_class) if body_class else ''}>

{header_for(active)}

{main}

{foot}

</body>
</html>
'''

ARROW = '<svg viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round"><path d="M14 5l-7 7 7 7"/></svg>'
BACK = '<svg viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round"><path d="M10 5l7 7-7 7"/></svg>'

IC = {
 'crops':'<path d="M12 21c6-3 8-7 8-12V6l-8-3-8 3v3c0 5 2 9 8 12z"/><path d="M12 8v7"/>',
 'amrad':'<rect x="3" y="4" width="18" height="16" rx="2"/><path d="M7 9h10M7 13h6"/>',
 'actives':'<path d="M9 3h6v3l3 9a3 3 0 0 1-3 4H9a3 3 0 0 1-3-4l3-9z"/><path d="M7 14h10"/>',
 'library':'<path d="M4 5a2 2 0 0 1 2-2h13v18H6a2 2 0 0 1-2-2z"/><path d="M8 7h7M8 11h7"/>',
 'weeds':'<path d="M12 21c0-6 2-9 6-11-1 6-3 9-6 11z"/><path d="M12 21c0-6-2-9-6-11 1 6 3 9 6 11z"/>',
 'def':'<path d="M12 3c3 4 6 7 6 11a6 6 0 0 1-12 0c0-4 3-7 6-11z"/>',
 'eye':'<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="3.4"/>',
 'send':'<path d="M21 3L10.5 13.5"/><path d="M21 3l-6.5 18-4-7-7-4z"/>',
 'chart':'<path d="M4 19V5M4 19h16"/><path d="M8 15l4-5 3 3 4-6"/>',
 'shield':'<path d="M12 21c6-3 8-7 8-12V6l-8-3-8 3v3c0 5 2 9 8 12z"/><path d="M9 12l2 2 4-4"/>',
}

def icon(k, w=21):
    return ('<svg viewBox="0 0 24 24" width="%d" height="%d" fill="none" stroke="currentColor" '
            'stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">%s</svg>') % (w, w, IC[k])

def stat(k, num, label):
    return ('<div class="st"><span class="ic">%s</span><div><b>%s</b><span>%s</span></div></div>'
            % (icon(k, 19), num, label))

# ---------- عن أجروتك ----------
about_main = f'''<main class="pg"><div class="wrap">
  <nav class="crumb"><a href="index.html">الرئيسية</a><i>/</i><span>عن أجروتك</span></nav>
  <div class="pg-h">
    <div>
      <h1>من نحن</h1>
      <div class="sub">إرشاد زراعي موثّق… من الأرض للسوق</div>
      <p>أجرو تيك جروب تجمع تشخيص أمراض وآفات المحاصيل وجداول المستحضرات في مكان واحد، بأرقام من توصيات لجنة المبيدات ٢٠٢٦.</p>
    </div>
    <a class="back" href="index.html">العودة للرئيسية {BACK}</a>
  </div>
</div>

<section class="about"><div class="wrap">
  <div class="def">
    <div>
      <h2>تعريف بالموقع</h2>
      <p>أجرو تيك جروب منصة زراعية مصرية بتجمع تشخيص أمراض وآفات المحاصيل في مكان واحد. كل محصول له صفحة، وكل مرض وآفة له بطاقة بالصور والأعراض وبرنامج المكافحة، ونقص العناصر له بطاقاته بالفرق بين الأعراض المتشابهة.</p>
      <p>جداول المستحضرات مبنية على توصيات لجنة المبيدات ٢٠٢٦ المنشورة في مكتبة الموقع: المادة الفعالة، والمعدل، وفترة الأمان، وكل صف بأرقامه. المحتوى موجّه للمهندس الزراعي والمزارع اللي عايز يعرف السبب قبل ما يرش، ويقدر يرجع لكل رقم لمصدره.</p>
    </div>
    <div class="pcard">
      <img src="images/brand/logo-2026-group.jpg" alt="اجرو تيك جروب">
      <b>م. كريم ربيع</b>
      <span>مهندس مكافحة آفات<br>اجرو تيك جروب</span>
      <a class="cv" href="cv.html">السيرة الذاتية</a>
    </div>
  </div>

  <div class="mv">
    <div class="box">
      <span class="ic">{icon('eye')}</span>
      <div><h3>رؤيتنا</h3><p>قرار زراعي مبني على تشخيص صح، مش على تخمين. عايزين كل مهندس ومزارع يوصل لسبب المشكلة في محصوله قبل ما يفكر في العلاج.</p></div>
    </div>
    <div class="box">
      <span class="ic">{icon('send')}</span>
      <div><h3>رسالتنا</h3><p>نحوّل توصيات لجنة المبيدات وصفحات المحاصيل إلى صفحات خفيفة وسريعة، المعلومة فيها قريبة، وكل رقم فيها ليه مصدر.</p></div>
    </div>
  </div>
</div></section>

<div class="stats"><div class="wrap">
  {stat('crops','٦٨','محصول بصفحة مستقلة')}
  {stat('amrad','٢٠٥٩','بطاقة مرض وآفة')}
  {stat('actives','٢٣٣','مادة فعالة')}
  {stat('chart','٢٧٢٠','صف دليل المستحضرات')}
</div></div>
</main>'''

# ---------- أقسام الموقع ----------
def scard(k, title, count, desc, href, iconkey):
    return f'''  <article class="scard">
    <div class="top"><span class="ic">{icon(iconkey)}</span><h3>{title}</h3><span class="pill">{count}</span></div>
    <p>{desc}</p>
    <a class="dbtn" href="{href}">عرض التفاصيل {ARROW}</a>
  </article>'''

secs_main = f'''<main class="pg"><div class="wrap">
  <nav class="crumb"><a href="index.html">الرئيسية</a><i>/</i><span>أقسام الموقع</span></nav>
  <div class="pg-h">
    <div>
      <h1>أقسام الموقع</h1>
      <div class="sub">ستة أقسام… وكل رقم بمصدره</div>
      <p>اختار القسم اللي محتاجه وابدأ منه. الأرقام اللي تحت كل قسم محسوبة من صفحات الموقع نفسها، مش تقديرات.</p>
    </div>
    <a class="back" href="index.html">العودة للرئيسية {BACK}</a>
  </div>
</div>

<section class="secs"><div class="wrap">
  <div class="sgrid">
{scard('crops','المحاصيل','٦٨ محصول','صفحة مستقلة لكل محصول: أمراضه وآفاته وبرنامج مكافحته في مكان واحد.','crops.html','crops')}
{scard('amrad','الأمراض والآفات','٢٠٥٩ بطاقة','تشخيص بالصور لكل مرض وآفة، مع الأعراض وبرنامج المكافحة وكل صورة بمصدرها.','amrad.html','amrad')}
{scard('actives','المستحضرات','٢٣٣ مادة فعالة','المادة الفعالة والمعدل وفترة الأمان، مجمّعة من توصيات لجنة المبيدات ٢٠٢٦.','actives.html','actives')}
{scard('library','المكتبة','٨٥ مقال','مقالات وأدلة وكروت رش للتحميل، مرتبة بالموضوع وبالمحصول.','library.html','library')}
{scard('weeds','الحشائش','٢٦ نوع','دليل الحشائش ومبيداتها المسجلة، بالصور والاسم العلمي لكل نوع.','weeds.html','weeds')}
{scard('def','نقص العناصر','٦٩٠ بطاقة','العنصر الناقص والفرق بين المتشابهات، على كل محصول وكل عنصر.','deficiency.html','def')}
  </div>

  <div class="cta-bar">
    <b>محتاج مساعدة في تشخيص محصولك؟</b>
    <a class="o" href="https://wa.me/201101871185">اسأل م. كريم ربيع {ARROW}</a>
  </div>
  <p class="map">كل صفحات الموقع في مكان واحد: <a href="sitemap.html">خريطة الموقع</a></p>
</div></section>
</main>'''

io.open('about.html','w',encoding='utf-8').write(page(
    'من نحن — اجرو تيك جروب | AgroTech Group',
    'اجرو تيك جروب: منصة إرشاد زراعي بتجمع تشخيص أمراض وآفات المحاصيل وجداول المستحضرات من توصيات لجنة المبيدات ٢٠٢٦.',
    'about.html', about_main))

io.open('sections.html','w',encoding='utf-8').write(page(
    'أقسام الموقع — اجرو تيك جروب | AgroTech Group',
    'أقسام موقع اجرو تيك جروب: المحاصيل ٦٨، الأمراض والآفات ٢٠٥٩ بطاقة، المستحضرات ٢٣٣ مادة فعالة، المكتبة ٨٥ مقال، الحشائش ٢٦ نوع، نقص العناصر ٦٩٠ بطاقة.',
    None, secs_main))

# ---------- cv.html: نسخة من صفحة «عن أجروتك» القديمة بالسيرة الذاتية ----------
old = io.open('about.html.legacy', encoding='utf-8').read() if False else None
print('about/sections written')
