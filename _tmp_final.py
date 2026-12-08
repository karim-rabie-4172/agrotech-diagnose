# -*- coding: utf-8 -*-
import io, re

P = 'preview-home-1.html'
s = io.open(P, encoding='utf-8').read()

head = s[:s.index('<body>')]
hdr_s = s.index('<header>'); hdr_e = s.index('</header>') + len('</header>')
header = s[hdr_s:hdr_e]
foot_s = s.index('<footer>')
tail = s[foot_s:]

CSS = """
<style id="hp-css">
:root{--g900:#0b2e22;--g700:#155f45;--gold:#c8a24a;--cream:#f7f3e6;--ink:#1f2f28;--line:rgba(11,46,34,.12)}
.hp{background:var(--cream)}
.hp-wrap{max-width:640px;margin:0 auto;padding:0 16px}
.hp-hero{position:relative;overflow:hidden;background:var(--g900)}
.hp-hero>img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;animation:hpz 20s ease-out both}
.hp-hero .scrim{position:absolute;inset:0;background:linear-gradient(180deg,rgba(6,26,19,.62) 0%,rgba(6,26,19,.34) 42%,rgba(6,26,19,.93) 100%)}
.hp-hero .in{position:relative;padding:24px 16px 22px;max-width:640px;margin:0 auto}
.hp-k{font-size:11.5px;font-weight:900;color:var(--gold);letter-spacing:.5px;margin:0 0 8px}
.hp-hero h1{font-size:27px;line-height:1.36;font-weight:900;color:#fff;margin:0 0 8px;text-shadow:0 1px 10px rgba(0,0,0,.35)}
.hp-hero h1 em{font-style:normal;color:#f0d79a}
.hp-sub{font-size:13px;line-height:1.85;color:#dbe7df;margin:0 0 14px}
.hp-search{display:flex;gap:8px;background:#fff;border-radius:16px;padding:7px;box-shadow:0 24px 48px -30px rgba(0,0,0,.85)}
.hp-search input{flex:1;min-width:0;border:0;outline:0;background:transparent;font-family:inherit;font-size:14.5px;padding:11px 10px;color:var(--ink)}
.hp-search a{flex:0 0 auto;background:var(--gold);color:#1b1405;font-weight:900;font-size:13.5px;padding:12px 20px;border-radius:12px;text-decoration:none;display:inline-flex;align-items:center}
.hp-box{margin-top:10px;background:#fff;border-radius:14px;padding:4px 12px 10px;max-height:54vh;overflow:auto;box-shadow:0 24px 48px -34px rgba(0,0,0,.85)}
.hp-box[hidden]{display:none}
.hp-st{font-size:11.5px;font-weight:800;color:#6b7a70;margin:8px 2px 0}
.hp-sec{padding:22px 0 4px}
.hp-h2{font-size:16px;font-weight:900;color:var(--g900);margin:0 0 12px;display:flex;align-items:center;gap:10px}
.hp-h2:after{content:"";flex:1;height:1px;background:var(--line)}
.hp-h2 a{font-size:11.5px;font-weight:800;color:var(--g700);text-decoration:none;white-space:nowrap}
.hm{display:grid;grid-template-columns:1fr 1fr;gap:9px}
.hm a{position:relative;border-radius:14px;overflow:hidden;display:block;background:var(--g900);text-decoration:none}
.hm img{width:100%;height:100%;object-fit:cover;display:block}
.hm .big{grid-column:1 / -1;height:170px}
.hm .sm{height:116px}
.hm b{position:absolute;inset:auto 0 0 0;padding:9px 11px 11px;font-size:12.5px;font-weight:900;color:#fff;background:linear-gradient(180deg,transparent,rgba(6,26,19,.9))}
.steps{position:relative;padding-inline-start:34px;margin:0}
.steps:before{content:"";position:absolute;inset-inline-start:13px;top:6px;bottom:6px;width:2px;background:linear-gradient(var(--gold),rgba(200,162,74,.12))}
.step{position:relative;margin:0 0 14px}
.step i{position:absolute;inset-inline-start:-34px;top:0;width:28px;height:28px;border-radius:50%;background:#fff;border:1.5px solid var(--gold);color:var(--g900);font-style:normal;font-weight:900;font-size:13px;display:grid;place-items:center}
.step b{display:block;font-size:14.5px;color:var(--g900);font-weight:900;margin-bottom:2px}
.step span{font-size:12.5px;color:#5a6b5f;line-height:1.8}
.chips{display:flex;gap:8px;overflow-x:auto;padding:0 0 4px;scrollbar-width:none}
.chips::-webkit-scrollbar{display:none}
.chips a{flex:0 0 auto;font-size:12.5px;font-weight:800;color:var(--g900);background:#fff;border:1px solid var(--line);border-radius:999px;padding:8px 14px;text-decoration:none;white-space:nowrap}
.rows{display:grid;gap:9px}
.row{display:flex;align-items:center;gap:12px;background:#fff;border:1px solid var(--line);border-radius:14px;padding:9px 11px;text-decoration:none}
.row img{width:50px;height:50px;border-radius:10px;object-fit:cover;flex:0 0 auto}
.row b{display:block;font-size:14px;color:var(--g900);font-weight:900}
.row span{font-size:11.5px;color:#5a6b5f;line-height:1.7}
@keyframes hpz{from{transform:scale(1.08)}to{transform:scale(1)}}
@media(prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}}
</style>
"""

