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

WA = 'https://wa.me/201101871185'
FONTS = ('<link rel="stylesheet" href="fonts/rubik.css">'
         '<link rel="stylesheet" href="fonts/cairo.css">')
LOGO = 'images/brand/logo-mark.png'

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
    ('تشخيص أمراض وآفات', 'بطاقة لكل محصول بالأعراض بالصور.', 'amrad.html',
     '<path d="M11 3a8 8 0 1 0 0 16 8 8 0 0 0 0-16Z"/><path d="M16.5 16.5 21 21"/>',
     'images/cards/cucumber--disease-cucumber-1.jpg'),
    ('برامج مكافحة', 'خطط رش بالمادة الفعالة والجرعة.', 'control.html',
     '<path d="M7 3h10v4l-2 2v10a2 2 0 0 1-2 2h-2a2 2 0 0 1-2-2V9L7 7V3Z"/><path d="M9 13h6"/>',
     'images/cards/citrus--disease-citrus-leafminer.jpg'),
    ('دليل المحاصيل', 'محصول واحد لكل صفحة بأمراضه وآفاته.', 'crops.html',
     '<path d="M12 21c0-6 3-9 8-9-1 5-3 9-8 9Z"/><path d="M12 21C12 15 9 12 4 12c1 5 3 9 8 9Z"/><path d="M12 21V9"/>',
     'images/heroes/citrus.jpg'),
    ('المكتبة التطبيقية', 'مقالات في الآفات والمكافحة الحيوية.', 'library.html',
     '<path d="M4 5a2 2 0 0 1 2-2h5v18H6a2 2 0 0 1-2-2V5Z"/><path d="M13 3h5a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2h-5"/>',
     'images/amrad/amrad-grape-p145.webp'),
]

