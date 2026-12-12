#!/usr/bin/env python3
"""يبني sections.html: كل أقسام الموقع كأزرار مجمّعة. القايمة من ملفات الموقع نفسها."""
import io, json, os, re

CROPS = json.load(io.open('data/crops.json', encoding='utf-8'))


def title_of(f):
    if not os.path.exists(f):
        return None
    s = io.open(f, encoding='utf-8', errors='ignore').read(6000)
    m = re.search(r'<title>(.*?)</title>', s, re.S)
    t = (m.group(1) if m else f).split('|')[0].strip()
    return t or f


GROUPS = [
    ('المحاصيل', 'ابدأ من المحصول اللي في إيدك', [
        ('crops.html', 'فهرس كل المحاصيل'), ('crops-veg.html', 'الخضر'), ('crops-field.html', 'المحاصيل الحقلية'),
        ('crops-fruit.html', 'الفاكهة'), ('crop.html', 'دوّر على محصول'),
    ], [( 'crop-%s.html' % c['key'], c['name']) for c in CROPS]),
    ('الأمراض والآفات', 'اعرف المشكلة، ووصل للمستحضر المسجّل', [
        ('diseases-index.html', 'فهرس الأمراض والآفات'), ('diseases-index-images.html', 'الفهرس بالصور'),
        ('diseases.html', 'بحث بالمرض'), ('symptoms.html', 'دليل الأعراض بالمقلوب'),
        ('diagnose.html', 'التشخيص بالخطوات'), ('weeds.html', 'الحشائش'),
        ('library.html', 'مكتبة الأمراض والمبيدات'), ('enemies.html', 'دليل الأعداء الطبيعية'),
        ('biocontrol.html', 'المكافحة الحيوية'),
    ], []),
    ('المستحضرات والأدوية', 'الأسماء التجارية، المواد الفعالة، والجرعات', [
        ('products.html', 'دليل المستحضرات'), ('book2026.html', 'التوصيات ٢٠٢٦'),
        ('actives.html', 'دليل المادة الفعالة'), ('companies.html', 'الشركات والتوكيلات'),
        ('rx.html', 'الروشتة الزراعية'), ('compare.html', 'مقارنة مبيدين'),
        ('pgrbook.html', 'المواد الفعالة ومنظمات النمو'), ('banned.html', 'الممنوع والمقيّد'),
        ('counterfeit.html', 'اعرف المبيد المضروب'), ('safety.html', 'السلامة والإسعافات'),
        ('group-warn.html', 'تنبيه تكرار مجموعة المقاومة'), ('terms.html', 'مصطلحات الموقع'),
    ], []),
    ('الأدوات والحاسبات', 'احسب واقرر قبل ما ترش', [
        ('spray.html', 'حاسبة الرش وفترة الأمان'), ('spray-calc.html', 'حاسبة محلول الرش'),
        ('tank.html', 'حاسبة التانك'), ('mix.html', 'حاسبة الخلط والتوافق'),
        ('convert.html', 'محوّل الجرعات'), ('density.html', 'حاسبة كثافة الزراعة'),
        ('sizing.html', 'التحجيم'), ('phi.html', 'عدّاد فترة الأمان'),
        ('when.html', 'إمتى ترش؟'), ('spray-weather.html', 'الرش في المطر والحر'),
        ('forecast.html', 'النشرة الجوية ٧ أيام'), ('calendar.html', 'تقويم الرش الشهري'),
        ('season.html', 'التقويم الموسمي'), ('prices.html', 'أسعار السوق'),
        ('alerts.html', 'تنبيهات الموسم'), ('today.html', 'حالة مزرعتي النهاردة'),
        ('camera.html', 'شخّص نباتك من صورة'), ('quiz.html', 'امتحن نفسك'),
        ('qr.html', 'QR لكل محصول'), ('farm.html', 'سجل المزرعة'),
        ('log.html', 'سجل الرشات'), ('myfarm.html', 'مزرعتي'),
        ('reports.html', 'بلاغات الإصابة'), ('program.html', 'برنامج الرش الموسمي'),
    ], []),
    ('الأدلة والإرشاد', 'أدلة المحصول والتغذية والمكافحة', [
        ('fert.html', 'التسميد لكل محصول'), ('pgr.html', 'منظمات النمو'),
        ('flowering.html', 'التزهير'), ('planting.html', 'مسافات الزراعة'),
        ('nutrients.html', 'نقص العناصر'), ('rotation.html', 'الدورة الزراعية'),
        ('mistakes.html', 'أخطاء الرش الشائعة'), ('control.html', 'إرشادات المكافحة ١–٦'),
        ('faq.html', 'أسئلة المزارعين'), ('questions.html', 'أسئلة الفلاحين وإجاباتها'),
    ], []),
    ('المجلة', 'غرسة والمقالات', [
        ('ghersa.html', 'مجلة غرسة'), ('articles.html', 'كل المقالات'),
        ('daily.html', 'المقال اليومي'), ('ghersa-white-rot.html', 'غرسة: العفن الأبيض في البصل'),
        ('ghersa-wheat-weeds.html', 'غرسة: حشائش القمح'),
        ('ghersa-preview-strawberry.html', 'غرسة: الفراولة'),
    ], []),
    ('الوسائط', 'فيديو وصوت وصور', [
        ('videos.html', 'الفيديوهات'), ('audio.html', 'الشرح الصوتي'),
        ('audio-notes.html', 'ملاحظات بالصوت'), ('gallery.html', 'معرض الصور'),
        ('photos.html', 'صور الأمراض'), ('photos-veg.html', 'صور الخضر'),
        ('photos-tomato.html', 'الطماطم'), ('photos-potato.html', 'البطاطس'),
        ('photos-onion.html', 'البصل'), ('photos-garlic.html', 'الثوم'),
        ('photos-pepper.html', 'الفلفل'), ('photos-beans.html', 'الفاصوليا'),
        ('photos-strawberry.html', 'الفراولة'),
    ], []),
    ('الكتب والمراجع', 'بطاقات ومراجع وحقوق', [
        ('cards.html', 'بطاقات الرش PDF'), ('sources.html', 'المراجع'),
        ('image-credits.html', 'حقوق الصور'),
    ], []),
    ('عن الموقع', 'مين ورا اجرو تيك وتواصل معانا', [
        ('about.html', 'كريم ربيع — السيرة'), ('visit.html', 'اطلب زيارة'),
        ('index.html#contact', 'تواصل معنا'), ('sitemap.html', 'خريطة الموقع'),
        ('en/index.html', 'English'),
    ], []),
]

