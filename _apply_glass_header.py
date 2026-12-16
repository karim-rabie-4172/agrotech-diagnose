# -*- coding: utf-8 -*-
"""Replace the header with the glass header (karim's chosen mockup) on every page."""
import io, glob, re, sys

CSS = """<style id="gglass">
body > .tb{display:none!important}
.glass{position:fixed;top:0;left:0;right:0;z-index:210;padding:9px 10px 0;transition:background .18s}
.glass.solid{background:rgba(14,42,27,.97);border-bottom:1px solid rgba(255,255,255,.14)}
.grow{display:flex;align-items:center;gap:7px;background:rgba(255,255,255,.13);backdrop-filter:blur(16px);-webkit-backdrop-filter:blur(16px);border:1px solid rgba(255,255,255,.26);border-radius:16px;padding:6px 7px}
.gbtn{height:34px;min-width:34px;border-radius:11px;background:rgba(255,255,255,.18);border:1px solid rgba(255,255,255,.24);color:#fff;display:flex;align-items:center;justify-content:center;padding:0 9px;cursor:pointer}
.gbtn svg{width:15px;height:15px}
.glogo{width:32px;height:32px;border-radius:50%;background:#fff;display:flex;align-items:center;justify-content:center;overflow:hidden;flex:0 0 auto}
.glogo img{width:100%;height:100%;object-fit:cover}
.gbrand b{display:block;color:#fff;font-size:12.5px;font-weight:900;line-height:1.15}
.gbrand span{display:block;color:#d9ecdd;font-size:7px;letter-spacing:.16em}
.gsp{flex:1}
.gtemp{color:#fff;font-weight:900;font-size:11.5px;background:rgba(255,255,255,.18);border:1px solid rgba(255,255,255,.24);border-radius:999px;padding:6px 9px;display:flex;align-items:center;gap:4px}
.gtemp svg{width:13px;height:13px}
.gsearch{margin:8px 2px 0;display:flex;align-items:center;gap:8px;background:rgba(255,255,255,.94);border-radius:999px;height:38px;padding:0 13px;box-shadow:0 8px 20px rgba(0,0,0,.25)}
.gsearch svg{width:15px;height:15px;flex:0 0 auto}
.gsearch input{flex:1;min-width:0;border:0;background:transparent;font-family:inherit;font-size:12px;font-weight:600;color:#1E4620;outline:none}
.gsearch input::placeholder{color:#6c7a6c;font-weight:600}
.gnav{display:flex;gap:6px;margin:8px 2px 0;overflow-x:auto;scrollbar-width:none}@media(max-width:760px){body.ghasband .gnav{display:grid!important;grid-template-columns:repeat(4,minmax(0,1fr))!important}body.ghasband .gnav .gchip{justify-content:center;text-align:center;white-space:nowrap;font-size:10.5px!important;padding:7px 2px!important;min-width:0}body.ghasband::before{height:208px!important}body.ghasband>main,body.ghasband>.pg,body.ghasband>.wrap,body.ghasband>.hero{padding-top:216px!important}}
.gnav::-webkit-scrollbar{display:none}
.gchip{flex:0 0 auto;padding:6px 11px;border-radius:999px;font-size:11.5px;font-weight:800;color:#fff;background:rgba(255,255,255,.15);border:1px solid rgba(255,255,255,.28);text-decoration:none}
.gchip.on{background:#c9a227;color:#0e2a1b;border-color:#c9a227}
.htitle{color:#fff;font-weight:900;font-size:23px;line-height:1.15;text-shadow:0 2px 10px rgba(0,0,0,.35)}
.htitle small{display:block;font-size:10.5px;font-weight:700;color:#cfe4d4;margin-bottom:2px}
body.ghashero .ph-hero{padding-top:118px!important}
body.ghashero .t-hero,body.ghashero .d-hero,body.ghashero .chero{padding-top:182px!important}
body.ghashero .t-hero,body.ghashero .d-hero{display:block}
body.ghashero .ph-hero{--ph-h:430px!important;min-height:430px!important;padding-top:0!important}
@media(max-width:600px){body.ghashero .ph-hero{--ph-h:380px!important;min-height:380px!important}}
body.ghashero .t-hero > .w,body.ghashero .d-hero > .w{padding-top:56px!important}
body.ghasband{padding-top:0}
body.ghasband::before{content:"";position:fixed;top:0;left:0;right:0;height:172px;background:linear-gradient(180deg,#0e2a1b,#123a26 60%,#0e2a1b);z-index:200}
body.ghasband > main,body.ghasband > .pg,body.ghasband > .wrap,body.ghasband > .hero{padding-top:182px}
</style>"""