H_CSS = """
:root{--g:#1B8A3F;--g2:#0F5B29;--g3:#EAF6E6;--g4:#F5FBF2;--ink:#15251B;--ink2:#5A6B60;--line:#E1EBE0;--lime:#7CC242}
*{box-sizing:border-box;margin:0;padding:0}
body{background:#fff;color:var(--ink);font-family:'Rubik','Cairo',system-ui,sans-serif;font-weight:500;line-height:1.8;-webkit-font-smoothing:antialiased}
a{text-decoration:none;color:inherit}
img{display:block;max-width:100%}
.wrap{max-width:1200px;margin:0 auto;padding:0 26px}
.n{unicode-bidi:isolate;direction:ltr;display:inline-block}
h1,h2,h3{font-family:'Cairo','Rubik',sans-serif;font-weight:900;letter-spacing:-.4px;color:#0F2A19}
.tb{background:var(--g4);border-bottom:1px solid var(--line);font-size:12.5px;color:var(--ink2)}
.tb .in{display:flex;align-items:center;gap:22px;height:40px}
.tb a{display:inline-flex;align-items:center;gap:7px;font-weight:600}
.tb svg{width:14px;height:14px;stroke:var(--g);fill:none;stroke-width:1.7}
.tb .sp{margin-inline-start:auto;display:flex;align-items:center;gap:16px}
.tb .lng{border:1px solid var(--line);background:#fff;border-radius:6px;padding:2px 8px;font-size:11px;font-weight:700;color:var(--g2)}
.hd{background:#fff;position:sticky;top:0;z-index:50;border-bottom:1px solid var(--line)}
.hd .in{display:flex;align-items:center;gap:26px;height:80px}
.brand{display:flex;align-items:center;gap:11px}
.brand img{width:44px;height:44px}
.brand b{display:block;font-family:'Cairo',sans-serif;font-size:18px;font-weight:900;color:var(--g2);line-height:1.2}
.brand i{display:block;font-style:normal;font-size:9.5px;letter-spacing:2.2px;color:var(--g);font-weight:700}
.nv{display:flex;gap:24px;margin-inline-start:auto}
.nv a{font-size:14px;font-weight:600;color:#2C3D33;padding:6px 0;position:relative}
.nv a.on{color:var(--g2);font-weight:800}
.nv a.on:after{content:'';position:absolute;inset-inline:0;bottom:-2px;height:2px;background:var(--g);border-radius:2px}
.nv a:hover{color:var(--g)}
.cta{display:inline-flex;align-items:center;gap:10px;background:var(--g);color:#fff;border-radius:999px;padding:12px 22px;font-size:13.5px;font-weight:800;white-space:nowrap;box-shadow:0 6px 16px rgba(27,138,63,.22)}
.cta:hover{background:var(--g2)}
.cta .ar{width:22px;height:22px;border-radius:50%;background:rgba(255,255,255,.22);display:grid;place-items:center;font-size:12px}
.mnav{display:none}
.hero{background:radial-gradient(900px 420px at 88% -10%, #E8F6E2 0%, rgba(232,246,226,0) 70%),radial-gradient(700px 380px at 6% 110%, #F0F9EC 0%, rgba(240,249,236,0) 70%), #fff;padding:46px 0 0;overflow:hidden;position:relative}
.hero .grid{display:grid;grid-template-columns:1.12fr .88fr;gap:44px;align-items:center}
.badge{display:inline-flex;align-items:center;gap:8px;background:#fff;border:1px solid var(--line);border-radius:999px;padding:7px 14px;font-size:12px;font-weight:700;color:var(--g2);box-shadow:0 3px 10px rgba(20,60,30,.05)}
.badge svg{width:14px;height:14px;stroke:var(--g);fill:none;stroke-width:1.8}
.hero h1{font-size:47px;line-height:1.24;margin-top:20px}
.hero h1 span{color:var(--g)}
.hero p{font-size:15.5px;color:var(--ink2);margin-top:18px;max-width:29em;line-height:1.95}
.hero .btns{display:flex;gap:14px;align-items:center;margin-top:28px;flex-wrap:wrap}
.b2{display:inline-flex;align-items:center;gap:9px;border:1.5px solid #CFE0CD;color:var(--g2);border-radius:999px;padding:11px 22px;font-size:13.5px;font-weight:800;background:#fff}
.b2:hover{border-color:var(--g);color:var(--g)}
.markwrap{position:relative;padding:56px 0 170px}
.mark{display:block;width:100%;height:auto;overflow:visible}
.lock{display:flex;align-items:center;justify-content:center;gap:14px;margin-top:18px}
.lock .ln{height:1px;width:64px;background:#CFE0CD}
.lock b{font-family:'Cairo',sans-serif;font-size:26px;font-weight:900;color:var(--g2)}
.lock i{display:block;font-style:normal;font-size:10.5px;letter-spacing:4px;color:var(--g);font-weight:700;margin-top:2px}
.fcard{background:#fff;border:1px solid var(--line);border-radius:16px;padding:14px 16px;box-shadow:0 14px 34px rgba(18,58,30,.10)}
.fa{position:absolute;inset-inline-end:-24px;top:0;display:flex;align-items:center;gap:10px;width:200px}
.fa img{width:44px;height:44px;border-radius:11px;object-fit:cover}
.fa .t{font-size:11px;color:var(--ink2);font-weight:600}
.fa .v{font-family:'Cairo',sans-serif;font-size:19px;font-weight:900;color:var(--g2);line-height:1.2}
.fb{position:absolute;inset-inline-end:-24px;bottom:0;width:202px}
.fb h5{font-size:11.5px;color:var(--ink2);font-weight:700;margin-bottom:8px;display:flex;align-items:center;gap:7px}
.fb h5 em{width:7px;height:7px;border-radius:50%;background:var(--lime);display:inline-block}
.fb .r{display:flex;justify-content:space-between;font-size:12.5px;padding:5px 0;border-top:1px dashed #E6EFE4}
.fb .r:first-of-type{border-top:0}
.fb .r span{color:var(--ink2)}
.fb .r b{font-family:'Cairo',sans-serif;font-weight:900;color:var(--g2)}
.strip{margin-top:26px;border-top:1px solid var(--line);padding:22px 0 26px}
.strip .in{display:grid;grid-template-columns:repeat(4,1fr);gap:18px}
.strip .s{display:flex;align-items:center;gap:11px}
.strip .ic{width:38px;height:38px;border-radius:11px;background:var(--g3);display:grid;place-items:center;flex:none}
.strip .ic svg{width:19px;height:19px;stroke:var(--g2);fill:none;stroke-width:1.7}
.strip b{display:block;font-family:'Cairo',sans-serif;font-size:21px;font-weight:900;color:#0F2A19;line-height:1.15}
.strip span{font-size:12px;color:var(--ink2)}
.sec{padding:78px 0}
.sec.alt{background:var(--g4);border-block:1px solid var(--line)}
.sh{display:flex;align-items:flex-end;justify-content:space-between;gap:24px;flex-wrap:wrap}
.sh h2{font-size:34px;line-height:1.3}
.sh h2 span{color:var(--g)}
.sh p{font-size:14.5px;color:var(--ink2);margin-top:10px;max-width:44em}
.more{font-size:13px;font-weight:800;color:var(--g2);display:inline-flex;align-items:center;gap:7px;border:1px solid var(--line);background:#fff;border-radius:999px;padding:9px 16px}
.more:hover{border-color:var(--g);color:var(--g)}
.svc{display:grid;grid-template-columns:repeat(4,1fr);gap:16px;margin-top:30px}
.sc{background:#fff;border:1px solid var(--line);border-radius:14px;overflow:hidden;transition:.2s;display:flex;flex-direction:column}
.sc:hover{border-color:#BFDDBB;box-shadow:0 14px 30px rgba(18,58,30,.10);transform:translateY(-2px)}
.sc .cov{position:relative;aspect-ratio:16/8.4;overflow:hidden;background:#EFF5ED}
.sc .cov img{width:100%;height:100%;object-fit:cover;transition:transform .5s}
.sc:hover .cov img{transform:scale(1.05)}
.sc .cov .ic{position:absolute;inset-inline-start:8px;top:8px;width:30px;height:30px;background:rgba(255,255,255,.92);border-radius:10px;background:#fff;border:1px solid var(--line);display:grid;place-items:center;box-shadow:0 4px 10px rgba(18,58,30,.10)}
.sc .cov .ic svg{width:17px;height:17px;stroke:var(--g2);fill:none;stroke-width:1.8;stroke-linecap:round;stroke-linejoin:round}
.sc .bd{padding:13px 15px 15px}
.sc h3{font-size:15px;line-height:1.45}
.sc p{font-size:12px;color:var(--ink2);margin-top:6px;line-height:1.7}
.sc .lk{display:inline-flex;align-items:center;gap:5px;font-size:12px;font-weight:800;color:var(--g);margin-top:10px}
.prods{display:grid;grid-template-columns:repeat(4,1fr);gap:16px;margin-top:34px}
.pr{border:1px solid var(--line);border-radius:14px;padding:20px;background:#fff}
.pr b{display:block;font-family:'Cairo',sans-serif;font-size:20px;font-weight:900;color:#0F2A19}
.pr i{display:block;font-style:normal;font-size:12.5px;color:var(--g);margin-top:4px;font-weight:600}
.pr .l{display:flex;justify-content:space-between;font-size:12.5px;color:var(--ink2);margin-top:13px;border-top:1px dashed #E6EFE4;padding-top:10px}
.pr .l em{font-style:normal;color:var(--ink);font-weight:600}
.dgrid{display:grid;grid-template-columns:repeat(3,1fr);gap:20px;margin-top:34px}
.dc{border:1px solid var(--line);border-radius:16px;overflow:hidden;background:#fff;transition:.2s}
.dc:hover{box-shadow:0 14px 30px rgba(18,58,30,.10)}
.dc .im{aspect-ratio:4/2.9;overflow:hidden;background:#F1F6EF}
.dc .im img{width:100%;height:100%;object-fit:cover;transition:transform .5s}
.dc:hover .im img{transform:scale(1.04)}
.dc .bd{padding:16px 18px 18px}
.dc .cp{font-size:11px;font-weight:800;color:var(--g);letter-spacing:.6px}
.dc h3{font-size:16.5px;margin-top:6px;line-height:1.5}
.dc .lk{display:inline-flex;gap:6px;font-size:12.5px;font-weight:800;color:var(--g2);margin-top:10px}
.arts{display:grid;grid-template-columns:repeat(3,1fr);gap:18px;margin-top:34px}
.at{background:#fff;border:1px solid var(--line);border-radius:14px;padding:22px}
.at .tg{display:inline-block;font-size:11px;font-weight:800;color:var(--g2);background:var(--g3);border-radius:999px;padding:4px 11px}
.at h3{font-size:15.5px;margin-top:12px;line-height:1.7}
.at .lk{display:inline-flex;gap:6px;font-size:12.5px;font-weight:800;color:var(--g);margin-top:14px}
.band{background:linear-gradient(100deg,#0E4E23 0%,#14682F 55%,#1B8A3F 100%);color:#fff;padding:40px 0}
.band .in{display:flex;align-items:center;gap:40px;flex-wrap:wrap;justify-content:space-between}
.band .lead{display:flex;align-items:center;gap:26px;flex-wrap:wrap}
.band h2{color:#fff;font-size:23px;line-height:1.45;max-width:16em}
.band .go{background:#fff;color:var(--g2);border-radius:999px;padding:13px 26px;font-size:13.5px;font-weight:900;display:inline-flex;align-items:center;gap:9px;white-space:nowrap}
.band .go:hover{background:#F2FBEF}
.band .nums{display:flex;gap:0;flex-wrap:wrap;align-items:center}
.band .nums div{display:flex;align-items:center;gap:11px;padding:0 22px;border-inline-start:1px solid rgba(255,255,255,.22)}
.band .nums div:first-child{border-inline-start:0;padding-inline-start:0}
.band .nums svg{width:26px;height:26px;stroke:#BFE3BC;fill:none;stroke-width:1.6;flex:none}
.band .nums b{display:block;font-family:'Cairo',sans-serif;font-size:20px;font-weight:900;line-height:1.15}
.band .nums span{font-size:11.5px;color:#CFE7CF}
.ft{background:#fff;border-top:1px solid var(--line);padding:56px 0 24px}
.ft .cols{display:grid;grid-template-columns:1.5fr 1fr 1fr 1fr;gap:34px}
.ft .brand b{color:var(--g2)}
.ft p{font-size:13px;color:var(--ink2);margin-top:14px;max-width:30em;line-height:1.9}
.ft h4{font-family:'Cairo',sans-serif;font-size:14px;font-weight:900;color:#0F2A19;margin-bottom:12px}
.ft .cols>div>a,.ft .cols>div>span{display:block;font-size:13px;color:var(--ink2);padding:4px 0}
.ft .cols>div>a:hover{color:var(--g)}
.ft .fbot{display:flex;justify-content:space-between;gap:16px;flex-wrap:wrap;border-top:1px solid var(--line);margin-top:34px;padding-top:18px;font-size:12px;color:var(--ink2)}
.ft .fbot a{color:var(--ink2)}
@media(max-width:980px){
 .nv{display:none}
 .mnav{display:block;background:#fff;border-bottom:1px solid var(--line);position:sticky;top:80px;z-index:45}
 .mnav .in{display:flex;gap:8px;overflow-x:auto;padding-block:10px;scrollbar-width:none}
 .mnav .in::-webkit-scrollbar{display:none}
 .mnav a{flex:none;font-size:12.5px;font-weight:700;color:var(--g2);border:1px solid var(--line);border-radius:999px;padding:7px 14px;background:var(--g4)}
 .hero .grid{grid-template-columns:1fr;gap:26px}
 .hero{padding-top:28px}
 .hero h1{font-size:32px}
 .hero .grid{display:flex;flex-direction:column;gap:0}
 .markwrap{display:contents}
 .mark{order:1;margin-top:4px}
 .lock{order:2;margin:10px 0 0}
 .hero .grid>div:first-child{order:3;margin-top:22px}
 .fa{order:4;margin-top:20px}
 .fb{order:5;margin-top:12px}
 .lock b{font-size:20px}
 .lock .ln{width:36px}
 .markwrap{padding-bottom:0}
 .fa{position:static;margin-top:18px}
 .fb{position:static;margin-top:12px}
 .strip .in{grid-template-columns:1fr 1fr;gap:14px}
 .svc,.prods{grid-template-columns:1fr 1fr;gap:12px}
 .dgrid,.arts{grid-template-columns:1fr}
 .sec{padding:56px 0}
 .sh h2{font-size:26px}
 .band h2{font-size:21px}
 .band .nums{gap:22px}
 .ft .cols{grid-template-columns:1fr 1fr}
 .brand b{font-size:15px}.brand i{font-size:8px;letter-spacing:1.4px}.brand img{width:38px;height:38px}.hd .in{gap:12px;height:72px}.mnav{top:72px}
 .tb .in{gap:14px;font-size:11.5px}
 .tb .sp{gap:10px}
}
@media(max-width:420px){.prods{grid-template-columns:1fr}.svc{grid-template-columns:1fr 1fr;gap:10px}.sc h3{font-size:13.5px}.sc p{font-size:11.5px}.sc .bd{padding:20px 12px 12px}}
"""