CSS = """
*{box-sizing:border-box}
body{margin:0;background:#0b2e22;color:#eaf3ec;font-family:'Cairo',system-ui,Tahoma,sans-serif;font-weight:600;line-height:1.7}
a{color:inherit;text-decoration:none}
.top{position:sticky;top:0;z-index:9;background:#0b2e22f2;backdrop-filter:blur(8px);border-bottom:1px solid #c8a24a44;padding:10px 0}
.w{max-width:1080px;margin:0 auto;padding:0 14px}
.brand{display:flex;align-items:center;gap:10px;font-weight:900;font-size:17px;color:#f4e4b6}
.brand img{width:34px;height:34px;border-radius:9px;background:#fff;padding:2px}
.hero{padding:26px 0 6px}
h1{margin:0 0 6px;font-size:27px;color:#fff;line-height:1.35}
.sub{margin:0;color:#b9cdc0;font-size:14.5px}
.search{margin:16px 0 4px;display:flex;gap:8px}
.search input{flex:1;background:#123c2d;border:1px solid #2c5b45;color:#eaf3ec;border-radius:14px;padding:13px 15px;font-family:inherit;font-size:15px;font-weight:700}
.search input::placeholder{color:#7e9a8b}
.grp{margin:26px 0 0}
.grp h2{margin:0 0 3px;font-size:19px;color:#f4e4b6;display:flex;align-items:center;gap:8px}
.grp h2:before{content:"";width:6px;height:20px;border-radius:3px;background:#c8a24a;display:inline-block}
.grp p{margin:0 0 12px;color:#9db3a5;font-size:13.5px}
.grid{display:grid;grid-template-columns:1fr 1fr;gap:10px}
@media(min-width:620px){.grid{grid-template-columns:repeat(3,1fr)}}
@media(min-width:900px){.grid{grid-template-columns:repeat(4,1fr)}}
.btn{display:flex;align-items:center;justify-content:space-between;gap:8px;min-height:56px;padding:12px 14px;border-radius:16px;
     background:linear-gradient(180deg,#15402f,#11362a);border:1px solid #2c5b45;color:#eaf3ec;font-size:15px;font-weight:800;
     box-shadow:0 4px 12px #00000030}
.btn:active{transform:scale(.985)}
.btn.gold{background:linear-gradient(180deg,#c8a24a,#a9832f);border-color:#e2c374;color:#241a05}
.btn .ar{opacity:.55;font-size:13px;font-weight:800}
.btn .nm{flex:1}
.foot{margin:34px 0 40px;color:#8ba494;font-size:13px;text-align:center}
.foot a{color:#c8a24a}
.hide{display:none!important}
"""

