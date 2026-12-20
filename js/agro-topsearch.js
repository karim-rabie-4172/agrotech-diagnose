/* شريط بحث موحّد: زجاج شفاف + ثابت أعلى الصفحة، في كل صفحات الموقع */
(function(){
  if(window.__agroTopSearch) return; window.__agroTopSearch=1;
  function ready(fn){ if(document.readyState!=='loading') fn(); else document.addEventListener('DOMContentLoaded',fn); }
  var CSS=''
   +'.ats-wrap{position:sticky;top:0;z-index:60;padding:8px 12px 10px;margin:0 0 4px;transition:background .2s,box-shadow .2s}'
   +'.ats-wrap.stuck{background:rgba(9,38,27,.92);-webkit-backdrop-filter:blur(10px);backdrop-filter:blur(10px);box-shadow:0 8px 22px -16px rgba(0,0,0,.8)}'
   +'.ats-card{position:relative;max-width:760px;margin:0 auto;border-radius:14px;background:rgba(11,46,34,.86);-webkit-backdrop-filter:blur(8px) saturate(120%);backdrop-filter:blur(8px) saturate(120%);border:1px solid rgba(255,255,255,.32);box-shadow:0 8px 20px -16px rgba(0,0,0,.55);padding:7px 9px 6px}'
   +'.ats-wrap.stuck .ats-card{background:rgba(11,46,34,.94)}'
   +'.ats-lbl{margin:0 2px 4px;font-size:11px;font-weight:800;color:rgba(255,255,255,.82)}'
   +'.ats-f{display:flex;align-items:center;gap:5px;background:rgba(255,255,255,.12);border:1px solid rgba(255,255,255,.28);border-radius:12px;padding:2px 8px 2px 4px}'
   +'.ats-ic{flex:0 0 auto;color:#e3c469;font-size:15px;line-height:1;display:inline-flex}'
   +'.ats-f input{flex:1;min-width:0;border:0;outline:0;background:transparent !important;box-shadow:none !important;font-family:inherit;font-size:14.5px;padding:8px 4px;color:#fff}'
   +'.ats-f input::placeholder{color:rgba(255,255,255,.7);opacity:1}'
   +'.ats-f input::-webkit-search-cancel-button{display:none}'
   +'.ats-x{flex:0 0 auto;width:22px;height:22px;border-radius:50%;border:1px solid rgba(255,255,255,.35);background:rgba(255,255,255,.16);color:#fff;font-size:13px;line-height:1;cursor:pointer;display:none;align-items:center;justify-content:center;font-family:inherit}'
   +'.ats-x.on{display:inline-flex}'
   +'.ats-go{flex:0 0 auto;background:#c9a227;color:#1b1405;font-weight:900;font-size:12.5px;padding:8px 13px;border-radius:9px;text-decoration:none;display:inline-flex;align-items:center}'
   +'.ats-box{max-width:760px;margin:6px auto 0;background:rgba(20,60,44,.94);-webkit-backdrop-filter:blur(10px);backdrop-filter:blur(10px);border:1px solid rgba(255,255,255,.22);border-radius:12px;padding:6px 4px;max-height:60vh;overflow:auto}'
   +'.ats-box[hidden]{display:none}'
   +'.ats-box a,.ats-box b,.ats-box strong{color:#fff}'
   +'.ats-box *{color:#fff}'
   +'.ats-wrap:focus-within .ats-card{border-color:rgba(122,232,175,.9);box-shadow:0 0 0 2px rgba(70,200,140,.2)}'
   +'@media(max-width:420px){.ats-lbl{font-size:10.5px}.ats-f input{font-size:14px}}';
  function inject(){
    if(document.querySelector('.ats-wrap')) return;
    // لو الصفحة فيها شريط بحث خاص بيها، منعملش تكرار
    if(document.querySelector('.hp-searchwrap, .cc-topwrap')) return;
    var host=document.querySelector('.aghero')||document.querySelector('.ph-hero')||document.querySelector('.page-hero')||document.querySelector('header')||document.querySelector('.topbar')||document.querySelector('main')||document.body;
    var style=document.createElement('style'); style.textContent=CSS; document.head.appendChild(style);
    var wrap=document.createElement('div'); wrap.className='ats-wrap';
    wrap.innerHTML='<div class="ats-card"><p class="ats-lbl">دوّر في مكتبة أجروتك</p><div class="ats-f">'
      +'<span class="ats-ic" aria-hidden="true">⌕</span>'
      +'<input id="ats-q" type="search" inputmode="search" autocomplete="off" spellcheck="false" placeholder="اسم محصول أو مرض أو حشرة" aria-label="بحث في المكتبة">'
      +'<button type="button" class="ats-x" id="ats-x" aria-label="مسح">×</button>'
      +'<a class="ats-go" id="ats-go" href="library.html">ابحث</a></div></div>'
      +'<div class="ats-box" id="ats-box" hidden><div id="ats-res"></div><p class="ats-st" id="ats-st" style="margin:6px 8px;font-size:12px">اكتب حرفين على الأقل — عربي أو إنجليزي.</p></div>';
    if(host.parentNode) host.parentNode.insertBefore(wrap,host.nextSibling); else document.body.insertBefore(wrap,document.body.firstChild);
    var q=document.getElementById('ats-q'), box=document.getElementById('ats-box'), res=document.getElementById('ats-res'),
        st=document.getElementById('ats-st'), go=document.getElementById('ats-go'), clr=document.getElementById('ats-x');
    function sync(){ if(clr) clr.className='ats-x'+(q.value.trim()?' on':''); }
    q.addEventListener('input',sync); sync();
    clr.addEventListener('click',function(){ q.value=''; box.hidden=true; sync(); q.focus(); });
    var TARGET=window.ATS_TARGET||'library.html?q=';
    function submit(e){ var v=(q.value||'').trim(); if(!v){ if(e)e.preventDefault(); q.focus(); return; } go.href=TARGET+encodeURIComponent(v); if(e)e.preventDefault(); location.href=go.href; }
    go.addEventListener('click',submit);
    q.addEventListener('keydown',function(e){ if(e.key==='Enter') submit(e); });
    if(window.AgroSearch){ try{ window.AgroSearch.bindSearch({input:q,status:st,results:res,box:box,hint:'اكتب حرفين على الأقل — عربي أو إنجليزي.',prefill:''}); }catch(e){} }
    if('IntersectionObserver' in window){
      var io=new IntersectionObserver(function(es){ wrap.classList.toggle('stuck', es[0].intersectionRatio<1); },{threshold:[1]});
      io.observe(wrap);
    }
  }
  ready(inject);
})();

/* ===== إحصاءات Google (GA4) — مجانية بدون إعلانات: بتعدّ الزوار والزيارات ===== */
(function(){
  if(window.__agroGA) return; window.__agroGA=1;
  var s=document.createElement('script');
  s.async=true; s.src='https://www.googletagmanager.com/gtag/js?id=G-J0T9DHT8CJ';
  document.head.appendChild(s);
  window.dataLayer=window.dataLayer||[];
  window.gtag=function(){window.dataLayer.push(arguments);};
  gtag('js', new Date());
  gtag('config','G-J0T9DHT8CJ');
})();