IC_PHONE = '<svg viewBox="0 0 24 24"><path d="M6 3h3l2 5-2 1a12 12 0 0 0 6 6l1-2 5 2v3a2 2 0 0 1-2 2A17 17 0 0 1 4 5a2 2 0 0 1 2-2Z"/></svg>'
IC_MAIL = '<svg viewBox="0 0 24 24"><rect x="3" y="5" width="18" height="14" rx="2"/><path d="m3 7 9 6 9-6"/></svg>'
IC_LEAF = '<svg viewBox="0 0 24 24"><path d="M12 21c0-6 3-9 8-9-1 5-3 9-8 9Z"/><path d="M12 21C12 15 9 12 4 12c1 5 3 9 8 9Z"/></svg>'
IC_CARD = '<svg viewBox="0 0 24 24"><rect x="3" y="5" width="18" height="14" rx="2"/><path d="M7 10h6M7 14h4"/></svg>'
IC_FLASK = '<svg viewBox="0 0 24 24"><path d="M7 3h10v4l-2 2v10a2 2 0 0 1-2 2h-2a2 2 0 0 1-2-2V9L7 7V3Z"/><path d="M9 13h6"/></svg>'
IC_BOOK = '<svg viewBox="0 0 24 24"><path d="M4 5a2 2 0 0 1 2-2h5v18H6a2 2 0 0 1-2-2V5Z"/><path d="M13 3h5a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2h-5"/></svg>'
IC_SPROUT = '<svg viewBox="0 0 24 24"><path d="M12 21V9"/><path d="M12 12c0-4 3-7 8-7 0 5-3 8-8 8Z"/><path d="M12 16c0-3-2-5-6-5 0 4 2 6 6 6Z"/></svg>'

