import json, collections

phi = json.load(open('data/phi.json'))
bad = {'—', '-', '', 'غير محدد', 'غير معروف'}
rows = [r for r in phi if r.get('trade') and r['trade'].strip() not in bad and len(r['trade'].strip()) > 1
        and r.get('active_ar') and r.get('phi') is not None and r.get('crop')]
tc = collections.Counter(r['trade'] for r in rows)
picks = []
for trade, _ in tc.most_common(14):
    rs = [r for r in rows if r['trade'] == trade]
    crop = collections.Counter(r['crop'] for r in rs).most_common(1)[0][0]
    r = [x for x in rs if x['crop'] == crop][0]
    if 'توتا' in r['pest'] or r['crop'] in [x['crop'] for x in picks]:
        continue
    picks.append(r)
    if len(picks) == 4:
        break

DISEASES = [
    ('اللفحة المتأخرة في البطاطس', 'البطاطس', 'disease-potato-late-blight.html', 'images/amrad/amrad-potato-d4.webp'),
    ('البياض الدقيقى في العنب', 'العنب', 'disease-grape-powdery-mildew.html', 'images/amrad/amrad-grape-p145.webp'),
    ('سوسة النخيل الحمراء', 'النخيل', 'disease-datepalm-red-palm-weevil.html', 'images/amrad/ins-rpw.webp'),
]

ARTICLES = [
    ('آفات', 'الذبابة البيضاء: المواد اللي بتأثر على جنس B وجنس Q', 'article-whitefly-biotype-actives.html'),
    ('مكافحة حيوية', 'الترايكوديرما: فطر نافع في التربة — السلالات، الشغل، وأسباب الفشل', 'article-trichoderma.html'),
    ('مكافحة', 'عسر المياه: العدو الخفي للرش والتسميد', 'article-water-hardness.html'),
]

SERVICES = [
    ('تشخيص أمراض وآفات', 'بطاقة لكل محصول: الأعراض بالصور والفرق بينها وبين المشاكل الشبهة.', 'amrad.html'),
    ('برامج مكافحة', 'خطط رش بالمادة الفعالة والجرعة وفترة الأمان.', 'control.html'),
    ('استشارة ميدانية', 'ابعت صورة العَرَض على واتساب، والرد بالتشخيص والجرعة.', 'https://wa.me/201101871185'),
]

WA = 'https://wa.me/201101871185'
FONTS = '<link rel="stylesheet" href="fonts/rubik.css"><link rel="stylesheet" href="fonts/cairo.css"><link rel="stylesheet" href="fonts/serif.css">'
LOGO = 'images/brand/logo-mark.png'
HERO_IMG = 'images/heroes/tomato.jpg'


def footer(dark=True):
    return f"""
<footer class="ft"><div class="wrap">
  <div class="cols">
    <div>
      <div class="brand"><img src="{LOGO}" alt="اجرو تيك جروب"><span><b>اجرو تيك جروب</b><i>AGROTECH GROUP</i></span></div>
      <p>دليل مصري لتشخيص أمراض النبات والآفات ونقص العناصر — بقلم م. كريم ربيع، مهندس مكافحة آفات، الإسكندرية.</p>
    </div>
    <div><h4>الأقسام</h4><a href="crops.html">دليل المحاصيل</a><a href="amrad.html">دليل الأمراض</a><a href="actives.html">المستحضرات</a><a href="library.html">المكتبة</a></div>
    <div><h4>أدوات</h4><a href="search.html">البحث</a><a href="camera.html">شخّص من صورة</a><a href="gallery.html">معرض الصور</a><a href="about.html">من نحن</a></div>
    <div><h4>تواصل</h4><a href="{WA}">01101871185</a><a href="mailto:kemorabiee4@gmail.com">kemorabiee4@gmail.com</a><span>الإسكندرية — مصر</span></div>
  </div>
  <div class="fbot"><span>© ٢٠٢٦ اجرو تيك جروب — جميع الحقوق محفوظة</span><span><a href="sitemap.html">خريطة الموقع</a> · <a href="terms.html">الشروط والأحكام</a></span></div>
</div></footer>"""


