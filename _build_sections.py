import io, json, os, re, glob

CROPS = json.load(io.open('data/crops.json', encoding='utf-8'))


def title_of(f):
    if not os.path.exists(f):
        return None
    s = io.open(f, encoding='utf-8', errors='ignore').read(6000)
    m = re.search(r'<title>(.*?)</title>', s, re.S)
    return ((m.group(1) if m else f).split('|')[0].strip() or f)


def numbered(crop):
    out = []
    for n in range(1, 41):
        f = 'disease-%s-%d.html' % (crop, n)
        if os.path.exists(f):
            out.append((f, title_of(f)))
    return out


def all_diseases():
    numbered_list, named = [], []
    for f in sorted(glob.glob('disease-*.html')):
        m = re.match(r'disease-(.+)-(\d+)\.html$', f)
        if m:
            numbered_list.append((f, title_of(f)))
        else:
            named.append((f, title_of(f)))
    return numbered_list, named


NUMD, NAMED = all_diseases()
WEEDS = [(f, title_of(f)) for f in sorted(glob.glob('weed-*.html'))]
ARTICLES = [(f, title_of(f)) for f in sorted(glob.glob('article-*.html'))]
GALLERY = [(f, title_of(f)) for f in sorted(glob.glob('gallery-*.html'))]

CROPS_LIST = [('crop-%s.html' % c['key'], c['name']) for c in CROPS]
CROPS_LIST = [(h, t) for h, t in CROPS_LIST if os.path.exists(h)]