H_BODY = f"""
<div class="tb"><div class="wrap in">
  <a href="tel:+201101871185">{IC_PHONE}<bdi class="n">0110 187 1185</bdi></a>
  <a href="mailto:kemorabiee4@gmail.com">{IC_MAIL}kemorabiee4@gmail.com</a>
  <div class="sp"><span class="lng">AR</span><a href="search.html" aria-label="بحث"><svg viewBox="0 0 24 24"><circle cx="11" cy="11" r="7"/><path d="m16.5 16.5 4.5 4.5"/></svg></a></div>
</div></div>

<header class="hd"><div class="wrap in">
  <a class="brand" href="index.html"><img src="{LOGO}" alt="اجرو تيك جروب"><span><b>اجرو تيك جروب</b><i>AGROTECH GROUP</i></span></a>
  <nav class="nv">
    <a class="on" href="index.html">الرئيسية</a>
    <a href="crops.html">دليل المحاصيل</a>
    <a href="amrad.html">دليل الأمراض</a>
    <a href="actives.html">المستحضرات</a>
    <a href="library.html">المكتبة</a>
    <a href="about.html">من نحن</a>
  </nav>
  <a class="cta" href="{WA}">اطلب استشارة<span class="ar">←</span></a>
</div></header>
<div class="mnav"><div class="wrap in">
  <a href="crops.html">المحاصيل</a><a href="amrad.html">الأمراض</a><a href="actives.html">المستحضرات</a><a href="library.html">المكتبة</a><a href="camera.html">شخّص من صورة</a><a href="about.html">من نحن</a>
</div></div>

<section class="hero"><div class="wrap">
  <div class="grid">
    <div>
      <span class="badge">{IC_LEAF}دليل مصري لتشخيص أمراض النبات والآفات</span>
      <h1>كل عَرَض على الورقة<br><span>له تشخيص ومادة فعالة وجرعة.</span></h1>
      <p>بطاقات تشخيص لكل محصول بالصور، ومستحضرات مسجّلة بالاسم التجاري والمادة الفعالة وفترة الأمان من جداول لجنة المبيدات — بقلم م. كريم ربيع، مهندس مكافحة آفات.</p>
      <div class="btns">
        <a class="cta" href="amrad.html">ابدأ التشخيص<span class="ar">←</span></a>
        <a class="b2" href="camera.html"><svg viewBox="0 0 24 24" style="width:16px;height:16px;stroke:currentColor;fill:none;stroke-width:1.8"><path d="M4 8h3l1.5-2h7L17 8h3v11H4Z"/><circle cx="12" cy="13" r="3"/></svg>شخّص من صورة</a>
      </div>
    </div>
    <div class="markwrap">
      <svg class="mark" viewBox="0 0 1000 200" preserveAspectRatio="xMidYMid meet" role="img" aria-label="AGROTECH">
        <defs>
          <pattern id="hph" patternUnits="userSpaceOnUse" x="0" y="0" width="1000" height="200">
            <image href="images/heroes/tomato.jpg" x="0" y="0" width="1000" height="200" preserveAspectRatio="xMidYMid slice"/>
          </pattern>
        </defs>
        <text x="500" y="150" text-anchor="middle" font-family="Cairo, sans-serif" font-weight="900" font-size="186" letter-spacing="-3" fill="url(#hph)">AGROTECH</text>
      </svg>
      <div class="lock">
        <span class="ln"></span>
        <div style="text-align:center"><b>اجرو تيك جروب</b><i>AGROTECH GROUP</i></div>
        <span class="ln"></span>
      </div>
      <div class="fcard fa">
        <img src="images/amrad/amrad-potato-d4.webp" alt="بطاقة تشخيص">
        <div><div class="t">بطاقات التشخيص</div><div class="v"><bdi class="n">2,059</bdi> بطاقة</div></div>
      </div>
      <div class="fcard fb">
        <h5><em></em>الدليل مبني على المصادر</h5>
        <div class="r"><span>محاصيل موثّقة</span><b><bdi class="n">68</bdi></b></div>
        <div class="r"><span>مواد فعالة</span><b><bdi class="n">233</bdi></b></div>
        <div class="r"><span>مقالات تطبيقية</span><b><bdi class="n">85</bdi></b></div>
      </div>
    </div>
  </div>
  <div class="strip"><div class="in">
    <div class="s"><span class="ic">{IC_CARD}</span><div><b><bdi class="n">2,059</bdi></b><span>بطاقة تشخيص</span></div></div>
    <div class="s"><span class="ic">{IC_FLASK}</span><div><b><bdi class="n">233</bdi></b><span>مادة فعالة</span></div></div>
    <div class="s"><span class="ic">{IC_BOOK}</span><div><b><bdi class="n">85</bdi></b><span>مقالة تطبيقية</span></div></div>
    <div class="s"><span class="ic">{IC_SPROUT}</span><div><b><bdi class="n">68</bdi></b><span>محصولًا موثّقًا</span></div></div>
  </div></div>
</div></section>

<section class="sec"><div class="wrap">
  <div class="sh"><div><h2>حلول <span>الدليل</span></h2><p>أربع أدوات بتغطي الطريق من العَرَض لحد الجرعة.</p></div><a class="more" href="about.html">اعرف أكتر عن الدليل</a></div>
  <div class="svc">
""" + "".join(f"""    <a class="sc" href="{u}"><span class="cov"><img src="{cv}" alt="{t}" loading="lazy"><span class="ic"><svg viewBox="0 0 24 24" stroke-linecap="round" stroke-linejoin="round">{ic}</svg></span></span><span class="bd"><h3>{t}</h3><p>{d}</p><span class="lk">اعرف المزيد ←</span></span></a>
""" for (t, d, u, ic, cv) in SERVICES) + f"""  </div>
</div></section>

<section class="band"><div class="wrap in">
  <div class="lead">
    <h2>جاهز تعرف العَرَض اللي على محصولك والمادة الفعالة والجرعة؟</h2>
    <a class="go" href="{WA}">تواصل معنا الآن ←</a>
  </div>
  <div class="nums">
    <div>{IC_CARD}<div><b><bdi class="n">2,059</bdi></b><span>بطاقة تشخيص</span></div></div>
    <div>{IC_FLASK}<div><b><bdi class="n">233</bdi></b><span>مادة فعالة</span></div></div>
    <div>{IC_BOOK}<div><b><bdi class="n">85</bdi></b><span>مقالة تطبيقية</span></div></div>
    <div>{IC_SPROUT}<div><b><bdi class="n">68</bdi></b><span>محصولًا موثّقًا</span></div></div>
  </div>
</div></section>
"""


def footer():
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


def _fin(body):
    return body.replace('{footer()}', footer()).replace('{WA}', WA)


def page(title, desc, css, body):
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


H_BODY = _fin(H_BODY + footer())

open('preview-h.html', 'w').write(page(
    'اجرو تيك جروب — اتجاه فاتح أخضر (preview-h)',
    'دليل مصري لتشخيص أمراض النبات: العَرَض، المادة الفعالة، الجرعة.', H_CSS, H_BODY))
print('ok', [p['trade'] for p in picks[:4]])