# ============================== E: editorial ==============================
E_CSS = """
:root{--cream:#FBF8F1;--cream2:#F4EEE1;--ink:#1B2B22;--ink2:#4A5B50;--green:#14301F;--gold:#A9843C;--line:#DED5C2}
*{box-sizing:border-box;margin:0;padding:0}
body{background:var(--cream);color:var(--ink);font-family:'Rubik','Cairo',system-ui,sans-serif;font-weight:500;line-height:1.85;-webkit-font-smoothing:antialiased}
a{text-decoration:none;color:inherit}
img{display:block;max-width:100%}
.wrap{max-width:1180px;margin:0 auto;padding:0 28px}
.n{unicode-bidi:isolate;direction:ltr;display:inline-block}
h1,h2,h3{font-family:'Cairo','Rubik',sans-serif;font-weight:900;letter-spacing:-.5px;color:var(--green)}
.hd{border-bottom:1px solid var(--line);background:var(--cream);position:sticky;top:0;z-index:40}
.hd .in{display:flex;align-items:center;gap:34px;height:82px}
.brand{display:flex;align-items:center;gap:12px}
.brand img{width:42px;height:42px}
.brand b{display:block;font-size:17px;font-weight:900;color:var(--green);line-height:1.2}
.brand i{display:block;font-style:normal;font-size:9px;letter-spacing:2px;color:var(--gold);font-weight:700}
.nv{display:flex;gap:26px;margin-inline-start:auto}
.nv a{font-size:13.5px;font-weight:600;color:var(--ink2)}
.nv a:hover{color:var(--green)}
.cta-sm{border:1px solid var(--green);color:var(--green);border-radius:999px;padding:10px 20px;font-size:12.5px;font-weight:800}
.hero{padding:78px 0 0}
.hero .grid{display:grid;grid-template-columns:1.05fr .95fr;gap:56px;align-items:end}
.kicker{font-family:'Cairo',sans-serif;font-size:11.5px;letter-spacing:3px;color:var(--gold);font-weight:700}
.hero h1{font-size:58px;line-height:1.16;margin-top:18px;font-weight:900}
.hero h1 em{font-style:normal;font-family:'Amiri',serif;font-weight:700;color:var(--gold)}
.hero p{font-size:17px;color:var(--ink2);margin-top:22px;max-width:30em;line-height:2}
.hero .btns{display:flex;gap:22px;align-items:center;margin-top:34px}
.b1{background:var(--green);color:#F7F2E6;padding:16px 30px;font-size:14px;font-weight:800;border-radius:2px}
.b1:hover{background:#0E2417}
.b2{font-size:13.5px;font-weight:700;color:var(--green);border-bottom:1px solid var(--gold);padding-bottom:3px}
.hero .shot{border-radius:2px;overflow:hidden;aspect-ratio:4/4.6;background:var(--cream2)}
.hero .shot img{width:100%;height:100%;object-fit:cover}
.meta{display:flex;gap:40px;flex-wrap:wrap;border-top:1px solid var(--line);margin-top:64px;padding:22px 0}
.mnav{display:none}
.meta div{display:flex;align-items:baseline;gap:9px}
.meta b{font-family:'Cairo',sans-serif;font-size:22px;font-weight:900;color:var(--green)}
.meta span{font-size:12px;color:var(--ink2);letter-spacing:.4px}
.sec{padding:96px 0}
.sec+.sec{border-top:1px solid var(--line)}
.snum{font-family:'Cairo',sans-serif;font-size:11px;letter-spacing:2px;color:var(--gold);font-weight:700}
.sec h2{font-size:38px;line-height:1.3;margin-top:14px;max-width:20em}
.sec h2 em{font-style:normal;font-family:'Amiri',serif;color:var(--gold)}
.slead{font-size:15.5px;color:var(--ink2);margin-top:16px;max-width:40em}
.slist{margin-top:52px;border-top:1px solid var(--line)}
.srow{display:grid;grid-template-columns:56px 1fr 1.4fr 24px;gap:26px;align-items:baseline;padding:26px 0;border-bottom:1px solid var(--line)}
.srow .i{font-family:'Cairo',sans-serif;font-size:12px;color:var(--gold);font-weight:700}
.srow b{font-family:'Cairo',sans-serif;font-size:19px;font-weight:900;color:var(--green)}
.srow span{font-size:13.5px;color:var(--ink2)}
.srow .ar{color:var(--gold);font-size:18px}
.srow:hover b{color:var(--gold)}
.plist{margin-top:48px;display:grid;grid-template-columns:repeat(3,1fr);gap:0;border-top:1px solid var(--line)}
.pitem{padding:26px 22px 26px 0;border-bottom:1px solid var(--line)}
.pitem+.pitem{border-inline-start:1px solid var(--line);padding-inline-start:22px}
.pitem b{display:block;font-family:'Cairo',sans-serif;font-size:21px;font-weight:900;color:var(--green)}
.pitem i{display:block;font-style:normal;font-size:12.5px;color:var(--gold);margin-top:4px}
.pitem .l{display:flex;justify-content:space-between;font-size:12.5px;color:var(--ink2);margin-top:14px}
.pitem .l em{font-style:normal;color:var(--ink)}
.dgrid{display:grid;grid-template-columns:repeat(3,1fr);gap:34px;margin-top:48px}
.dcard .im{aspect-ratio:4/3.1;overflow:hidden;background:var(--cream2)}
.dcard .im img{width:100%;height:100%;object-fit:cover;transition:transform .5s}
.dcard:hover .im img{transform:scale(1.03)}
.dcard .cp{font-size:11px;letter-spacing:2px;color:var(--gold);margin-top:16px;font-weight:700}
.dcard h3{font-size:19px;margin-top:6px;line-height:1.5}
.dcard .go{font-size:12.5px;font-weight:700;color:var(--green);margin-top:10px;display:inline-block;border-bottom:1px solid var(--gold);padding-bottom:2px}
.alist{margin-top:44px}
.arow{display:grid;grid-template-columns:120px 1fr 24px;gap:24px;align-items:baseline;padding:24px 0;border-bottom:1px solid var(--line)}
.arow:first-child{border-top:1px solid var(--line)}
.arow .t{font-size:11.5px;letter-spacing:1.6px;color:var(--gold);font-weight:700}
.arow h3{font-size:20px;line-height:1.55;font-weight:700;color:var(--green)}
.arow:hover h3{color:var(--gold)}
.arow .ar{color:var(--gold)}
.contact{border-top:1px solid var(--line);padding:86px 0}
.contact .in{display:flex;align-items:center;gap:40px;flex-wrap:wrap}
.contact h2{font-size:34px;max-width:22em}
.contact p{font-size:14.5px;color:var(--ink2);margin-top:12px}
.contact .b1{margin-inline-start:auto}
.ft{background:var(--green);color:#DDE6DC;padding:64px 0 30px;margin-top:0}
.ft .cols{display:grid;grid-template-columns:1.6fr 1fr 1fr 1fr;gap:40px}
.ft .brand b,.ft .brand i{color:#F4EEE1}
.ft .brand i{color:var(--gold)}
.ft p{font-size:12.5px;line-height:2;color:#A9BCAD;margin-top:16px;max-width:28em}
.ft h4{font-family:'Cairo',sans-serif;font-size:12px;color:#F4EEE1;margin-bottom:14px;letter-spacing:1px}
.ft a,.ft span{display:block;font-size:12.5px;color:#A9BCAD;padding:4px 0}
.ft a:hover{color:#F4EEE1}
.fbot{display:flex;justify-content:space-between;gap:16px;border-top:1px solid rgba(255,255,255,.14);margin-top:44px;padding-top:20px;font-size:11.5px;color:#8FA396;flex-wrap:wrap}
@media(max-width:980px){.mnav{display:block;border-bottom:1px solid var(--line);background:var(--cream)}
.mnav .in{display:flex;gap:8px;overflow-x:auto;padding:10px 0;scrollbar-width:none}
.mnav a{flex:0 0 auto;font-size:12px;font-weight:700;color:var(--ink2);border:1px solid var(--line);border-radius:999px;padding:6px 13px;white-space:nowrap}
.hero .grid{grid-template-columns:1fr;gap:34px}.hero h1{font-size:38px}.nv{display:none}.plist{grid-template-columns:1fr}.pitem+.pitem{border-inline-start:0;padding-inline-start:0}.dgrid{grid-template-columns:1fr}.srow{grid-template-columns:36px 1fr;gap:10px}.srow>span.d{grid-column:2}.srow .ar{display:none}.arow{grid-template-columns:1fr}.arow .ar{display:none}.contact .b1{margin:0}}
@media(max-width:600px){.hero h1{font-size:31px}.sec{padding:62px 0}.sec h2{font-size:26px}.wrap{padding:0 20px}.ft .cols{grid-template-columns:1fr 1fr}.contact h2{font-size:24px}
.meta{display:grid;grid-template-columns:1fr 1fr;gap:18px;margin-top:40px}.meta div{flex-direction:column;align-items:flex-start;gap:2px}.meta b{font-size:20px}.meta span{font-size:11.5px}}
"""