JS = """<script id="gglass-js">
(function(){
  var g=document.getElementById('glass');
  function onScroll(){ if(g) g.classList.toggle('solid', window.scrollY > 60); }
  window.addEventListener('scroll', onScroll, {passive:true}); onScroll();
  document.addEventListener('click',function(e){
    var b=e.target.closest('.agback'); if(!b) return;
    e.preventDefault();
    if(history.length>1){history.back();}else{location.href='index.html';}
  });
  var w=document.getElementById('hwx');
  if(w){
    function show(t){w.querySelector('b').textContent=Math.round(t);w.hidden=false;}
    try{var c=JSON.parse(sessionStorage.getItem('wx-alx')||'null');if(c&&Date.now()-c.t<900000){show(c.v);}}catch(e){}
    fetch('https://api.open-meteo.com/v1/forecast?latitude=31.2001&longitude=29.9187&current=temperature_2m&timezone=Africa%2FCairo')
      .then(function(r){return r.json();})
      .then(function(j){var v=j&&j.current&&j.current.temperature_2m;if(typeof v==='number')show(v);})
      .catch(function(){});
  }
})();
</script>"""

LINKS = [('index.html','الرئيسية'),('crops.html','المحاصيل'),('amrad.html','الأمراض'),
         ('deficiency.html','نقص العناصر'),('actives.html','المستحضرات'),('weeds.html','الحشائش'),
         ('library.html','المكتبة'),('about.html','عن أجروتك')]

def active_for(f):
    if f.startswith('crop-'): return 'crops.html'
    if f.startswith('disease-') or f.startswith('group-'): return 'amrad.html'
    return f

GLASS = '''<div class="glass" id="glass">
  <div class="grow">
    <button type="button" class="gbtn agback" aria-label="رجوع"><svg viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="M9 6l6 6-6 6"/></svg></button>
    <a class="glogo" href="index.html" aria-label="اجرو تيك جروب"><img src="images/brand/logo-2026-group.jpg" alt="اجرو تيك جروب"></a>
    <a class="gbrand" href="index.html"><b>اجرو تيك جروب</b><span>AGROTECH GROUP</span></a>
    <div class="gsp"></div>
    <span class="gtemp" id="hwx" hidden><svg viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M2 12h2M20 12h2M5 5l1.5 1.5M17.5 17.5L19 19M19 5l-1.5 1.5M6.5 17.5L5 19"/></svg><b></b>&deg;</span>
    <a class="gbtn" href="camera.html" aria-label="شخّص من صورة"><svg viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M3 8h3l2-3h8l2 3h3v11H3z"/><circle cx="12" cy="13" r="3.2"/></svg></a>
  </div>
  <form class="gsearch" action="search.html" role="search">
    <svg viewBox="0 0 24 24" fill="none" stroke="#7b887b" stroke-width="2.2" stroke-linecap="round"><circle cx="11" cy="11" r="7"/><path d="M20 20l-3.5-3.5"/></svg>
    <input type="search" name="q" placeholder="دور على محصول أو مرض أو مستحضر…" aria-label="بحث">
  </form>
  <nav class="gnav" aria-label="أقسام الموقع">%s</nav>
</div>'''

def chips(f):
    act=active_for(f); out=[]
    for href,label in LINKS:
        out.append('<a class="gchip%s" href="%s">%s</a>' % (' on' if href==act else '', href, label))
    return ''.join(out)

SKIP=('preview-','index-v2','voicetest','prev-','_one','_rows','about-ref','index_prev','index.html')
FILES = sys.argv[1:] or sorted(glob.glob('*.html'))
done=[];skip=[]
for f in FILES:
    if f.startswith(SKIP): continue
    s=io.open(f,encoding='utf-8').read()
    if 'id="gglass"' in s: skip.append(f); continue
    i=s.find('<header')
    if i<0: skip.append(f); continue
    j=s.find('</header>',i)+9
    k=s.find('<nav class="aglinks"',j)
    if k>=0 and k-j<40:
        j=s.find('</nav>',k)+6
    glass=GLASS % chips(f)
    hashero = any(k in s for k in ('ph-hero','t-hero','d-hero','chero','ghero'))
    s = s[:i] + glass + s[j:]
    cls = 'ghashero' if hashero else 'ghasband'
    def fixbody(m):
        attrs = m.group(1)
        cm = re.search(r'class="([^"]*)"', attrs)
        if cm:
            new = [c for c in cm.group(1).split() if not c.startswith('ghas')]
            new.append(cls)
            return '<body' + attrs[:cm.start()] + 'class="%s"' % ' '.join(new) + attrs[cm.end():] + '>'
        return '<body' + attrs + ' class="%s">' % cls
    if ('ghasband' not in s and 'ghashero' not in s) or re.search(r'class="[^"]*"[^>]*class="', s.split('>')[0] + s[s.find('<body'):s.find('>', s.find('<body'))+1]):
        s = re.sub(r'<body([^>]*)>', fixbody, s, count=1)
    s = s.replace('</head>', CSS+'\n</head>', 1)
    s = s.replace('</body>', JS+'\n</body>', 1)
    io.open(f,'w',encoding='utf-8').write(s)
    done.append(f)
print('done',len(done),'skip',len(skip), skip[:6])