JS = """
(function(){
  var q=document.getElementById('q');
  if(!q) return;
  q.addEventListener('input',function(){
    var v=q.value.trim();
    var btns=document.querySelectorAll('.btn');
    for(var i=0;i<btns.length;i++){
      var t=(btns[i].textContent||'');
      btns[i].classList.toggle('hide', v && t.indexOf(v)===-1);
    }
    var grps=document.querySelectorAll('.grp');
    for(var j=0;j<grps.length;j++){
      var vis=grps[j].querySelectorAll('.btn:not(.hide)').length;
      grps[j].classList.toggle('hide', vis===0);
    }
  });
})();
"""


def render():
    parts = []
    total = 0
    for name, hint, links, extra in GROUPS:
        rows = []
        for href, label in links:
            f = href.split('#')[0]
            if not os.path.exists(f):
                continue
            t = label or title_of(f) or f
            rows.append((href, t))
        for href, label in extra:
            if os.path.exists(href):
                rows.append((href, label))
        if not rows:
            continue
        total += len(rows)
        btns = ''.join('<a class="btn%s" href="%s"><span class="nm">%s</span><span class="ar">‹</span></a>'
                       % (' gold' if i == 0 else '', h, t) for i, (h, t) in enumerate(rows))
        parts.append('<section class="grp"><h2>%s</h2><p>%s</p><div class="grid">%s</div></section>' % (name, hint, btns))

    html = """<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>كل أقسام الموقع — اجرو تيك جروب</title>
<meta name="description" content="كل أقسام موقع اجرو تيك جروب في مكان واحد: المحاصيل، الأمراض والآفات، المستحضرات، الحاسبات، المجلة، الوسائط والمراجع.">
<link rel="stylesheet" href="fonts/cairo.css?v=573">
<style>%s</style>
</head>
<body>
<div class="top"><div class="w"><a class="brand" href="index.html"><img src="images/brand/logo-2026-group.jpg" alt="">اجرو تيك جروب</a></div></div>
<div class="w hero">
  <h1>كل أقسام الموقع</h1>
  <p class="sub">%d قسم في %d مجموعات. دوس على أي زرار يوديك على طول.</p>
  <div class="search"><input id="q" type="search" placeholder="دوّر على قسم… مثال: حاسبة، طماطم، أسعار" aria-label="بحث في الأقسام"></div>
</div>
<div class="w">
%s
  <p class="foot">القايمة دي مبنية من صفحات الموقع نفسها. لو قسم مش موجود هنا، يبقى مش منشور على الموقع. · <a href="index.html">الرئيسية</a> · <a href="sitemap.html">خريطة الموقع</a></p>
</div>
<script>%s</script>
<script src="js/pwa-install.js?v=573" defer></script>
<script>if("serviceWorker" in navigator){window.addEventListener("load",function(){navigator.serviceWorker.register("sw.js?v=573").catch(function(){})})}</script>
</body>
</html>
""" % (CSS, total, len(GROUPS), '\n'.join(parts), JS)
    io.open('sections.html', 'w', encoding='utf-8').write(html)
    print('sections.html: %d links, %d groups, %d bytes' % (total, len(GROUPS), len(html)))


if __name__ == '__main__':
    render()