E_BODY = f"""
<header class="hd"><div class="wrap"><div class="in">
  <a class="brand" href="preview-e.html"><img src="{LOGO}" alt="اجرو تيك جروب"><span><b>اجرو تيك جروب</b><i>AGROTECH GROUP</i></span></a>
  <nav class="nv"><a href="crops.html">المحاصيل</a><a href="amrad.html">الأمراض</a><a href="actives.html">المستحضرات</a><a href="library.html">المكتبة</a><a href="about.html">من نحن</a></nav>
  <a class="cta-sm" href="{WA}">استشارة</a>
</div></div></header>
<nav class="mnav"><div class="wrap"><div class="in"><a href="crops.html">المحاصيل</a><a href="amrad.html">الأمراض</a><a href="actives.html">المستحضرات</a><a href="library.html">المكتبة</a><a href="about.html">من نحن</a></div></div></nav>

<section class="hero"><div class="wrap">
  <div class="grid">
    <div>
      <span class="kicker">إرشاد زراعي مصري</span>
      <h1>من العَرَض<br><em>إلى العلاج الصحيح</em></h1>
      <p>صورة العَرَض، المادة الفعالة، والجرعة — لكل محصول في مصر والمنطقة العربية. بيانات مسجّلة، مش تقديرات.</p>
      <div class="btns"><a class="b1" href="crops.html">اكتشف المحاصيل</a><a class="b2" href="amrad.html">دليل الأمراض</a></div>
    </div>
    <div class="shot"><img src="{HERO_IMG}" alt="حقل طماطم"></div>
  </div>
  <div class="meta">
    <div><b><bdi class="n">68</bdi></b><span>محصولًا موثّقًا</span></div>
    <div><b><bdi class="n">2,059</bdi></b><span>بطاقة تشخيص</span></div>
    <div><b><bdi class="n">233</bdi></b><span>مادة فعالة</span></div>
    <div><b><bdi class="n">85</bdi></b><span>مقالة تطبيقية</span></div>
  </div>
</div></section>

<section class="sec"><div class="wrap">
  <span class="snum">٠١ — خدماتنا</span>
  <h2>إيه اللي بنقدمه <em>للمهندس</em></h2>
  <div class="slist">
""" + "".join(f"""    <a class="srow" href="{u}"><span class="i">٠{i+1}</span><b>{t}</b><span class="d">{d}</span><span class="ar">←</span></a>
""" for i, (t, d, u) in enumerate(SERVICES)) + """
  </div>
</div></section>

<section class="sec"><div class="wrap">
  <span class="snum">٠٢ — المستحضرات</span>
  <h2>مستحضرات <em>مسجّلة</em></h2>
  <p class="slead">الاسم التجاري والمادة الفعالة وفترة الأمان زي ما وردوا في جداول لجنة المبيدات.</p>
  <div class="plist">
""" + "".join(f"""    <a class="pitem" href="actives.html"><b>{r['trade']}</b><i>{r['active_ar']}</i>
      <div class="l"><span>المحصول</span><em>{r['crop']}</em></div>
      <div class="l"><span>فترة الأمان</span><em><bdi class="n">{r['phi']}</bdi> يوم</em></div></a>
""" for r in picks[:3]) + """
  </div>
</div></section>

<section class="sec"><div class="wrap">
  <span class="snum">٠٣ — دليل الأمراض</span>
  <h2>أمراض <em>شائعة</em></h2>
  <div class="dgrid">
""" + "".join(f"""    <a class="dcard" href="{u}"><div class="im"><img src="{img}" alt="{t}" loading="lazy"></div><div class="cp">{c}</div><h3>{t}</h3><span class="go">تفاصيل المرض</span></a>
""" for (t, c, u, img) in DISEASES) + """
  </div>
</div></section>

<section class="sec"><div class="wrap">
  <span class="snum">٠٤ — من المكتبة</span>
  <h2>مقالات <em>تطبيقية</em></h2>
  <div class="alist">
""" + "".join(f"""    <a class="arow" href="{u}"><span class="t">{tag}</span><h3>{t}</h3><span class="ar">←</span></a>
""" for (tag, t, u) in ARTICLES) + """
  </div>
</div></section>

<section class="contact"><div class="wrap"><div class="in">
  <div><h2>عندك عَرَض مش عارف تشخّصه؟</h2><p>ابعت الصورة على واتساب، والرد بالتشخيص والجرعة.</p></div>
  <a class="b1" href="{WA}">أرسل صورة على واتساب</a>
</div></div></section>
{footer()}
"""