BODY = """
<div class="hp">

<section class="hp-hero">
  <img src="images/diseases/disease-guide-8-p03-2.jpg" alt="">
  <div class="scrim"></div>
  <div class="in">
    
    <h1>شخّص نباتك من صورة،<br>قبل ما <em>تشتري</em> أي مبيد.</h1>
    <p class="hp-sub">صوّر الورقة المصابة، أو ابحث باسم المحصول — والموقع يوريك الأعراض والاحتمالات والمستحضرات المسجّلة بجرعاتها وفترة الأمان.</p>
    <div class="hp-search">
      <input id="hp-q" type="search" inputmode="search" autocomplete="off" spellcheck="false" placeholder="اسم محصول أو مرض أو حشرة" aria-label="بحث في المكتبة">
      <a id="hp-go" href="library.html">ابحث</a>
    </div>
    <div class="hp-box" id="hp-box" hidden>
      <div id="hp-res"></div>
      <p class="hp-st" id="hp-st">اكتب حرفين على الأقل — عربي أو إنجليزي.</p>
    </div>
  </div>
</section>

<div class="hp-wrap">

  <section class="hp-sec">
    <h2 class="hp-h2">شوف العَرَض في صورة <a href="diseases-index.html">فهرس الأمراض</a></h2>
    <div class="hm">
      <a class="big" href="diseases-index.html"><img src="images/pests/cpb.jpg" alt=""><b>خنفساء البطاطس</b></a>
      <a class="sm" href="disease-maize-maize-stem-borers.html"><img src="images/pests/cornborer.jpg" alt=""><b>ثاقبات الذرة</b></a>
      <a class="sm" href="disease-datepalm-palm-dust-mite.html"><img src="images/pests/dustmite.jpg" alt=""><b>أكاروس غبار النخيل</b></a>
      <a class="sm" href="diseases-index.html"><img src="images/pests/beanweevil.jpg" alt=""><b>سوسة الفاصوليا</b></a>
      <a class="sm" href="disease-citrus-slow-decline-nematode.html"><img src="images/pests/citrus-slow-decline-nematode.jpg" alt=""><b>نيماتودا التدهور البطئ</b></a>
    </div>
  </section>

  <section class="hp-sec">
    <h2 class="hp-h2">إزاي بيشتغل</h2>
    <div class="steps">
      <div class="step"><i>١</i><b>صوّر العَرَض</b><span>ورقة أو ثمرة أو ساق — في نور طبيعي.</span></div>
      <div class="step"><i>٢</i><b>جاوب ٣ أسئلة</b><span>المحصول، ومكان الإصابة، وشكل البقعة.</span></div>
      <div class="step"><i>٣</i><b>اقرأ النتيجة</b><span>الاحتمالات + المستحضرات الموصى بها وفترة الأمان.</span></div>
    </div>
  </section>

  <section class="hp-sec">
    <h2 class="hp-h2">الأمراض الأكثر بحثًا <a href="diseases-index.html">الكل</a></h2>
    <div class="chips">
      <a href="diseases-index.html">البياض الدقيقي</a><a href="diseases-index.html">اللفحة المتأخرة</a>
      <a href="diseases-index.html">الذبول</a><a href="diseases-index.html">أعفان الجذور</a>
    </div>
  </section>

  <section class="hp-sec">
    <h2 class="hp-h2">ابدأ من محصولك <a href="crops.html">كل المحاصيل</a></h2>
    <div class="rows">
      <a class="row" href="crops.html"><img src="images/pests/cpb.jpg" alt=""><div><b>البطاطس</b><span>الآفات والأمراض وبرنامج الرش</span></div></a>
      <a class="row" href="crops.html"><img src="images/pests/cornborer.jpg" alt=""><div><b>الذرة</b><span>دودة الحشد وثاقبات الساق</span></div></a>
      <a class="row" href="crops.html"><img src="images/pests/citrus-slow-decline-nematode.jpg" alt=""><div><b>الموالح</b><span>النيماتودا وأمراض الجذور</span></div></a>
    </div>
  </section>

</div>
</div>
"""