FAMILIES = [
    ('المحاصيل', 'كل محصول بزر، ومعه فهارس الخضر والحقلي والفاكهة', 68,
     [('crops.html', 'فهرس المحاصيل'), ('crops-veg.html', 'الخضر'), ('crops-field.html', 'المحاصيل الحقلية'),
      ('crops-fruit.html', 'الفاكهة'), ('crop.html', 'دوّر على محصول')] + CROPS_LIST),
    ('الأمراض المرقّمة', 'صفحات الأمراض المصوّرة المرقّمة لكل محصول', len(NUMD),
     [('diseases-index.html', 'فهرس الأمراض')] + NUMD),
    ('الأمراض المسمّاة', 'صفحات الأمراض بأسمائها', len(NAMED),
     [('diseases-index.html', 'فهرس الأمراض'), ('diseases.html', 'بحث بالمرض'), ('symptoms.html', 'دليل الأعراض'),
      ('diagnose.html', 'التشخيص بالخطوات'), ('library.html', 'مكتبة الأمراض'), ('diseases-index-images.html', 'الفهرس بالصور')] + NAMED),
    ('الحشائش', 'حشائش المحاصيل ومكافحتها', len(WEEDS), [('weeds.html', 'الحشائش')] + WEEDS),
    ('المستحضرات والأدوية', 'أسماء تجارية ومواد فعالة وجرعات', 12,
     [('products.html', 'دليل المستحضرات'), ('book2026.html', 'التوصيات ٢٠٢٦'), ('actives.html', 'المادة الفعالة'),
      ('companies.html', 'الشركات والتوكيلات'), ('rx.html', 'الروشتة'), ('compare.html', 'مقارنة مبيدين'),
      ('pgrbook.html', 'المواد الفعالة ومنظمات النمو'), ('banned.html', 'الممنوع والمقيّد'),
      ('counterfeit.html', 'المبيد المضروب'), ('safety.html', 'السلامة والإسعاف'),
      ('group-warn.html', 'تكرار مجموعة المقاومة'), ('terms.html', 'المصطلحات')]),
    ('الأدوات والحاسبات', 'احسب واقرر قبل الرش', 24,
     [('spray.html', 'حاسبة الرش'), ('spray-calc.html', 'محلول الرش'), ('tank.html', 'حاسبة التانك'),
      ('mix.html', 'الخلط والتوافق'), ('convert.html', 'محوّل الجرعات'), ('density.html', 'كثافة الزراعة'),
      ('sizing.html', 'التحجيم'), ('phi.html', 'عدّاد فترة الأمان'), ('when.html', 'إمتى ترش؟'),
      ('spray-weather.html', 'الرش في المطر والحر'), ('forecast.html', 'النشرة الجوية'),
      ('calendar.html', 'تقويم الرش'), ('season.html', 'التقويم الموسمي'), ('prices.html', 'أسعار السوق'),
      ('alerts.html', 'تنبيهات الموسم'), ('today.html', 'حالة مزرعتي'), ('camera.html', 'شخّص من صورة'),
      ('quiz.html', 'امتحن نفسك'), ('qr.html', 'QR لكل محصول'), ('farm.html', 'سجل المزرعة'),
      ('log.html', 'سجل الرشات'), ('myfarm.html', 'مزرعتي'), ('reports.html', 'بلاغات الإصابة'),
      ('program.html', 'برنامج الرش الموسمي')]),
    ('الأدلة والإرشاد', 'أدلة المحصول والتغذية', 10,
     [('fert.html', 'التسميد'), ('pgr.html', 'منظمات النمو'), ('flowering.html', 'التزهير'),
      ('planting.html', 'مسافات الزراعة'), ('nutrients.html', 'نقص العناصر'), ('rotation.html', 'الدورة الزراعية'),
      ('mistakes.html', 'أخطاء الرش'), ('control.html', 'إرشادات المكافحة'), ('faq.html', 'أسئلة المزارعين'),
      ('questions.html', 'أسئلة الفلاحين')]),
    ('المجلة', 'غرسة والمقالات', len(ARTICLES) + 5,
     [('ghersa.html', 'مجلة غرسة'), ('articles.html', 'كل المقالات'), ('daily.html', 'المقال اليومي'),
      ('ghersa-white-rot.html', 'غرسة: العفن الأبيض'), ('ghersa-wheat-weeds.html', 'غرسة: حشائش القمح'),
      ('ghersa-preview-strawberry.html', 'غرسة: الفراولة')] + ARTICLES),
    ('الوسائط', 'فيديو وصوت وصور', len(GALLERY) + 13,
     [('videos.html', 'الفيديوهات'), ('audio.html', 'الشرح الصوتي'), ('audio-notes.html', 'ملاحظات بالصوت'),
      ('gallery.html', 'معرض الصور'), ('photos.html', 'صور الأمراض'), ('photos-veg.html', 'صور الخضر'),
      ('photos-tomato.html', 'الطماطم'), ('photos-potato.html', 'البطاطس'), ('photos-onion.html', 'البصل'),
      ('photos-garlic.html', 'الثوم'), ('photos-pepper.html', 'الفلفل'), ('photos-beans.html', 'الفاصوليا'),
      ('photos-strawberry.html', 'الفراولة'), ('enemies.html', 'الأعداء الطبيعية'), ('biocontrol.html', 'المكافحة الحيوية')] + GALLERY),
    ('الكتب والمراجع', 'بطاقات ومراجع وحقوق', 3,
     [('cards.html', 'بطاقات الرش PDF'), ('sources.html', 'المراجع'), ('image-credits.html', 'حقوق الصور')]),
    ('عن الموقع', 'السيرة وتواصل', 5,
     [('about.html', 'كريم ربيع — السيرة'), ('visit.html', 'اطلب زيارة'), ('index.html#contact', 'تواصل معنا'),
      ('sitemap.html', 'خريطة الموقع'), ('en/index.html', 'English')]),
]