# ============================== F: light SaaS ==============================
F_CSS = """
:root{--white:#FFFFFF;--mint:#F3F9F5;--ink:#0E1F16;--ink2:#5A6B61;--green:#0E7A45;--green-d:#0A5C34;--line:#E4EDE7;--soft:#EEF6F1}
*{box-sizing:border-box;margin:0;padding:0}
body{background:var(--white);color:var(--ink);font-family:'Rubik','Cairo',system-ui,sans-serif;font-weight:500;line-height:1.8;-webkit-font-smoothing:antialiased}
a{text-decoration:none;color:inherit}
img{display:block;max-width:100%}
.wrap{max-width:1140px;margin:0 auto;padding:0 24px}
.n{unicode-bidi:isolate;direction:ltr;display:inline-block}
h1,h2,h3{font-family:'Cairo','Rubik',sans-serif;font-weight:900;letter-spacing:-.3px}
.hd{position:sticky;top:0;z-index:40;background:rgba(255,255,255,.92);backdrop-filter:blur(10px);border-bottom:1px solid var(--line)}
.hd .in{display:flex;align-items:center;gap:30px;height:70px}
.brand{display:flex;align-items:center;gap:10px}
.brand img{width:36px;height:36px}
.brand b{display:block;font-size:15px;font-weight:900;line-height:1.2}
.brand i{display:block;font-style:normal;font-size:8px;letter-spacing:1.6px;color:var(--ink2);font-weight:700}
.nv{display:flex;gap:6px;margin-inline-start:14px}
.nv a{font-size:13px;font-weight:600;color:var(--ink2);padding:8px 12px;border-radius:8px}
.nv a:hover{background:var(--soft);color:var(--green)}
.btn{background:var(--green);color:#fff;border-radius:10px;padding:11px 20px;font-size:13px;font-weight:800;margin-inline-start:auto;box-shadow:0 6px 16px rgba(14,122,69,.18)}
.btn:hover{background:var(--green-d)}
.hero{padding:74px 0 40px;text-align:center}
.pill{display:inline-flex;align-items:center;gap:8px;background:var(--soft);color:var(--green);border:1px solid #D6E9DD;border-radius:999px;padding:7px 15px;font-size:12px;font-weight:800}
.hero h1{font-size:50px;line-height:1.22;margin-top:20px}
.hero h1 em{font-style:normal;color:var(--green)}
.hero p{font-size:16.5px;color:var(--ink2);margin:18px auto 0;max-width:36em}
.hero .hcta{display:flex;gap:12px;justify-content:center;margin-top:30px;flex-wrap:wrap}
.mnav{display:none}
.btn2{border:1px solid var(--line);color:var(--ink);border-radius:10px;padding:11px 20px;font-size:13px;font-weight:800;background:#fff}
.btn2:hover{border-color:#C9DED2;background:var(--mint)}
.search{display:flex;align-items:center;gap:8px;max-width:520px;margin:26px auto 0;background:#fff;border:1px solid var(--line);border-radius:12px;padding:6px 6px 6px 14px;box-shadow:0 8px 24px rgba(14,31,22,.06)}
.search svg{width:17px;height:17px;stroke:var(--ink2);fill:none;stroke-width:2}
.search input{flex:1;min-width:0;border:0;outline:0;font:inherit;font-size:13.5px;color:var(--ink);background:transparent}
.search button{background:var(--green);color:#fff;border:0;border-radius:8px;height:38px;padding:0 18px;font:inherit;font-size:13px;font-weight:800;cursor:pointer}
.strip{display:grid;grid-template-columns:repeat(4,1fr);gap:14px;margin:52px 0 0}
.stat{background:var(--mint);border:1px solid var(--line);border-radius:14px;padding:20px 18px;text-align:center}
.stat b{display:block;font-family:'Cairo',sans-serif;font-size:26px;font-weight:900;color:var(--green)}
.stat span{display:block;font-size:12px;color:var(--ink2);margin-top:4px}
.sec{padding:78px 0}
.sec.tint{background:var(--mint)}
.shead{text-align:center;max-width:620px;margin:0 auto 42px}
.shead span{font-size:12px;font-weight:800;color:var(--green);letter-spacing:1px}
.shead h2{font-size:33px;margin-top:10px}
.shead p{font-size:14.5px;color:var(--ink2);margin-top:12px}
.grid3{display:grid;grid-template-columns:repeat(3,1fr);gap:18px}
.card{background:#fff;border:1px solid var(--line);border-radius:16px;padding:26px 24px;display:flex;flex-direction:column;gap:12px;transition:box-shadow .2s,transform .2s,border-color .2s}
.card:hover{box-shadow:0 14px 34px rgba(14,31,22,.08);transform:translateY(-2px);border-color:#D2E6DA}
.ic{width:44px;height:44px;border-radius:11px;background:var(--soft);display:flex;align-items:center;justify-content:center}
.ic svg{width:21px;height:21px;stroke:var(--green);fill:none;stroke-width:1.8;stroke-linecap:round;stroke-linejoin:round}
.card b{font-size:16px;font-weight:900}
.card p{font-size:13px;color:var(--ink2)}
.card .lk{font-size:12.5px;font-weight:800;color:var(--green);margin-top:auto}
.pcard{background:#fff;border:1px solid var(--line);border-radius:16px;padding:22px;display:flex;flex-direction:column;gap:10px}
.pcard b{font-size:17px;font-weight:900}
.pcard i{font-style:normal;font-size:12px;color:var(--green);font-weight:700}
.prow{display:flex;justify-content:space-between;font-size:12.5px;color:var(--ink2);padding-top:10px;border-top:1px solid var(--line)}
.prow em{font-style:normal;color:var(--ink);font-weight:700}
.dcard{background:#fff;border:1px solid var(--line);border-radius:16px;overflow:hidden}
.dcard .im{aspect-ratio:16/10;overflow:hidden;background:var(--soft)}
.dcard .im img{width:100%;height:100%;object-fit:cover}
.dcard .bd{padding:16px 18px 18px}
.dcard .cp{font-size:11px;font-weight:800;color:var(--green);background:var(--soft);border-radius:6px;padding:3px 9px;display:inline-block}
.dcard h3{font-size:14.5px;margin-top:10px;line-height:1.6}
.dcard .lk{font-size:12px;font-weight:800;color:var(--green);margin-top:10px;display:inline-block}
.arts{display:grid;grid-template-columns:repeat(3,1fr);gap:18px}
.art{background:#fff;border:1px solid var(--line);border-radius:16px;padding:22px;display:flex;flex-direction:column;gap:10px}
.art .tag{font-size:11px;font-weight:800;color:var(--green);background:var(--soft);border-radius:6px;padding:3px 9px;align-self:flex-start}
.art h3{font-size:14.5px;line-height:1.6}
.art .lk{font-size:12px;font-weight:800;color:var(--green);margin-top:auto}
.cta{background:linear-gradient(135deg,#0E7A45,#0A5C34);border-radius:20px;padding:44px;text-align:center;color:#fff}
.cta h2{font-size:30px;color:#fff}
.cta p{font-size:14px;color:#CFE7DA;margin-top:10px}
.cta a{display:inline-block;margin-top:24px;background:#fff;color:var(--green-d);border-radius:10px;padding:13px 26px;font-size:13.5px;font-weight:900}
.ft{border-top:1px solid var(--line);padding:56px 0 28px;background:#fff}
.ft .cols{display:grid;grid-template-columns:1.6fr 1fr 1fr 1fr;gap:36px}
.ft .brand b{color:var(--ink)}
.ft p{font-size:12.5px;color:var(--ink2);margin-top:14px;max-width:26em;line-height:2}
.ft h4{font-size:12px;font-weight:900;margin-bottom:12px}
.ft a,.ft span{display:block;font-size:12.5px;color:var(--ink2);padding:4px 0}
.ft a:hover{color:var(--green)}
.fbot{display:flex;justify-content:space-between;gap:14px;border-top:1px solid var(--line);margin-top:36px;padding-top:18px;font-size:11.5px;color:var(--ink2);flex-wrap:wrap}
@media(max-width:980px){.nv{display:none}.mnav{display:block;border-bottom:1px solid var(--line);background:#fff}
.mnav .in{display:flex;gap:8px;overflow-x:auto;padding:10px 0;scrollbar-width:none}
.mnav a{flex:0 0 auto;font-size:12px;font-weight:700;color:var(--ink2);background:var(--mint);border:1px solid var(--line);border-radius:999px;padding:6px 13px;white-space:nowrap}
.hero h1{font-size:34px}.grid3,.arts{grid-template-columns:1fr 1fr}.strip{grid-template-columns:1fr 1fr}.sec{padding:56px 0}.cta{padding:30px 22px}.ft .cols{grid-template-columns:1fr 1fr}}
@media(max-width:620px){.hero h1{font-size:28px}.hero{padding:44px 0 26px}.grid3,.arts{grid-template-columns:1fr}.shead h2{font-size:24px}.hero p{font-size:15px}}
"""

