# -*- coding: utf-8 -*-
"""فهرس المحاصيل (crops.html) — نفس shell وستايل صفحات أمراض المحصول.
كل البيانات من data/amrad/index.json: ٦٨ محصول، وكل واحد ليه صفحة crop-<key>.html موجودة."""
import json, os, html

BASE = os.path.dirname(os.path.abspath(__file__))
AR = '٠١٢٣٤٥٦٧٨٩'
def ar(n): return ''.join(AR[int(c)] if c.isdigit() else c for c in str(n))
def esc(s): return html.escape(s or '', quote=True)

GROUPS = {
 'veg':  ('خضروات', ['potato','tomato','pepper','eggplant','cucumber','onion','garlic','carrot','lettuce','broccoli',
                     'cauliflower','pumpkin','zucchini','cabbage','cantaloupe','turnip','kousa-lub','okra','pea',
                     'artichoke','beans','faba','spinach','sweetpotato','cowpea']),
 'field':('محاصيل حقلية', ['wheat','rice','maize','chickpea','peanut','sunflower','cotton','lentil','berseem','barley',
                          'sesame','sugarcane','soybean','flax','sugarbeet','hibiscus','seedmelon']),
 'fruit':('فاكهة', ['citrus','mango','grape','guava','plum','quince','peach','cherimoya','minor-fruits','papaya','fig',
                    'olive','almond','apricot','banana','apple','pomegranate','avocado','persimmon','kiwi','pricklypear',
                    'datepalm','pear','strawberry','melon-watermelon']),
 'other':('أخرى', ['cycadpalm']),
}

# ترتيب الأهمية للسوق المصري: الأكثر زراعة واستهلاكًا وبحثًا الأول
ORD = {
 'veg':  ['tomato','potato','cucumber','pepper','eggplant','onion','faba','zucchini','okra','garlic','cabbage',
          'cantaloupe','lettuce','carrot','pumpkin','broccoli','cauliflower','beans','pea','spinach','sweetpotato',
          'cowpea','artichoke','turnip','kousa-lub'],
 'field':['wheat','rice','maize','cotton','berseem','sugarbeet','peanut','sesame','barley','sunflower','soybean',
          'lentil','chickpea','flax','sugarcane','hibiscus','seedmelon'],
 'fruit':['citrus','mango','grape','strawberry','datepalm','olive','fig','pomegranate','banana','guava','peach',
          'plum','apricot','pear','apple','melon-watermelon','papaya','avocado','persimmon','kiwi','pricklypear',
          'cherimoya','almond','quince','minor-fruits'],
 'other':['cycadpalm'],
}

# المحاصيل اللي بنعمل لها صفحات جديدة بالتصميم الجديد — الأولوية والتمييز
PRIO = ['tomato','potato','cotton','mango','citrus','wheat','grape','cucumber']
NEW = {'tomato': 'tomato-diseases.html', 'potato': 'potato-diseases.html', 'cotton': 'cotton-pests.html', 'mango': 'mango-diseases.html', 'citrus': 'citrus-diseases.html', 'wheat': 'wheat-diseases.html', 'grape': 'grape-diseases.html', 'cucumber': 'cucumber-diseases.html'}   # الصفحات اللي خلصت فعلاً

