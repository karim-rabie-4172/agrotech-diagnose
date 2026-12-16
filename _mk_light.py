import json, re, collections

phi = json.load(open('data/phi.json'))
bad = {'—', '-', '', 'غير محدد', 'غير معروف'}
rows = [r for r in phi if r.get('trade') and r['trade'].strip() not in bad and len(r['trade'].strip()) > 1
        and r.get('active_ar') and r.get('phi') is not None and r.get('crop')]
tc = collections.Counter(r['trade'] for r in rows)
picks = []
for trade, _ in tc.most_common(12):
    rs = [r for r in rows if r['trade'] == trade]
    crop = collections.Counter(r['crop'] for r in rs).most_common(1)[0][0]
    r = [x for x in rs if x['crop'] == crop][0]
    if 'توتا' in r['pest'] or r['crop'] in [x['crop'] for x in picks]:
        continue
    picks.append(r)
    if len(picks) == 3:
        break

CSS = """
.hd{position:sticky;top:0;background:rgba(10,20,16,.97);backdrop-filter:blur(12px);border-bottom:1px solid rgba(255,255,255,.09)}
.k-chips{background:#0c1811;border-bottom:1px solid rgba(255,255,255,.07)}
.k-chips .in{display:flex;gap:8px;overflow-x:auto;padding:11px 0;scrollbar-width:none}
.k-chips .in::-webkit-scrollbar{display:none}
.k-chips a{flex:0 0 auto;font-size:12.5px;font-weight:800;color:var(--txt2);border:1px solid rgba(255,255,255,.13);border-radius:999px;padding:7px 14px;white-space:nowrap}
.k-chips a.on{border-color:var(--line2);color:var(--gold-l);background:rgba(201,169,97,.10)}
:root{--bg:#0a1410;--bg2:#0d1a13;--panel:#0f1d16;--panel2:#12241b;--gold:#c9a961;--gold-l:#E6D3A3;--gold-d:#a88a45;--txt:#F1F5F0;--txt2:#CBD6CD;--mut:#93A498;--line:rgba(255,255,255,.10);--line2:rgba(201,169,97,.28)}
.d-hero{position:relative;padding:56px 0 0;overflow:hidden}
header.hd{background:#0a1410;border-bottom:1px solid rgba(255,255,255,.09)}
.d-hero .grid{display:grid;grid-template-columns:1.08fr .92fr;gap:56px;align-items:center}
.d-hero h1{font-size:44px;line-height:1.3;color:#fff;margin:14px 0 0;font-weight:900;letter-spacing:-.4px}
.d-hero h1 em{font-style:normal;color:var(--gold-l);font-family:'Amiri',serif;font-weight:700}
.d-hero p{font-size:16px;line-height:1.95;color:var(--txt2);margin-top:14px;max-width:32em}
.d-hero .pic{border-radius:22px;overflow:hidden;border:1px solid rgba(255,255,255,.12);background:#0c1712;aspect-ratio:4/3.1}
.d-hero .pic img{width:100%;height:100%;object-fit:cover}
.d-hero-bg{background-size:cover;background-position:center 40%;padding-top:76px;padding-bottom:8px}
.d-hero-bg .veil{position:absolute;inset:0;z-index:0;background:linear-gradient(180deg,rgba(10,20,16,.92) 0%,rgba(10,20,16,.78) 35%,rgba(10,20,16,.95) 100%)}
.d-hero-bg .wrap{position:relative;z-index:2}
.d-hero-bg .grid{grid-template-columns:1fr;gap:0}
.d-hero-bg h1,.d-hero-bg p{max-width:24em}
.d-search{display:flex;align-items:center;gap:9px;background:rgba(255,255,255,.05);border:1px solid rgba(255,255,255,.14);border-radius:999px;padding:0 6px 0 16px;height:54px;max-width:440px;margin-top:26px}
.d-search svg{width:17px;height:17px;stroke:var(--gold-l);fill:none;stroke-width:2;flex:0 0 auto}
.d-search input{flex:1;min-width:0;background:transparent;border:0;outline:0;color:var(--txt);font:inherit;font-size:13.5px}
.d-search input::placeholder{color:var(--mut)}
.d-search button{height:40px;padding:0 22px;border:0;border-radius:999px;background:linear-gradient(180deg,var(--gold-l),var(--gold));color:#20180a;font:inherit;font-size:13px;font-weight:900;cursor:pointer;flex:0 0 auto}
.d-cta-row{display:flex;gap:12px;margin-top:26px;flex-wrap:wrap;align-items:center}
.d-b1{height:54px;padding:0 28px;border-radius:999px;background:linear-gradient(180deg,var(--gold-l),var(--gold));color:#20180a;font-size:15px;font-weight:900;display:inline-flex;align-items:center;gap:10px;box-shadow:0 14px 32px rgba(201,169,97,.24)}
.d-b1 svg{width:17px;height:17px;stroke:#20180a;fill:none;stroke-width:2.6}
.d-nums{margin-top:56px;border-top:1px solid rgba(255,255,255,.10);border-bottom:1px solid rgba(255,255,255,.10)}
.d-nums .in{display:grid;grid-template-columns:repeat(4,1fr);padding:24px 0}
.d-nums .n{display:flex;align-items:baseline;gap:9px;justify-content:center;border-inline-start:1px solid rgba(255,255,255,.08)}
.d-nums .n:first-child{border:0}
.d-nums b{font-size:26px;font-weight:900;color:var(--gold-l);line-height:1}
.d-nums span{font-size:12.5px;font-weight:700;color:var(--mut)}
.d-sec{padding:92px 0}
.d-sec.alt{background:#08120d}
.d-head{max-width:600px;margin-bottom:40px}
.d-eyebrow{display:inline-flex;align-items:center;gap:10px;font-size:12px;font-weight:800;color:var(--gold-l)}
.d-eyebrow i{width:26px;height:1px;background:var(--gold);display:block}
.d-head h2{font-size:31px;line-height:1.4;color:#fff;margin-top:12px;font-weight:900}
.d-head h2 em{font-style:normal;color:var(--gold-l);font-family:'Amiri',serif;font-weight:700}
.d-svc{display:grid;grid-template-columns:repeat(3,1fr);gap:18px}
.d-sv{background:linear-gradient(180deg,var(--panel2),var(--panel));border:1px solid var(--line);border-radius:18px;padding:28px 26px;display:flex;flex-direction:column;gap:13px;transition:border-color .2s,transform .2s}
.d-sv:hover{border-color:var(--line2);transform:translateY(-3px)}
.d-sv i{width:48px;height:48px;border-radius:14px;background:rgba(201,169,97,.12);border:1px solid var(--line2);display:flex;align-items:center;justify-content:center}
.d-sv i svg{width:22px;height:22px;stroke:var(--gold-l);fill:none;stroke-width:1.9;stroke-linecap:round;stroke-linejoin:round}
.d-sv b{font-size:16.5px;font-weight:900;color:#fff}
.d-sv span{font-size:13px;line-height:1.9;color:var(--txt2)}
.d-prs{display:grid;grid-template-columns:repeat(3,1fr);gap:18px}
.d-pr{background:linear-gradient(180deg,var(--panel2),var(--panel));border:1px solid var(--line);border-radius:18px;padding:24px;display:flex;flex-direction:column;gap:12px;transition:border-color .2s,transform .2s}
.d-pr:hover{border-color:var(--line2);transform:translateY(-3px)}
.d-pr b{display:block;font-size:18px;font-weight:900;color:#fff}
.d-pr i{display:block;font-style:normal;font-size:12.5px;font-weight:700;color:var(--gold-l);margin-top:3px}
.d-pr .kv{display:flex;justify-content:space-between;gap:10px;font-size:12.5px;padding-top:10px;border-top:1px solid rgba(255,255,255,.07)}
.d-pr .kv span{color:var(--mut);font-weight:700}
.d-pr .kv em{font-style:normal;color:var(--txt2);font-weight:800;text-align:end}
.d-pr .phi{margin-top:auto;font-size:12px;font-weight:700;color:var(--mut);display:flex;justify-content:space-between;border-top:1px solid rgba(255,255,255,.07);padding-top:11px}
.d-pr .phi em{font-style:normal;color:var(--gold-l);font-weight:900}
.d-dgrid{display:grid;grid-template-columns:repeat(3,1fr);gap:18px}
.d-dc{display:flex;flex-direction:column;background:linear-gradient(180deg,var(--panel2),var(--panel));border:1px solid var(--line);border-radius:18px;overflow:hidden;transition:border-color .2s,transform .2s}
.d-dc:hover{border-color:var(--line2);transform:translateY(-3px)}
.d-dc .im{position:relative;height:170px;background:#0c1712;overflow:hidden}
.d-dc .im img{width:100%;height:100%;object-fit:cover}
.d-dc .im:after{content:"";position:absolute;inset:0;background:linear-gradient(180deg,rgba(10,20,16,0) 50%,rgba(10,20,16,.88) 100%)}
.d-dc .crop{position:absolute;top:12px;inset-inline-start:12px;z-index:2;font-size:10.5px;font-weight:900;color:var(--gold-l);background:rgba(8,17,12,.82);border:1px solid var(--line2);border-radius:999px;padding:3px 10px}
.d-dc .bd{padding:17px 18px 19px;display:flex;flex-direction:column;gap:9px;flex:1}
.d-dc h3{font-size:15px;font-weight:900;color:#fff;line-height:1.6}
.d-dc .go{margin-top:auto;display:inline-flex;align-items:center;gap:6px;font-size:12px;font-weight:900;color:var(--gold-l)}
.d-dc .go svg{width:13px;height:13px;stroke:var(--gold);fill:none;stroke-width:2.6}
.d-cta{background:linear-gradient(120deg,#10241a,#0a1710 60%);border:1px solid var(--line2);border-radius:22px;padding:40px 42px;display:flex;align-items:center;gap:28px;flex-wrap:wrap}
.d-cta b{display:block;font-size:22px;font-weight:900;color:#fff;line-height:1.5}
.d-cta span{display:block;font-size:13.5px;color:var(--txt2);margin-top:7px}
.d-cta .d-b1{margin-inline-start:auto}
@media(max-width:1080px){.d-hero .grid{grid-template-columns:1fr;gap:34px}.d-svc,.d-prs,.d-dgrid{grid-template-columns:repeat(2,1fr)}}
@media(max-width:700px){
  .d-hero{padding-top:34px}.d-hero-bg{padding-top:44px}
  .d-hero h1{font-size:29px;line-height:1.42}.d-hero p{font-size:14.5px}
  .d-nums{margin-top:36px}.d-nums .in{grid-template-columns:1fr 1fr;gap:16px 0;padding:18px 0}
  .d-nums .n:nth-child(3){border:0}.d-nums b{font-size:21px}
  .d-sec{padding:56px 0}.d-head{margin-bottom:26px}.d-head h2{font-size:24px}
  .d-svc,.d-prs,.d-dgrid{grid-template-columns:1fr}
  .d-cta{padding:26px 22px}.d-cta .d-b1{margin:0;width:100%;justify-content:center}
  .d-b1{width:100%;justify-content:center}
}
"""