F_BODY = f"""
<header class="hd"><div class="wrap"><div class="in">
  <a class="brand" href="preview-f.html"><img src="{LOGO}" alt="اجرو تيك جروب"><span><b>اجرو تيك جروب</b><i>AGROTECH GROUP</i></span></a>
  <nav class="nv"><a href="crops.html">المحاصيل</a><a href="amrad.html">الأمراض</a><a href="actives.html">المستحضرات</a><a href="library.html">المكتبة</a><a href="about.html">من نحن</a></nav>
  <a class="btn" href="{WA}">اطلب استشارة</a>
</div></div></header>
<nav class="mnav"><div class="wrap"><div class="in"><a href="crops.html">المحاصيل</a><a href="amrad.html">الأمراض</a><a href="actives.html">المستحضرات</a><a href="library.html">المكتبة</a><a href="about.html">من نحن</a></div></div></nav>

<section class="hero"><div class="wrap">
  <span class="pill">دليل تشخيص زراعي موثّق</span>
  <h1>شخّص المرض،<br><em>واعرف العلاج والجرعة</em></h1>
  <p>بطاقة لكل محصول: الأعراض بالصور، المادة الفعالة، فترة الأمان — بيانات مسجّلة من جداول لجنة المبيدات.</p>
  <div class="hcta"><a class="btn" href="crops.html" style="margin:0">ابدأ من المحاصيل</a><a class="btn2" href="amrad.html">دليل الأمراض</a></div>
  <form class="search" action="search.html" method="get" role="search">
    <svg viewBox="0 0 24 24"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.6-3.6"/></svg>
    <input type="search" name="q" placeholder="ابحث عن مرض، آفة، أو محصول…" aria-label="ابحث">
    <button type="submit">ابحث</button>
  </form>
  <div class="strip">
    <div class="stat"><b><bdi class="n">68</bdi></b><span>محصولًا موثّقًا</span></div>
    <div class="stat"><b><bdi class="n">2,059</bdi></b><span>بطاقة تشخيص</span></div>
    <div class="stat"><b><bdi class="n">233</bdi></b><span>مادة فعالة</span></div>
    <div class="stat"><b><bdi class="n">85</bdi></b><span>مقالة تطبيقية</span></div>
  </div>
</div></section>

<section class="sec"><div class="wrap">
  <div class="shead"><span>الخدمات</span><h2>إيه اللي بنقدمه</h2><p>من لحظة ما تشوف العَرَض لحد ما تعرف المادة الفعالة والجرعة.</p></div>
  <div class="grid3">
""" + "".join(f"""    <a class="card" href="{u}"><span class="ic">{ic}</span><b>{t}</b><p>{d}</p><span class="lk">اعرف أكثر ←</span></a>
""" for (t, d, u), ic in zip(SERVICES, [
    '<svg viewBox="0 0 24 24"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.6-3.6"/></svg>',
    '<svg viewBox="0 0 24 24"><path d="M9 3h6v4l4 11a2 2 0 0 1-1.9 2.6H6.9A2 2 0 0 1 5 18L9 7Z"/><path d="M9.6 13h4.8"/></svg>',
    '<svg viewBox="0 0 24 24"><path d="M21 15a2 2 0 0 1-2 2H8l-4 4V5a2 2 0 0 1 2-2h13a2 2 0 0 1 2 2Z"/></svg>'])) + """
  </div>
</div></section>

<section class="sec tint"><div class="wrap">
  <div class="shead"><span>المستحضرات</span><h2>مستحضرات مسجّلة</h2><p>الاسم التجاري والمادة الفعالة وفترة الأمان من جداول لجنة المبيدات.</p></div>
  <div class="grid3">
""" + "".join(f"""    <a class="pcard" href="actives.html"><b>{r['trade']}</b><i>{r['active_ar']}</i>
      <div class="prow"><span>المحصول</span><em>{r['crop']}</em></div>
      <div class="prow"><span>الاستخدام</span><em>{r['pest']}</em></div>
      <div class="prow"><span>فترة الأمان</span><em><bdi class="n">{r['phi']}</bdi> يوم</em></div></a>
""" for r in picks[:3]) + """
  </div>
</div></section>

<section class="sec"><div class="wrap">
  <div class="shead"><span>دليل الأمراض</span><h2>أمراض شائعة</h2></div>
  <div class="grid3">
""" + "".join(f"""    <a class="dcard" href="{u}"><div class="im"><img src="{img}" alt="{t}" loading="lazy"></div><div class="bd"><span class="cp">{c}</span><h3>{t}</h3><span class="lk">تفاصيل المرض ←</span></div></a>
""" for (t, c, u, img) in DISEASES) + """
  </div>
</div></section>

<section class="sec tint"><div class="wrap">
  <div class="shead"><span>المكتبة</span><h2>أحدث المقالات</h2></div>
  <div class="arts">
""" + "".join(f"""    <a class="art" href="{u}"><span class="tag">{tag}</span><h3>{t}</h3><span class="lk">اقرأ المقال ←</span></a>
""" for (tag, t, u) in ARTICLES) + """
  </div>
</div></section>

<section class="sec"><div class="wrap">
  <div class="cta"><h2>عندك عَرَض مش عارف تشخّصه؟</h2><p>ابعت الصورة على واتساب، والرد بالتشخيص والجرعة.</p><a href="{WA}">أرسل صورة على واتساب</a></div>
</div></section>
{footer()}
"""

