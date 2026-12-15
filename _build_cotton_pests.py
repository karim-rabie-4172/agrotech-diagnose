# -*- coding: utf-8 -*-
"""صفحة آفات القطن (cotton-pests.html) — عائلة صفحات المحصول، بس بكروت آفات:
صورة + بادج تصنيف + خطورة + اسم عربي/علمي + أعراض الضرر + توصيات المكافحة (مراقبة/حيوية وزراعية/مبيدات).
كل النصوص من data/amrad/cotton.json."""
import json, os, re, html

BASE = os.path.dirname(os.path.abspath(__file__))
AR = '٠١٢٣٤٥٦٧٨٩'
def ar(n): return ''.join(AR[int(c)] if c.isdigit() else c for c in str(n))
def esc(s): return html.escape(s or '', quote=True)

PESTS = [
    # idx, تصنيف, خطورة, تصنيف التبويب
    (28, 'آفات الأوراق', 'عالية', 'leaf'),
    (27, 'آفات ماصة',  'عالية', 'suck'),
    (26, 'آفات ماصة',  'متوسطة', 'suck'),
    (25, 'أكاروس',     'متوسطة', 'mite'),
]
CATS = [('all','كل الآفات'),('leaf','آفات الأوراق'),('suck','آفات ماصة'),('mite','أكاروس')]

BIO = re.compile(r'حيوي|أعداء|مفترس|باسيلس|تريكوجراما|مصائد|نيم|Bt', re.I)
CHEM = re.compile(r'مبيد|رش|مستحضر|جرعة|مجموعات IRAC', re.I)

def lines(txt):
    return [re.sub(r'\s+', ' ', p).strip(' .،') for p in (txt or '').split('\n') if p.strip()]

