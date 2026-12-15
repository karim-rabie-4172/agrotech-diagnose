# -*- coding: utf-8 -*-
"""مولّد صفحة مرض واحدة (نفس عائلة صفحات أمراض المحصول).
البيانات كلها من data/amrad/<crop>.json — صور، أعراض، خطوات مكافحة، مواد فعالة بالجرعة وفترة الأمان."""
import json, os, re, html

BASE = os.path.dirname(os.path.abspath(__file__))
AR = '٠١٢٣٤٥٦٧٨٩'
def ar(n): return ''.join(AR[int(c)] if c.isdigit() else c for c in str(n))
def esc(s): return html.escape(s or '', quote=True)

PAGES = {
 'disease-tomato-late-blight': dict(
   crop='tomato', idx=8, out='disease-tomato-late-blight.html',
   title='اللفحة المتأخرة', title_en='Late Blight', sci='Phytophthora infestans',
   sev='شديد', cat='مرض فطري',
   hero_bg='images/heroes/leaf-tomato.jpg',
   hero_credit='صورة الخلفية: Tomato Plant Leaves 02 — Sabina Bajracharya — CC BY-SA 4.0 (Wikimedia Commons)',
   crumb=[('index.html','الرئيسية'),('amrad.html','مكتبة أمراض النبات'),('tomato-diseases.html','أمراض الطماطم'),(None,'اللفحة المتأخرة')],
   parent=('tomato-diseases.html','أمراض الطماطم'),
 ),
}

def steps(txt, n=8):
    out = []
    for part in re.split(r'[.؛]', re.sub(r'\s+', ' ', txt or '')):
        part = part.strip(' ،')
        if 15 <= len(part) <= 160:
            out.append(part)
        if len(out) >= n:
            break
    return out