# ============================== G: industrial bold ==============================
G_CSS = """
:root{--green:#0B2B1B;--green2:#123A25;--orange:#E4661F;--cream:#F5F1E8;--ink:#071A10;--ink2:#4C5A50}
*{box-sizing:border-box;margin:0;padding:0}
body{background:var(--cream);color:var(--ink);font-family:'Rubik','Cairo',system-ui,sans-serif;font-weight:500;line-height:1.75;-webkit-font-smoothing:antialiased}
a{text-decoration:none;color:inherit}
img{display:block;max-width:100%}
.wrap{max-width:1240px;margin:0 auto;padding:0 24px}
.n{unicode-bidi:isolate;direction:ltr;display:inline-block}
h1,h2,h3{font-family:'Cairo','Rubik',sans-serif;font-weight:900;letter-spacing:-1px;line-height:1.08}
.hd{background:var(--green);color:#fff;position:sticky;top:0;z-index:40}
.hd .in{display:flex;align-items:center;gap:26px;height:74px}
.brand{display:flex;align-items:center;gap:11px}
.brand img{width:40px;height:40px}
.brand b{display:block;font-size:16px;font-weight:900;color:#fff;line-height:1.2}
.brand i{display:block;font-style:normal;font-size:8.5px;letter-spacing:2px;color:#F0B98C;font-weight:700}
.nv{display:flex;gap:20px;margin-inline-start:auto}
.nv a{font-size:13px;font-weight:700;color:#C9D7CD}
.nv a:hover{color:#fff}
.hbtn{background:var(--orange);color:#1B0D03;padding:11px 20px;font-size:12.5px;font-weight:900}
.hero{background:var(--green);color:#fff;padding:64px 0 0}
.hero .grid{display:grid;grid-template-columns:1.15fr .85fr;gap:40px;align-items:end}
.hero .k{display:inline-block;background:var(--orange);color:#1B0D03;font-size:11px;font-weight:900;letter-spacing:1.6px;padding:6px 12px}
.hero h1{font-size:70px;margin-top:22px;color:#fff}
.hero h1 em{font-style:normal;color:var(--orange)}
.hero p{font-size:17px;color:#BFD0C5;margin-top:20px;max-width:32em;line-height:1.9}
.hero .btns{display:flex;gap:14px;margin-top:32px;flex-wrap:wrap}
.g1{background:var(--orange);color:#1B0D03;padding:17px 32px;font-size:14px;font-weight:900}
.g2{border:2px solid #3C5B49;color:#fff;padding:15px 28px;font-size:13.5px;font-weight:800}
.hero .shot{align-self:end}
.hero .shot img{width:100%;height:auto;max-height:420px;object-fit:cover}
.stats{background:var(--orange);color:#1B0D03}
.stats .in{display:grid;grid-template-columns:repeat(4,1fr)}
.stats .s{padding:26px 18px;border-inline-start:2px solid rgba(27,13,3,.18)}
.stats .s:first-child{border:0}
.stats b{display:block;font-family:'Cairo',sans-serif;font-size:40px;font-weight:900;line-height:1}
.stats span{display:block;font-size:12px;font-weight:800;margin-top:8px;letter-spacing:.4px}
.sec{padding:84px 0}
.sec.dark{background:var(--green);color:#fff}
.sec h2{font-size:46px}
.sec.dark h2{color:#fff}
.sec h2 em{font-style:normal;color:var(--orange)}
.lead{font-size:15px;color:var(--ink2);margin-top:14px;max-width:38em}
.sec.dark .lead{color:#BFD0C5}
.bars{margin-top:44px;border-top:3px solid var(--green)}
.sec.dark .bars{border-color:#2A4B37}
.bar{display:grid;grid-template-columns:70px 1fr 1.3fr 26px;gap:24px;align-items:center;padding:26px 0;border-bottom:1px solid rgba(11,43,27,.18)}
.sec.dark .bar{border-color:#2A4B37}
.bar .no{font-family:'Cairo',sans-serif;font-size:26px;font-weight:900;color:var(--orange)}
.mnav{display:none}
.bar b{font-family:'Cairo',sans-serif;font-size:22px;font-weight:900}
.bar span{font-size:13.5px;color:var(--ink2)}
.sec.dark .bar span{color:#BFD0C5}
.bar .ar{color:var(--orange);font-size:22px}
.band{position:relative;height:380px;overflow:hidden}
.band img{width:100%;height:100%;object-fit:cover}
.band .ov{position:absolute;inset:0;background:linear-gradient(90deg,rgba(11,43,27,.96) 0%,rgba(11,43,27,.88) 45%,rgba(11,43,27,.7) 100%)}
.band .in{position:absolute;inset:0;display:flex;flex-direction:column;justify-content:center}
.band h2{font-size:44px;color:#fff;max-width:16em}
.band p{color:#D8E3DB;font-size:15px;margin-top:14px;max-width:34em}
.band a{display:inline-block;margin-top:22px;background:var(--orange);color:#1B0D03;padding:14px 26px;font-size:13.5px;font-weight:900;align-self:flex-start}
.grid3{display:grid;grid-template-columns:repeat(3,1fr);gap:2px;margin-top:44px;background:rgba(11,43,27,.15)}
.gcard{background:var(--cream);display:flex;flex-direction:column}
.gcard .im{aspect-ratio:4/3;overflow:hidden}
.gcard .im img{width:100%;height:100%;object-fit:cover}
.gcard .bd{padding:20px}
.gcard .cp{font-size:11px;font-weight:900;color:var(--orange);letter-spacing:1.4px}
.gcard h3{font-size:18px;margin-top:6px;line-height:1.4}
.gcard .lk{display:inline-block;margin-top:12px;font-size:12.5px;font-weight:900;color:var(--green);border-bottom:2px solid var(--orange);padding-bottom:2px}
.prods{display:grid;grid-template-columns:repeat(4,1fr);gap:2px;margin-top:44px;background:rgba(11,43,27,.15)}
.prod{background:#fff;padding:24px 20px}
.prod b{display:block;font-family:'Cairo',sans-serif;font-size:20px;font-weight:900}
.prod i{display:block;font-style:normal;font-size:12px;color:var(--orange);font-weight:800;margin-top:3px}
.prod .l{display:flex;justify-content:space-between;font-size:12.5px;color:var(--ink2);margin-top:14px;padding-top:10px;border-top:1px solid rgba(11,43,27,.12)}
.prod .l em{font-style:normal;font-weight:800;color:var(--ink)}
.arts{margin-top:40px;display:grid;grid-template-columns:repeat(3,1fr);gap:2px;background:rgba(11,43,27,.15)}
.art{background:var(--green2);color:#fff;padding:26px 24px;display:flex;flex-direction:column;gap:10px}
.art .t{font-size:11px;font-weight:900;color:var(--orange);letter-spacing:1.4px}
.art h3{font-size:17px;color:#fff;line-height:1.5;font-weight:800}
.art .lk{margin-top:auto;font-size:12.5px;font-weight:900;color:#F0B98C}
.contact{background:var(--orange);color:#1B0D03;padding:64px 0}
.contact .in{display:flex;align-items:center;gap:34px;flex-wrap:wrap}
.contact h2{font-size:44px;max-width:16em}
.contact p{font-size:14.5px;margin-top:12px;font-weight:600}
.contact a{margin-inline-start:auto;background:var(--green);color:#fff;padding:18px 34px;font-size:14px;font-weight:900}
.ft{background:var(--ink);color:#9FB3A6;padding:56px 0 26px}
.ft .cols{display:grid;grid-template-columns:1.6fr 1fr 1fr 1fr;gap:36px}
.ft .brand b{color:#fff}.ft .brand i{color:var(--orange)}
.ft p{font-size:12.5px;line-height:2;margin-top:14px;max-width:26em}
.ft h4{font-size:11.5px;font-weight:900;color:#fff;margin-bottom:12px;letter-spacing:1.2px}
.ft a,.ft span{display:block;font-size:12.5px;padding:4px 0;color:#9FB3A6}
.ft a:hover{color:#fff}
.fbot{display:flex;justify-content:space-between;gap:14px;border-top:1px solid rgba(255,255,255,.12);margin-top:36px;padding-top:18px;font-size:11.5px;flex-wrap:wrap}
@media(max-width:980px){.nv{display:none}.mnav{display:block;background:var(--green2)}
.mnav .in{display:flex;gap:8px;overflow-x:auto;padding:10px 0;scrollbar-width:none}
.mnav a{flex:0 0 auto;font-size:12px;font-weight:800;color:#C9D7CD;border:1px solid #2A4B37;padding:6px 13px;white-space:nowrap}
.hero h1{font-size:42px}.hero .grid{grid-template-columns:1fr}.grid3,.prods,.arts{grid-template-columns:1fr 1fr}.stats .in{grid-template-columns:1fr 1fr}.bar{grid-template-columns:44px 1fr;gap:6px 12px}.bar .no{grid-column:1;grid-row:1}.bar b{grid-column:2;grid-row:1}.bar>span.d{grid-column:2;grid-row:2}.bar .ar{display:none}.band{height:auto;padding:0}.band .ov{display:none}.band img{height:220px}.band .in{position:static;background:#0B2B1B;padding:30px 0}.ft .cols{grid-template-columns:1fr 1fr}.sec h2,.band h2,.contact h2{font-size:32px}}
@media(max-width:620px){.hero h1{font-size:34px}.grid3,.prods,.arts{grid-template-columns:1fr}.stats b{font-size:30px}.sec{padding:56px 0}}
"""