NAMES = ['d-hero-bg','d-hero','d-nums','d-sec','d-head','d-eyebrow','d-svc','d-sv','d-prs','d-pr',
         'd-dgrid','d-dc','d-cta-row','d-cta','d-b1','d-search']
def ren(t):
    for n in NAMES:
        t = t.replace(n, 'k-' + n[2:])
    return t

def nums():
    return """<div class="d-nums"><div class="wrap"><div class="in">
  <div class="n"><b><bdi class="n">68</bdi></b><span>محصولًا موثّقًا</span></div>
  <div class="n"><b><bdi class="n">2,059</bdi></b><span>بطاقة تشخيص</span></div>
  <div class="n"><b><bdi class="n">233</bdi></b><span>مادة فعالة</span></div>
  <div class="n"><b><bdi class="n">85</bdi></b><span>مقالة تطبيقية</span></div>
</div></div></div>"""


services = """<section class="d-sec"><div class="wrap">
  <div class="d-head"><span class="d-eyebrow"><i></i> إيه اللي بنقدمه</span><h2>خدمات <em>أجروتك</em></h2></div>
  <div class="d-svc">
    <a class="d-sv" href="amrad.html"><i><svg viewBox="0 0 24 24"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.6-3.6"/></svg></i><b>تشخيص أمراض وآفات</b><span>بطاقة لكل محصول: الأعراض بالصور والفرق بينها وبين المشاكل الشبهة.</span></a>
    <a class="d-sv" href="control.html"><i><svg viewBox="0 0 24 24"><path d="M9 3h6v4l4 11a2 2 0 0 1-1.9 2.6H6.9A2 2 0 0 1 5 18L9 7Z"/><path d="M9.6 13h4.8"/></svg></i><b>برامج مكافحة</b><span>خطط رش بالمادة الفعالة والجرعة وفترة الأمان.</span></a>
    <a class="d-sv" href="https://wa.me/201101871185"><i><svg viewBox="0 0 24 24"><path d="M12 2a10 10 0 0 0-8.6 15L2 22l5.2-1.4A10 10 0 1 0 12 2Z"/><path d="M8.6 8.6c.4-.5 1.2-.5 1.5 0l.7 1.1c.2.3.1.6-.1.8l-.4.4c-.2.2-.2.4-.1.6.3.6 1.4 1.7 2 2 .2.1.4.1.6-.1l.4-.4c.2-.2.5-.3.8-.1l1.1.7c.5.3.5 1.1 0 1.5-.4.4-1 .7-1.6.7-1.4 0-3.2-1-4.5-2.3S7.4 10.6 7.4 9.2c0-.6.3-1.2.7-1.6Z"/></svg></i><b>استشارة ميدانية</b><span>ابعت صورة العَرَض على واتساب، والرد بالتشخيص والجرعة.</span></a>
  </div>
</div></section>"""