CSS = """
*{box-sizing:border-box}
body{margin:0;background:#0b2e22;color:#eaf3ec;font-family:'Cairo',system-ui,Tahoma,sans-serif;font-weight:600;line-height:1.7}
a{color:inherit;text-decoration:none}
.top{position:sticky;top:0;z-index:9;background:#0b2e22f2;backdrop-filter:blur(8px);border-bottom:1px solid #c8a24a44;padding:10px 0}
.w{max-width:1080px;margin:0 auto;padding:0 14px}
.brand{display:flex;align-items:center;gap:10px;font-weight:900;font-size:17px;color:#f4e4b6}
.brand img{width:34px;height:34px;border-radius:9px;background:#fff;padding:2px}
.hero{padding:22px 0 4px}
h1{margin:0 0 6px;font-size:26px;color:#fff;line-height:1.35}
.sub{margin:0;color:#b9cdc0;font-size:14px}
.search{margin:14px 0 6px}
.search input{width:100%;background:#123c2d;border:1px solid #2c5b45;color:#eaf3ec;border-radius:14px;padding:13px 15px;font-family:inherit;font-size:15px;font-weight:700}
.search input::placeholder{color:#7e9a8b}
.fam{margin:10px 0 0;background:linear-gradient(180deg,#15402f,#11362a);border:1px solid #2c5b45;border-radius:16px;overflow:hidden}
.fam>summary{display:flex;align-items:center;gap:10px;padding:15px 15px;cursor:pointer;list-style:none;font-weight:900;font-size:16.5px;color:#f4e4b6}
.fam>summary::-webkit-details-marker{display:none}
.fam>summary .cnt{margin-inline-start:auto;background:#c8a24a;color:#1d1503;border-radius:999px;padding:2px 10px;font-size:12.5px;font-weight:900}
.fam>summary .ar{transition:transform .18s ease;font-size:13px;color:#c8a24a}
.fam[open]>summary .ar{transform:rotate(180deg)}
.fam .hint{padding:0 15px 10px;color:#9db3a5;font-size:12.5px;margin:0}
.grid{display:grid;grid-template-columns:1fr 1fr;gap:8px;padding:0 12px 14px}
@media(min-width:620px){.grid{grid-template-columns:repeat(3,1fr)}}
@media(min-width:900px){.grid{grid-template-columns:repeat(4,1fr)}}
.btn{display:flex;align-items:center;justify-content:space-between;gap:8px;min-height:50px;padding:10px 12px;border-radius:13px;
     background:#0e3327;border:1px solid #2c5b45;color:#eaf3ec;font-size:14px;font-weight:800;line-height:1.35}
.btn:active{transform:scale(.985)}
.btn .ar{opacity:.45;font-size:12px}
.foot{margin:28px 0 36px;color:#8ba494;font-size:13px;text-align:center}
.foot a{color:#c8a24a}
.hide{display:none!important}
"""

JS = """
(function(){
  var q=document.getElementById('q'); if(!q) return;
  q.addEventListener('input',function(){
    var v=q.value.trim();
    document.querySelectorAll('.btn').forEach(function(b){
      b.classList.toggle('hide', v && (b.textContent||'').indexOf(v)===-1);
    });
    document.querySelectorAll('.fam').forEach(function(f){
      var vis=f.querySelectorAll('.btn:not(.hide)').length;
      f.classList.toggle('hide', vis===0);
      if(v) f.open = vis>0;
    });
  });
})();
"""


def render():
    fams = []
    total = 0
    for name, hint, count, links in FAMILIES:
        rows = [(h, t) for h, t in links if os.path.exists(h.split('#')[0])]
        if not rows:
            continue
        total += len(rows)
        btns = ''.join('<a class="btn" href="%s"><span class="nm">%s</span><span class="ar">‹</span></a>' % (h, t) for h, t in rows)
        fams.append('<details class="fam"><summary><span>%s</span><span class="cnt">%d</span><i class="ar">▾</i></summary>'
                    '<p class="hint">%s</p><div class="grid">%s</div></details>' % (name, len(rows), hint, btns))

    html = """<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>كل أقسام الموقع — اجرو تيك جروب</title>
<meta name="description" content="كل أقسام موقع اجرو تيك جروب مجموعة في مكان واحد: المحاصيل، الأمراض، الحشائش، المستحضرات، الأدوات، المجلة، الوسائط والمراجع.">
<link rel="stylesheet" href="fonts/cairo.css?v=573">
<style>%s</style>
</head>
<body>
<div class="top"><div class="w"><a class="brand" href="index.html"><img src="images/brand/logo-2026-group.jpg" alt="">اجرو تيك جروب</a></div></div>
<div class="w hero">
  <h1>كل أقسام الموقع</h1>
  <p class="sub">%d عيلة، %d صفحة. دوس على العيلة تفتح صفحاتها.</p>
  <div class="search"><input id="q" type="search" placeholder="دوّر على قسم… مثال: حاسبة، طماطم، أسعار" aria-label="بحث في الأقسام"></div>
</div>
<div class="w">
%s
  <p class="foot">القايمة من صفحات الموقع نفسها. · <a href="index.html">الرئيسية</a> · <a href="sitemap.html">خريطة الموقع</a></p>
</div>
<script>%s</script>
<script src="js/pwa-install.js?v=573" defer></script>
<script>if("serviceWorker" in navigator){window.addEventListener("load",function(){navigator.serviceWorker.register("sw.js?v=573").catch(function(){})})}</script>
<script src="js/all-sections.js?v=573" defer></script>
</body>
</html>
""" % (CSS, len(fams), total, '\n'.join(fams), JS)
    io.open('sections.html', 'w', encoding='utf-8').write(html)
    print('sections.html: %d families, %d links, %d bytes' % (len(fams), total, len(html)))


if __name__ == '__main__':
    render()