G_BODY = f"""
<header class="hd"><div class="wrap"><div class="in">
  <a class="brand" href="preview-g.html"><img src="{LOGO}" alt="اجرو تيك جروب"><span><b>اجرو تيك جروب</b><i>AGROTECH GROUP</i></span></a>
  <nav class="nv"><a href="crops.html">المحاصيل</a><a href="amrad.html">الأمراض</a><a href="actives.html">المستحضرات</a><a href="library.html">المكتبة</a><a href="about.html">من نحن</a></nav>
  <a class="hbtn" href="{WA}">استشارة</a>
</div></div></header>
<nav class="mnav"><div class="wrap"><div class="in"><a href="crops.html">المحاصيل</a><a href="amrad.html">الأمراض</a><a href="actives.html">المستحضرات</a><a href="library.html">المكتبة</a><a href="about.html">من نحن</a></div></div></nav>

<section class="hero"><div class="wrap"><div class="grid">
  <div>
    <span class="k">إرشاد زراعي مصري</span>
    <h1>من العَرَض<br><em>إلى العلاج</em></h1>
    <p>صورة العَرَض، المادة الفعالة، والجرعة — لكل محصول في مصر والمنطقة العربية.</p>
    <div class="btns"><a class="g1" href="crops.html">اكتشف المحاصيل</a><a class="g2" href="amrad.html">دليل الأمراض</a></div>
  </div>
  <div class="shot"><img src="images/hero-home2.webp" alt="حقل زراعي"></div>
</div></div></section>

<div class="stats"><div class="wrap"><div class="in">
  <div class="s"><b><bdi class="n">68</bdi></b><span>محصولًا موثّقًا</span></div>
  <div class="s"><b><bdi class="n">2,059</bdi></b><span>بطاقة تشخيص</span></div>
  <div class="s"><b><bdi class="n">233</bdi></b><span>مادة فعالة</span></div>
  <div class="s"><b><bdi class="n">85</bdi></b><span>مقالة تطبيقية</span></div>
</div></div></div>

<section class="sec"><div class="wrap">
  <h2>خدماتنا <em>في الحقل</em></h2>
  <div class="bars">
""" + "".join(f"""    <a class="bar" href="{u}"><span class="no">0{i+1}</span><b>{t}</b><span class="d">{d}</span><span class="ar">→</span></a>
""" for i, (t, d, u) in enumerate(SERVICES)) + """
  </div>
</div></section>

<section class="band">
  <img src="images/heroes/tomato.jpg" alt="محصول طماطم">
  <div class="ov"></div>
  <div class="in"><div class="wrap">
    <h2>تشخيص من صورة العَرَض</h2>
    <p>ابعت صورة الورقة أو الثمرة على واتساب، والرد بالتشخيص والمادة الفعالة والجرعة.</p>
    <a href="{WA}">أرسل صورة الآن</a>
  </div></div>
</section>

<section class="sec"><div class="wrap">
  <h2>أمراض <em>شائعة</em></h2>
  <div class="grid3">
""" + "".join(f"""    <a class="gcard" href="{u}"><div class="im"><img src="{img}" alt="{t}" loading="lazy"></div><div class="bd"><span class="cp">{c}</span><h3>{t}</h3><span class="lk">تفاصيل المرض</span></div></a>
""" for (t, c, u, img) in DISEASES) + """
  </div>
</div></section>

<section class="sec dark"><div class="wrap">
  <h2>مستحضرات <em>مسجّلة</em></h2>
  <p class="lead">الاسم التجاري والمادة الفعالة وفترة الأمان من جداول لجنة المبيدات.</p>
  <div class="prods" style="background:rgba(255,255,255,.12)">
""" + "".join(f"""    <a class="prod" href="actives.html"><b>{r['trade']}</b><i>{r['active_ar']}</i>
      <div class="l"><span>المحصول</span><em>{r['crop']}</em></div>
      <div class="l"><span>فترة الأمان</span><em><bdi class="n">{r['phi']}</bdi> يوم</em></div></a>
""" for r in picks[:4]) + """
  </div>
</div></section>

<section class="sec"><div class="wrap">
  <h2>من <em>المكتبة</em></h2>
  <div class="arts">
""" + "".join(f"""    <a class="art" href="{u}"><span class="t">{tag}</span><h3>{t}</h3><span class="lk">اقرأ المقال</span></a>
""" for (tag, t, u) in ARTICLES) + """
  </div>
</div></section>

<section class="contact"><div class="wrap"><div class="in">
  <div><h2>عندك عَرَض؟</h2><p>ابعت الصورة على واتساب، والرد بالتشخيص والجرعة.</p></div>
  <a href="{WA}">أرسل صورة على واتساب</a>
</div></div></section>
{footer()}
"""