def products():
    items = []
    for r in picks:
        items.append(f"""    <a class="d-pr" href="actives.html"><b>{r['trade']}</b><i>{r['active_ar']}</i>
      <div class="kv"><span>المحصول</span><em>{r['crop']}</em></div>
      <div class="kv"><span>الاستخدام</span><em>{r['pest']}</em></div>
      <div class="phi"><span>فترة الأمان</span><em><bdi class="n">{r['phi']}</bdi> يوم</em></div></a>""")
    return """<section class="d-sec alt"><div class="wrap">
  <div class="d-head"><span class="d-eyebrow"><i></i> المستحضرات</span><h2>مستحضرات <em>مسجّلة</em></h2></div>
  <div class="d-prs">
""" + "\n".join(items) + """
  </div>
</div></section>"""


diseases = """<section class="d-sec"><div class="wrap">
  <div class="d-head"><span class="d-eyebrow"><i></i> دليل الأمراض</span><h2>أمراض <em>شائعة</em></h2></div>
  <div class="d-dgrid">
    <a class="d-dc" href="disease-potato-late-blight.html"><div class="im"><img src="images/amrad/amrad-potato-d4.webp" alt="اللفحة المتأخرة في البطاطس" loading="lazy"><span class="crop">البطاطس</span></div><div class="bd"><h3>اللفحة المتأخرة في البطاطس</h3><span class="go">تفاصيل المرض <svg viewBox="0 0 24 24"><path d="M19 12H5"/><path d="m11 6-6 6 6 6"/></svg></span></div></a>
    <a class="d-dc" href="disease-grape-powdery-mildew.html"><div class="im"><img src="images/amrad/amrad-grape-p145.webp" alt="البياض الدقيقى في العنب" loading="lazy"><span class="crop">العنب</span></div><div class="bd"><h3>البياض الدقيقى في العنب</h3><span class="go">تفاصيل المرض <svg viewBox="0 0 24 24"><path d="M19 12H5"/><path d="m11 6-6 6 6 6"/></svg></span></div></a>
    <a class="d-dc" href="disease-datepalm-red-palm-weevil.html"><div class="im"><img src="images/amrad/ins-rpw.webp" alt="سوسة النخيل الحمراء" loading="lazy"><span class="crop">النخيل</span></div><div class="bd"><h3>سوسة النخيل الحمراء</h3><span class="go">تفاصيل المرض <svg viewBox="0 0 24 24"><path d="M19 12H5"/><path d="m11 6-6 6 6 6"/></svg></span></div></a>
  </div>
</div></section>"""