def build(key):
    C = PAGES[key]
    data = json.load(open(os.path.join(BASE, C['crop'] and f'data/amrad/{C["crop"]}.json'), encoding='utf-8'))
    it = data[C['idx']]
    imgs = [p for p in (it.get('images') or []) if p and os.path.exists(os.path.join(BASE, p))]
    acts = it.get('actives') or []
    sy = re.sub(r'\s+', ' ', it.get('symptoms') or '').strip()
    lead = re.split(r'(?<=[.؟])\s+', sy)[0] if sy else ''
    st = steps(it.get('control'))

    rows = ''.join(
        f'<tr><td class="tr">{esc(a.get("trade"))}</td><td>{esc(a.get("actives"))}</td>'
        f'<td class="ltr">{esc((a.get("rate") or "").split("—")[0].strip())}</td>'
        f'<td>{esc(a.get("phi"))}</td></tr>'
        for a in acts)

    gallery = ''.join(
        f'<figure class="dp-shot"><img src="{esc(p)}" alt="{esc(C["title"])}" loading="lazy"></figure>' for p in imgs)

    steps_html = ''.join(
        f'<div class="dp-step"><span class="n">{ar(i+1)}</span><p>{esc(s)}</p></div>' for i, s in enumerate(st))

    sevcls = {'شديد':'s3','عالي':'s2','متوسط':'s1'}[C['sev']]

    page = f'''<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(C['title'])} في الطماطم — الأعراض والمكافحة والمواد الفعالة | اجرو تيك جروب</title>
<meta name="description" content="{esc(C['title'])} ({esc(C['title_en'])}): الأعراض، الظروف المناسبة للانتشار، خطوات المكافحة، و{ar(len(acts))} مادة فعالة مسجّلة بالجرعة وفترة الأمان.">
<meta name="theme-color" content="#085715">
<link rel="stylesheet" href="fonts/cairo.css?v=567">
<link rel="stylesheet" href="fonts/serif.css?v=1">
<link rel="stylesheet" href="shop.css?v=3">
<link rel="stylesheet" href="home-v2.css?v=6">
<link rel="stylesheet" href="crop-diseases.css?v=1">
<link rel="stylesheet" href="disease-page.css?v=1">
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
<section class="cd-hero" style="--hero-bg:url({esc(C['hero_bg'])})">
  <div class="cd-wrap">
    <nav class="cd-crumb">{''.join((f'<a href="{u}">{esc(t)}</a>' if u else f'<span class="cur">{esc(t)}</span>') + ('<span class="sp">‹</span>' if i < len(C['crumb'])-1 else '') for i,(u,t) in enumerate(C['crumb']))}</nav>
    <div class="cd-hero-in">
      <div class="cd-hero-txt">
        <span class="cd-badge"><svg viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3l7 3v6c0 4-3 7-7 9-4-2-7-5-7-9V6z"/><path d="M9 12l2 2 4-4"/></svg> مكتبة أمراض النبات · الطماطم</span>
        <h1 class="cd-h1">{esc(C['title'])} <em>{esc(C['title_en'])}</em></h1>
        <p class="cd-lead">{esc(lead)}</p>
        <div class="cd-stats">
          <div class="cd-stat"><svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3l7 3v6c0 4-3 7-7 9-4-2-7-5-7-9V6z"/></svg><div><b>{ar(len(acts))}</b><span>مادة فعالة مسجّلة</span></div></div>
          <div class="cd-stat"><svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M10.3 3.9L2.6 17a2 2 0 0 0 1.7 3h15.4a2 2 0 0 0 1.7-3L13.7 3.9a2 2 0 0 0-3.4 0z"/><path d="M12 9v4M12 17h.01"/></svg><div><b>خطورة {esc(C['sev'])}</b><span>{esc(C['cat'])} سريع الانتشار</span></div></div>
          <div class="cd-stat"><svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 20V10M10 20V4M16 20v-7M22 20H2"/></svg><div><b>٢٠٢٦</b><span>توصيات لجنة المبيدات</span></div></div>
        </div>
      </div>
      <div class="cd-cropcard">
        <span class="ic"><img src="images/heroes/leaf-tomato.jpg" alt="الطماطم" loading="lazy"></span>
        <b>المسبب</b>
        <i class="lat">{esc(C['sci'])}</i>
        <span class="fam">المحصول: الطماطم · العائلة الباذنجانية</span>
        <a href="{esc(C['parent'][0])}">كل أمراض الطماطم ←</a>
      </div>
    </div>
  </div>
</section>

<section class="cd-sec">
  <div class="cd-wrap">
    <div class="dp-grid">
      <div class="dp-main">
        <div class="dp-panel">
          <h2 class="ir-h2" style="font-size:22px">الأعراض على النبات</h2>
          <p class="dp-text">{esc(sy)}</p>
        </div>

        <div class="dp-panel">
          <h2 class="ir-h2" style="font-size:22px">صور الإصابة</h2>
          <div class="dp-shots">{gallery}</div>
          <p class="cd-credits"><b>المصدر:</b> {esc((it.get('img_src') or '').replace('المصدر: ',''))}</p>
        </div>

        <div class="dp-panel">
          <h2 class="ir-h2" style="font-size:22px">خطوات المكافحة والوقاية</h2>
          <div class="dp-steps">{steps_html}</div>
        </div>

        <div class="dp-panel">
          <h2 class="ir-h2" style="font-size:22px">المواد الفعالة المسجّلة</h2>
          <p class="cd-sub">{ar(len(acts))} مستحضر مسجّل على الطماطم ضد اللفحة المتأخرة — الاسم التجاري والمادة الفعالة والجرعة وفترة الأمان زي ما وردوا في توصيات لجنة المبيدات ٢٠٢٦.</p>
          <div class="dp-tablewrap">
            <table class="dp-table">
              <thead><tr><th>الاسم التجاري</th><th>المادة الفعالة</th><th>الجرعة</th><th>فترة الأمان</th></tr></thead>
              <tbody>{rows}</tbody>
            </table>
          </div>
          <p class="cd-note">الجرعة المكتوبة هي الموصى بها لكل ١٠٠ لتر ماء أو للفدان زي ما وردت في التوصيات. راجع الملصق قبل الرش والتزم بفترة الأمان قبل الحصاد.</p>
        </div>
      </div>

      <aside class="dp-side">
        <div class="dp-card">
          <h3>مختصر سريع</h3>
          <ul>
            <li><b>المسبب:</b> {esc(C['sci'])}</li>
            <li><b>النوع:</b> {esc(C['cat'])}</li>
            <li><b>الخطورة:</b> {esc(C['sev'])}</li>
            <li><b>المحصول:</b> الطماطم</li>
            <li><b>عدد المواد الفعالة:</b> {ar(len(acts))}</li>
          </ul>
        </div>
        <div class="dp-card gold">
          <h3>محتاج تشخيص؟</h3>
          <p>ارفع صورة واضحة للإصابة وهنراجعها معاك ونقولك السبب والخطوة الجاية.</p>
          <a class="cd-btn" href="camera.html">ارفع صورة وشخّص ←</a>
          <a class="cd-btn gh" href="https://wa.me/201101871185">كلّم مهندس زراعي ←</a>
        </div>
      </aside>
    </div>

    <p class="cd-credits"><b>مصادر الصور:</b> {esc((it.get('img_src') or '').replace('المصدر: ',''))} · {esc(C['hero_credit'])}</p>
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

</body>
</html>
'''
    open(os.path.join(BASE, C['out']), 'w', encoding='utf-8').write(page)
    print('wrote', C['out'], len(page), 'bytes | images:', len(imgs), '| actives:', len(acts), '| steps:', len(st))

if __name__ == '__main__':
    for k in PAGES:
        build(k)