def build():
    data = [c for c in json.load(open(os.path.join(BASE, 'data/amrad/index.json'), encoding='utf-8'))['crops'] if c['key'] != 'x00']
    by = {c['key']: c for c in data}
    total_entries = sum(c['n'] for c in data)

    # ترتيب: المحاصيل ذات الأولوية الأول جوه كل مجموعة
    order = []
    for gk, (glabel, keys) in GROUPS.items():
        keys = [k for k in keys if k in by]
        seq = ORD.get(gk, [])
        keys.sort(key=lambda k: (seq.index(k) if k in seq else 999, by[k]['ar']))
        order.append((gk, glabel, keys))
    missing = [k for k in by if k not in sum((v[1] for v in GROUPS.values()), [])]
    assert not missing, missing

    cards = []
    for gk, glabel, keys in order:
        for k in keys:
            c = by[k]
            newpage = NEW.get(k)
            href = newpage or f'crop-{k}.html'
            badge = '<span class="cr-new">دليل جديد</span>' if newpage else ''
            prio = ' prio' if k in PRIO else ''
            cards.append(
                f'<a class="cr-card{prio}" href="{href}" data-grp="{gk}" data-txt="{esc(c["ar"] + " " + k)}">'
                f'<span class="cr-th"><img src="images/heroes/{k}.jpg" alt="{esc(c["ar"])}" loading="lazy"></span>'
                f'<span class="cr-bd"><b>{esc(c["ar"])}</b><small>{ar(c["n"])} مدخل مرض وآفة</small></span>'
                f'{badge}</a>')
    grid = '\n'.join(cards)

    tabs = '<button class="cd-tab on" data-f="all">كل المحاصيل<svg viewBox="0 0 24 24" width="12" height="12" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round"><path d="M6 9l6 6 6-6"/></svg></button>'
    for gk, glabel, keys in order:
        tabs += (f'<button class="cd-tab" data-f="{gk}">{esc(glabel)} <i>{ar(len(keys))}</i>'
                 '<svg viewBox="0 0 24 24" width="12" height="12" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round"><path d="M6 9l6 6 6-6"/></svg></button>')

    page = f'''<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>فهرس المحاصيل — {ar(len(data))} محصول بأمراضها وآفاتها | اجرو تيك جروب</title>
<meta name="description" content="فهرس كل محاصيل أجروتك: {ar(len(data))} محصول مقسّمة لخضروات ومحاصيل حقلية وفاكهة، وكل محصول ليه صفحة بأمراضه وآفاته ومواده الفعالة.">
<meta name="theme-color" content="#085715">
<link rel="stylesheet" href="fonts/cairo.css?v=567">
<link rel="stylesheet" href="fonts/serif.css?v=1">
<link rel="stylesheet" href="shop.css?v=3">
<link rel="stylesheet" href="home-v2.css?v=6">
<link rel="stylesheet" href="crop-diseases.css?v=1">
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
      <a class="on" href="crops.html">المحاصيل</a>
      <a href="amrad.html">الأمراض</a>
      <a href="deficiency.html">نقص العناصر</a>
      <a href="actives.html">المستحضرات</a>
      <a href="weeds.html">الحشائش<span class="hot">جديد</span></a>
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
<section class="cd-hero" style="--hero-bg:url(images/hero-home.webp)">
  <div class="cd-wrap">
    <nav class="cd-crumb"><a href="index.html">الرئيسية</a><span class="sp">‹</span><a href="amrad.html">مكتبة أمراض النبات</a><span class="sp">‹</span><span class="cur">فهرس المحاصيل</span></nav>
    <div class="cd-hero-in">
      <div class="cd-hero-txt">
        <span class="cd-badge"><svg viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 21V11"/><path d="M12 13C9 13 6.5 11 6.5 7.5 10 7.5 12 9.5 12 13zM12 13c3 0 5.5-2 5.5-5.5C14 7.5 12 9.5 12 13z"/></svg> مكتبة أمراض النبات · كل المحاصيل</span>
        <h1 class="cd-h1">فهرس <em>المحاصيل</em></h1>
        <p class="cd-lead">اختار المحصول اللي بتزرعه وادخل على صفحته: أمراضه وآفاته، الأعراض، وخطوات المكافحة والمواد الفعالة المسجّلة في توصيات لجنة المبيدات ٢٠٢٦.</p>
        <div class="cd-stats">
          <div class="cd-stat"><svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 21V11"/><path d="M12 13C9 13 6.5 11 6.5 7.5 10 7.5 12 9.5 12 13zM12 13c3 0 5.5-2 5.5-5.5C14 7.5 12 9.5 12 13z"/></svg><div><b>{ar(len(data))}</b><span>محصول بصفحة مستقلة</span></div></div>
          <div class="cd-stat"><svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 20V10M10 20V4M16 20v-7M22 20H2"/></svg><div><b>{ar(total_entries)}</b><span>مدخل مرض وآفة ونقص عنصري</span></div></div>
          <div class="cd-stat"><svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3l7 3v6c0 4-3 7-7 9-4-2-7-5-7-9V6z"/><path d="M9 12l2 2 4-4"/></svg><div><b>{ar(len(NEW))}</b><span>صفحة محاصيل بالتصميم الجديد</span></div></div>
        </div>
      </div>
      <div class="cd-cropcard">
        <span class="ic"><img src="images/hero-home.webp" alt="محاصيل أجروتك" loading="lazy"></span>
        <b>دليل المحاصيل</b>
        <i class="lat">Crop Guide 2026</i>
        <span class="fam">{ar(len(order))} مجموعات: خضروات · حقلية · فاكهة · أخرى</span>
        <a href="amrad.html">أمراض المحاصيل ←</a>
      </div>
    </div>
  </div>
</section>

<section class="cd-sec">
  <div class="cd-wrap">
    <div class="cd-bar">
      <div class="cd-tabs" role="tablist">{tabs}</div>
      <div class="cd-tools">
        <div class="cd-search"><svg viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"><circle cx="11" cy="11" r="7"/><path d="M20 20l-3.6-3.6"/></svg><input id="cdq" type="search" placeholder="دوّر باسم المحصول…" aria-label="بحث في المحاصيل"></div>
        <div class="cd-count" id="cdcount">عرض <b>{ar(len(data))}</b> من {ar(len(data))} محصول</div>
      </div>
    </div>

    <div class="cr-grid" id="cdgrid">
{grid}
    </div>
    <p class="cd-empty" id="cdempty" hidden>مفيش محصول بالاسم ده. جرّب اسم تاني.</p>

    <div class="cd-help">
      <div class="cd-help-txt">
        <b>مش لاقي المحصول بتاعك؟</b>
        <span>ابعتلنا اسم المحصول أو صورة الإصابة، وهنقولك أقرب صفحة ليه والخطوة الجاية.</span>
        <div class="cd-points">
          <span><svg viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M3 8h3l2-2h8l2 2h3v11H3z"/><circle cx="12" cy="13" r="3.2"/></svg> تشخيص بالصور</span>
          <span><svg viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3l7 3v6c0 4-3 7-7 9-4-2-7-5-7-9V6z"/><path d="M9 12l2 2 4-4"/></svg> مشورة موثوقة</span>
          <span><svg viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 20V10M10 20V4M16 20v-7M22 20H2"/></svg> إدارة متكاملة</span>
        </div>
      </div>
      <div class="cd-help-act">
        <a class="cd-btn" href="camera.html">ارفع صورة وشخّص ←</a>
        <a class="cd-btn gh" href="https://wa.me/201101871185">كلّم مهندس زراعي ←</a>
      </div>
    </div>

    <p class="cd-note">كل محصول في الفهرس ليه صفحة مستقلة فيها أمراضه وآفاته وحالات نقص العناصر، بالأعراض وخطوات المكافحة والمواد الفعالة المسجّلة في توصيات لجنة المبيدات ٢٠٢٦.</p>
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
      cards=[].slice.call(document.querySelectorAll('.cr-card')),
      cnt=document.getElementById('cdcount'),
      empty=document.getElementById('cdempty'),
      cat='all', TOTAL={len(data)};
  function num(n){{ return String(n).replace(/\\d/g,function(d){{return '٠١٢٣٤٥٦٧٨٩'[d]}}); }}
  function upd(){{
    var t=(q.value||'').trim().toLowerCase(), n=0;
    cards.forEach(function(c){{
      var ok = (cat==='all' || c.getAttribute('data-grp')===cat) && (!t || c.getAttribute('data-txt').toLowerCase().indexOf(t)>-1);
      c.hidden=!ok; if(ok) n++;
    }});
    cnt.innerHTML='عرض <b>'+num(n)+'</b> من '+num(TOTAL)+' محصول';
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
    open(os.path.join(BASE, 'crops.html'), 'w', encoding='utf-8').write(page)
    print('wrote crops.html', len(page), 'bytes;', len(cards), 'crops')

if __name__ == '__main__':
    build()