MENU_JS = """
<script src="js/agro-search.js?v=351"></script>
<script>
(function(){
  var q=document.getElementById('hp-q'), box=document.getElementById('hp-box'),
      res=document.getElementById('hp-res'), st=document.getElementById('hp-st'), go=document.getElementById('hp-go');
  if(window.AgroSearch && q){
    try{ AgroSearch.bindSearch({input:q,status:st,results:res,box:box,hint:'اكتب حرفين على الأقل — عربي أو إنجليزي.',prefill:''}); }catch(e){}
  }
  function submit(e){
    var v=(q&&q.value||'').trim();
    if(!v){ if(e) e.preventDefault(); if(q) q.focus(); return; }
    if(go) go.href='library.html?q='+encodeURIComponent(v);
    if(e) e.preventDefault();
    location.href=go.href;
  }
  if(go) go.addEventListener('click',submit);
  if(q) q.addEventListener('keydown',function(e){ if(e.key==='Enter') submit(e); });
})();
</script>
<script>
(function(){
  var q=document.querySelector('.nav-quick'); if(!q) return;
  var links=[].slice.call(q.querySelectorAll('a'));
  function pick(keys){ return links.filter(function(a){ return keys.some(function(k){ return a.getAttribute('href').indexOf(k)===0; }) }); }
  var GROUPS=[
    ['النهاردة والشغل اليومي',['today','myfarm','reports','rotation']],
    ['مكافحة ومعرفة',['enemies','weeds','banned']],
    ['تعلّم ومراجعة',['quiz','audio','videos','sources']],
    ['عن الشركة والمهندس',['about']]
  ];
  var used=[];
  var html='<div class="agm" id="ag-menu" role="dialog" aria-modal="true" aria-label="القائمة"><div class="agm-scrim" data-close></div><div class="agm-panel"><div class="agm-head"><b>القائمة</b><button class="agm-x" type="button" data-close aria-label="إغلاق"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"><path d="M6 6l12 12M18 6L6 18"/></svg></button></div>';
  GROUPS.forEach(function(g){
    var items=pick(g[1]); if(!items.length) return;
    used=used.concat(items.map(function(a){return a.getAttribute('href')}));
    html+='<div class="agm-grp"><span>'+g[0]+'</span><div class="agm-grid">';
    items.forEach(function(a){ html+='<a href="'+a.getAttribute('href')+'">'+a.textContent+'</a>'; });
    html+='</div></div>';
  });
  var rest=links.filter(function(a){ return used.indexOf(a.getAttribute('href'))<0; });
  if(rest.length){
    html+='<div class="agm-grp"><span>أدوات تانية</span><div class="agm-grid">';
    rest.forEach(function(a){ html+='<a href="'+a.getAttribute('href')+'">'+a.textContent+'</a>'; });
    html+='</div></div>';
  }
  html+='</div></div>';
  var wrap=document.createElement('div'); wrap.innerHTML=html; document.body.appendChild(wrap.firstChild);
  var menu=document.getElementById('ag-menu'), btn=document.getElementById('ag-nav-toggle');
  function setOpen(on){ document.body.classList.toggle('agm-open',on); if(btn) btn.setAttribute('aria-expanded',on?'true':'false'); }
  if(btn) btn.addEventListener('click',function(e){ e.stopPropagation(); setOpen(!document.body.classList.contains('agm-open')); });
  menu.addEventListener('click',function(e){ if(e.target.closest('[data-close]')) setOpen(false); });
  document.addEventListener('click',function(e){ if(!document.body.classList.contains('agm-open')) return; if(e.target.closest('.agm-panel')||e.target.closest('#ag-nav-toggle')) return; setOpen(false); });
  document.addEventListener('keydown',function(e){ if(e.key==='Escape') setOpen(false); });
  if(location.hash==='#menu') setTimeout(function(){ setOpen(true); },150);
})();
</script>
"""

# strip old body-level style/script blocks from the previous patch
old_css = re.compile(r'<style id="agm-css">.*?</style>', re.S)
old_js = re.compile(r'<script>\s*\(function\(\)\{\s*var q=document\.querySelector\(\'\.nav-quick\'\).*?</script>', re.S)
head = old_css.sub('', head)
tail = old_js.sub('', tail)

out = head + '<body>\n' + CSS + header + BODY + tail + MENU_JS
io.open(P, 'w', encoding='utf-8').write(out)
print('written', len(out))