cta = """<section class="d-sec" style="padding-top:0"><div class="wrap">
  <div class="d-cta">
    <div><b>عندك عَرَض مش عارف تشخّصه؟</b><span>ابعت الصورة على واتساب، والرد بالتشخيص والجرعة.</span></div>
    <a class="d-b1" href="https://wa.me/201101871185">أرسل صورة على واتساب <svg viewBox="0 0 24 24"><path d="M19 12H5"/><path d="m11 6-6 6 6 6"/></svg></a>
  </div>
</div></section>"""

# ---------- preview-d (built from preview-c shell) ----------
src = open('preview-c.html').read()
head = src[:src.index('</head>') + 7]
tb_start = src.index('<div class="tb">')
tb_end = src.index('</div></div></div>', tb_start) + len('</div></div></div>')
tb = src[tb_start:tb_end]
hd_start = src.index('<header class="hd">')
hd = src[hd_start:src.index('</header>', hd_start) + len('</header>')]
foot = src[src.index('<footer class="ft">'):src.index('</footer>') + len('</footer>')]
drw_start = src.index('<div class="drw"')
drw = src[drw_start:src.index('</script>', src.index('<script>', drw_start)) + 9]
shell_top = tb + '\n' + hd + '''

<div class="k-chips"><div class="wrap"><div class="in">
  <a class="on" href="preview-d.html">الرئيسية</a>
  <a href="crops.html">المحاصيل</a>
  <a href="amrad.html">الأمراض</a>
  <a href="actives.html">المستحضرات</a>
  <a href="library.html">المكتبة</a>
</div></div></div>
'''
shell_bottom = foot + '\n' + drw
head = head.replace('</head>', '<style>' + ren(CSS) + '</style>\n</head>')