def build():
    data = json.load(open(os.path.join(BASE, 'data/amrad/cotton.json'), encoding='utf-8'))
    total = len(data)
    cards = []
    for idx, cat, sev, tab in PESTS:
        it = data[idx]
        img = (it.get('images') or [''])[0]
        sym = lines(it.get('symptoms'))
        ctl = lines(it.get('control'))
        bio = [c for c in ctl if BIO.search(c)]
        chem = [c for c in ctl if CHEM.search(c) and c not in bio]
        cult = [c for c in ctl if c not in bio and c not in chem]
        nact = len(it.get('actives') or [])
        sevcls = {'عالية':'s3','متوسطة':'s1','شديدة':'s3'}[sev]
        symli = ''.join(f'<li>{esc(s)}</li>' for s in sym[:3])
        def row(icon, label, items, extra=''):
            if not items: return ''
            li = ''.join(f'<li>{esc(i)}</li>' for i in items[:2])
            return f'<div class="pt-row"><span class="ic">{icon}</span><div><b>{label}</b><ul>{li}</ul>{extra}</div></div>'
        rows = (row('<svg viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="2"><circle cx="11" cy="11" r="7"/><path d="M20 20l-3.6-3.6"/></svg>', 'الفحص والعمليات الزراعية', cult)
                + row('<svg viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="2"><path d="M12 21V11"/><path d="M12 13C9 13 6.5 11 6.5 7.5 10 7.5 12 9.5 12 13z"/></svg>', 'المكافحة الحيوية والزراعية', bio)
                + row('<svg viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="2"><path d="M9 3h6l-1 5h4l-9 13 2-8H7z"/></svg>', 'المبيدات (عند الحاجة)', chem,
                      f'<div class="pt-act">{ar(nact)} مادة فعالة مسجّلة — <a href="crop-cotton.html">شوف الجرعات</a></div>' if nact else ''))
        cards.append(f'''<article class="pt-card" data-cat="{tab}" data-txt="{esc(it['name'] + ' ' + (it.get('en') or '') + ' ' + (it.get('symptoms') or ''))}">
  <div class="cd-media"><img src="{esc(img)}" alt="{esc(it['name'])}" loading="lazy"><span class="cd-cat">{esc(cat)}</span><span class="cd-sev {sevcls}">خطورة {esc(sev)}</span></div>
  <div class="cd-bd">
    <h3>{esc(it['name'])}</h3>
    <i class="cd-sci">{esc(it.get('en'))}</i>
    <div class="pt-sym"><b>أعراض الضرر</b><ul>{symli}</ul></div>
    <div class="pt-ctl"><b>توصيات المكافحة</b>{rows}</div>
  </div>
  <div class="cd-ft"><a href="crop-cotton.html">اعرف أكتر <svg viewBox="0 0 24 24" width="13" height="13" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"><path d="M19 12H5M11 6l-6 6 6 6"/></svg></a><span class="cd-path">{esc(cat)}</span></div>
</article>''')

    tabs = ''.join(f'<button class="cd-tab{" on" if k=="all" else ""}" data-f="{k}">{esc(v)}<svg viewBox="0 0 24 24" width="12" height="12" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round"><path d="M6 9l6 6 6-6"/></svg></button>' for k, v in CATS)

    page = f'''<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>آفات القطن — الأعراض والمكافحة المتكاملة | اجرو تيك جروب</title>
<meta name="description" content="آفات القطن الرئيسية: دودة ورق القطن، الذبابة البيضاء، المن، والعنكبوت الأحمر — أعراض الضرر وتوصيات المكافحة المتكاملة والمواد الفعالة المسجّلة ٢٠٢٦.">
<meta name="theme-color" content="#085715">
<link rel="stylesheet" href="fonts/cairo.css?v=567">
<link rel="stylesheet" href="fonts/serif.css?v=1">
<link rel="stylesheet" href="shop.css?v=3">
<link rel="stylesheet" href="home-v2.css?v=6">
<link rel="stylesheet" href="crop-diseases.css?v=4">
<link rel="stylesheet" href="pest-page.css?v=5">
<link rel="stylesheet" href="shell.css?v=1">
</head>
<body class="sr">

<div class="shell-top">
<div class="bar">
  <div class="wrap">
    <div class="r">🌿 دليل ٢٠٢٦: ٢٤١٤ مستحضر مسجّل — كل البيانات من توصيات لجنة المبيدات</div>
    <div class="l">
      <a href="when.html">إمتى ترش؟</a>
      <a href="actives.html">دليل المستحضرات</a>
      <a href="https://wa.me/201101871185" rel="noopener">اسأل مهندس</a>
    </div>
  </div>
</div>

<header class="hd">
  <div class="wrap">
    <a class="hd-brand" href="index.html">
      <img src="images/brand/logo-2026-group.jpg" alt="اجرو تيك جروب">
      <span><b>اجرو تيك جروب</b><i>AGROTECH GROUP</i></span>
    </a>
    <nav class="hd-nav">
      <a href="index.html">الرئيسية</a>
      <a href="crops.html">المحاصيل</a>
      <a class="on" href="amrad.html">الأمراض</a>
      <a href="weeds.html">الحشائش<span class="hot">جديد</span></a>
      <a href="actives.html">المستحضرات</a>
      <a href="deficiency.html">نقص العناصر</a>
      <a href="articles.html">المكتبة</a>
      <a href="about.html">عن أجروتك</a>
    </nav>
    <form class="hd-search" action="search.html" role="search">
      <input id="q" name="q" type="search" placeholder="دوّر في أجروتك…" aria-label="بحث في الموقع">
      <button type="submit" aria-label="بحث"><svg viewBox="0 0 24 24" width="17" height="17" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"><circle cx="11" cy="11" r="7"/><path d="M20 20l-3.6-3.6"/></svg></button>
    </form>
    <a class="hd-ic" href="camera.html" aria-label="تشخيص من صورة" title="تشخيص من صورة">
      <svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round"><path d="M3 8h3l2-2h8l2 2h3v11H3z"/><circle cx="12" cy="13" r="3.2"/></svg>
    </a>
    <a class="hd-cta" href="crops.html">اتصفح المحاصيل
      <svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"><path d="M15 6l-6 6 6 6"/></svg>
    </a>
  </div>
</header>
</div>

<main>
<section class="cd-hero" style="--hero-bg:url(images/heroes/cotton.jpg)">
  <div class="cd-wrap">
    <nav class="cd-crumb"><a href="index.html">الرئيسية</a><span class="sp">‹</span><a href="amrad.html">مكتبة أمراض النبات</a><span class="sp">‹</span><a href="crops.html">المحاصيل</a><span class="sp">‹</span><span class="cur">آفات القطن</span></nav>
    <div class="cd-hero-in">
      <div class="cd-hero-txt">
        <span class="cd-badge"><svg viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3l7 3v6c0 4-3 7-7 9-4-2-7-5-7-9V6z"/><path d="M9 12l2 2 4-4"/></svg> مكتبة الآفات · القطن</span>
        <h1 class="cd-h1">آفات <em>القطن</em></h1>
        <p class="cd-lead">اتعرّف على أهم آفات القطن اللي بتأثر على المحصول وجودة التيلة: أعراض الضرر، ومراحل المراقبة، وتوصيات المكافحة المتكاملة.</p>
        <div class="cd-stats">
          <div class="cd-stat"><svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3l7 3v6c0 4-3 7-7 9-4-2-7-5-7-9V6z"/></svg><div><b>٤</b><span>آفات رئيسية موثّقة هنا</span></div></div>
          <div class="cd-stat"><svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 20V10M10 20V4M16 20v-7M22 20H2"/></svg><div><b>{ar(total)}</b><span>مدخل في مكتبة القطن</span></div></div>
          <div class="cd-stat"><svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M20 12a8 8 0 1 1-2.3-5.6"/><path d="M20 4v5h-5"/></svg><div><b>٢٠٢٦</b><span>توصيات لجنة المبيدات</span></div></div>
        </div>
      </div>
      <div class="cd-cropcard">
        <span class="ic"><img src="images/heroes/cotton.jpg" alt="القطن" loading="lazy"></span>
        <b>القطن</b>
        <i class="lat">Gossypium hirsutum</i>
        <span class="fam">العائلة: الخبازية <i class="lat">Malvaceae</i></span>
        <a href="crop-cotton.html">دليل القطن الكامل ←</a>
      </div>
    </div>
  </div>
</section>

<section class="cd-sec">
  <div class="cd-wrap">
    <div class="cd-bar">
      <div class="cd-tabs" role="tablist">{tabs}</div>
      <div class="cd-tools">
        <div class="cd-search"><svg viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"><circle cx="11" cy="11" r="7"/><path d="M20 20l-3.6-3.6"/></svg><input id="cdq" type="search" placeholder="دوّر باسم الآفة أو العرض…" aria-label="بحث في الآفات"></div>
        <div class="cd-count" id="cdcount">عرض <b>٤</b> من {ar(total)} مدخل في مكتبة القطن</div>
      </div>
    </div>

    <div class="pt-grid" id="cdgrid">
{''.join(cards)}
    </div>
    <p class="cd-empty" id="cdempty" hidden>مفيش نتيجة مطابقة.</p>

    <div class="cd-help">
      <div class="cd-help-txt">
        <b>مش متأكد من اللي بيأثر على محصولك؟</b>
        <span>ارفع صورة واضحة للإصابة، وهنراجعها معاك ونقولك السبب والخطوة الجاية.</span>
        <div class="cd-points">
          <span><svg viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M3 8h3l2-2h8l2 2h3v11H3z"/><circle cx="12" cy="13" r="3.2"/></svg> تشخيص بالصور</span>
          <span><svg viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3l7 3v6c0 4-3 7-7 9-4-2-7-5-7-9V6z"/><path d="M9 12l2 2 4-4"/></svg> مشورة موثوقة</span>
          <span><svg viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M20 12a8 8 0 1 1-2.3-5.6"/><path d="M20 4v5h-5"/></svg> إدارة متكاملة</span>
        </div>
      </div>
      <div class="cd-help-act">
        <a class="cd-btn" href="camera.html">ارفع صورة وشخّص ←</a>
        <a class="cd-btn gh" href="https://wa.me/201101871185">كلّم مهندس زراعي ←</a>
      </div>
    </div>

    <p class="cd-note">كل كارت مبني على بيانات موثّقة في الموقع: الأعراض وخطوات المكافحة من مراجع الموقع، والمواد الفعالة والجرعات من توصيات لجنة المبيدات ٢٠٢٦. التصنيف الوظيفي للخطوات (مراقبة / حيوية وزراعية / مبيدات) مأخوذ من نص الخطوة نفسها.</p>
  </div>
</section>
</main>

<footer class="v2-ft">
  <div class="v2-wrap">
    <div class="v2-ft-grid">
      <div>
        <div class="brandline">
          <img src="images/brand/logo-2026-group.jpg" alt="اجرو تيك جروب">
          <div><b>اجرو تيك جروب</b><i>AGROTECH GROUP</i></div>
        </div>
        <p class="slogan">نمكّن المزارعين بمعرفة علمية لمحاصيل أصح وزراعة مستدامة.</p>
      </div>
      <div><h3>روابط سريعة</h3><a href="index.html">الرئيسية</a><a href="amrad.html">أمراض النبات</a><a href="enemies.html">مكافحة الآفات</a><a href="crops.html">دليل المحاصيل</a><a href="articles.html">مقالات</a></div>
      <div><h3>أقسام الموقع</h3><a href="formulations.html">مستحضرات المبيدات</a><a href="irac.html">إدارة المقاومة IRAC</a><a href="https://wa.me/201101871185">اسأل خبير</a><a href="about.html">من نحن</a><a href="https://wa.me/201101871185">تواصل</a></div>
      <div>
        <h3>خليك على اطلاع</h3>
        <p class="nl-p">أحدث المقالات ونصائح الحقل على بريدك.</p>
        <a class="nl-link" href="https://wa.me/201101871185" rel="noopener">اشترك على واتساب ←</a>
      </div>
    </div>
    <div class="bottom">
      <span>© ٢٠٢٦ اجرو تيك جروب — جميع الحقوق محفوظة.</span>
      <div class="tags"><span>احمِ المحاصيل</span><span>انشر المعرفة</span><span>غذّي المستقبل</span></div>
    </div>
  </div>
</footer>

<script src="shell.js?v=1"></script>

<a class="wa" href="https://wa.me/201101871185" rel="noopener" aria-label="واتساب">
  <svg viewBox="0 0 24 24" width="22" height="22" fill="currentColor"><path d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2m0 18a8 8 0 0 1-4.1-1.1l-.3-.2-3 .8.8-2.9-.2-.3A8 8 0 1 1 12 20"/></svg>
</a>

<script>
(function(){{
  var tabs=[].slice.call(document.querySelectorAll('.cd-tab')),
      q=document.getElementById('cdq'),
      cards=[].slice.call(document.querySelectorAll('.pt-card')),
      cnt=document.getElementById('cdcount'),
      empty=document.getElementById('cdempty'),
      cat='all', TOTAL={total};
  function num(n){{ return String(n).replace(/\\d/g,function(d){{return '٠١٢٣٤٥٦٧٨٩'[d]}}); }}
  function upd(){{
    var t=(q.value||'').trim().toLowerCase(), n=0;
    cards.forEach(function(c){{
      var ok=(cat==='all'||c.getAttribute('data-cat')===cat)&&(!t||c.getAttribute('data-txt').toLowerCase().indexOf(t)>-1);
      c.hidden=!ok; if(ok) n++;
    }});
    cnt.innerHTML='عرض <b>'+num(n)+'</b> من '+num(TOTAL)+' مدخل في مكتبة القطن';
    empty.hidden=n>0;
  }}
  tabs.forEach(function(b){{ b.addEventListener('click',function(){{
    tabs.forEach(function(x){{x.classList.remove('on')}}); b.classList.add('on'); cat=b.getAttribute('data-f'); upd();
  }})}});
  q.addEventListener('input',upd);
}})();
</script>
</body>
</html>
'''
    open(os.path.join(BASE, 'cotton-pests.html'), 'w', encoding='utf-8').write(page)
    print('wrote cotton-pests.html', len(page), 'bytes |', len(cards), 'cards | total entries', total)

if __name__ == '__main__':
    build()