def page(name, title, desc, css, body):
    return f"""<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex">
<title>{title}</title>
<meta name="description" content="{desc}">
{FONTS}
<style>{css}</style>
</head>
<body>
{body}
</body>
</html>
"""

def _fin(body):
    return body.replace('{footer()}', footer()).replace('{WA}', WA)

E_BODY = _fin(E_BODY)
F_BODY = _fin(F_BODY)
G_BODY = _fin(G_BODY)

open('preview-e.html', 'w').write(page('e', 'اجرو تيك جروب — اتجاه تحريري (preview-e)',
    'دليل مصري لتشخيص أمراض النبات: العَرَض، المادة الفعالة، الجرعة.', E_CSS, E_BODY))
open('preview-f.html', 'w').write(page('f', 'اجرو تيك جروب — اتجاه SaaS فاتح (preview-f)',
    'دليل مصري لتشخيص أمراض النبات: العَرَض، المادة الفعالة، الجرعة.', F_CSS, F_BODY))
open('preview-g.html', 'w').write(page('g', 'اجرو تيك جروب — اتجاه صناعي جسور (preview-g)',
    'دليل مصري لتشخيص أمراض النبات: العَرَض، المادة الفعالة، الجرعة.', G_CSS, G_BODY))
print('ok', [p['trade'] for p in picks[:4]])