pd_body = f"""
<section class="d-hero"><div class="wrap">
  <div class="grid">
    <div>
      <span class="d-eyebrow"><i></i> إرشاد زراعي موثّق</span>
      <h1>تشخيص المشكلة في المحصول،<br><em>والعلاج الصح من أول مرة</em></h1>
      <p>العَرَض بالصورة، المادة الفعالة، والجرعة — لكل محصول في مصر.</p>
      <div class="d-cta-row"><a class="d-b1" href="amrad.html">ابدأ التشخيص <svg viewBox="0 0 24 24"><path d="M19 12H5"/><path d="m11 6-6 6 6 6"/></svg></a></div>
      <form class="d-search" action="search.html" method="get" role="search">
        <svg viewBox="0 0 24 24"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.6-3.6"/></svg>
        <input type="search" name="q" placeholder="اكتب اسم المرض أو المحصول…" aria-label="ابحث في الدليل">
        <button type="submit">ابحث</button>
      </form>
    </div>
    <div class="pic"><img src="images/heroes/tomato.jpg" alt="حقل طماطم"></div>
  </div>
</div>
{nums()}
</section>
{services}
{products()}
{diseases}
{cta}
"""
open('preview-d.html', 'w').write(head + '<body>' + shell_top + ren(pd_body) + shell_bottom)

# ---------- index.html ----------
idx = open('index.html').read()
ihead = idx[:idx.index('</head>') + 7]
ihead = re.sub(r'<style id="ag-dark-inner2">.*?</style>', '', ihead, flags=re.S)
ihead = ihead.replace('</head>', '<style id="ag-dark-inner2">' + ren(CSS) + '</style>\n</head>')
hdr_start = idx.index('<header class="hd">')
header = idx[hdr_start:idx.index('</header>') + len('</header>')]
wab_start = idx.index('<section class="waband">')
waband = idx[wab_start:idx.index('</section>', wab_start) + len('</section>')]
foot_start = idx.index('<footer class="ft">')
footer = idx[foot_start:idx.index('</footer>') + len('</footer>')]
drw_start = idx.index('<div class="drw"')
drawer = idx[drw_start:idx.index('<script>', drw_start)]
s0 = idx.index('<script>', drw_start)
drawer_script = idx[s0:idx.index('</script>', s0) + 9]

idx_body = f"""
{header}

<section class="d-hero d-hero-bg" style="background-image:url('images/hero-home2.webp')">
  <div class="veil"></div>
  <div class="wrap">
    <div class="grid">
      <div>
        <span class="d-eyebrow"><i></i> إرشاد ميداني مصري · بصور وأعراض حقيقية</span>
        <h1>من العَرَض…<br><em>إلى العلاج الصحيح</em></h1>
        <p>صورة العَرَض، المادة الفعالة، والجرعة — لكل محصول في مصر والمنطقة العربية.</p>
        <div class="d-cta-row"><a class="d-b1" href="crops.html">اكتشف المحاصيل <svg viewBox="0 0 24 24"><path d="M19 12H5"/><path d="m11 6-6 6 6 6"/></svg></a></div>
        <form class="d-search" action="search.html" method="get" role="search">
          <svg viewBox="0 0 24 24"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.6-3.6"/></svg>
          <input type="search" name="q" placeholder="ابحث عن مرض، آفة، أو محصول…" aria-label="ابحث">
          <button type="submit">ابحث</button>
        </form>
      </div>
    </div>
  </div>
  {nums()}
</section>

{services}
{products()}
{diseases}

{waband}
{footer}

{drawer}
{drawer_script}
</body>
</html>
"""
open('index.html', 'w').write(ihead + ren(idx_body))
print('ok', [p['trade'] for p in picks])
