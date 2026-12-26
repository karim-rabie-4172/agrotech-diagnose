/* شريط بحث موحّد: زجاج شفاف + ثابت تحت الهيدر، في كل صفحات الموقع
   - لو الصفحة عندها شريط بحث في الهيرو (زي صفحة المحاصيل) بنثبّت هو نفسه
   - لو مفيش، بنعمل شريط بحث موحّد بعد الهيدر */
(function(){
  if(window.__agroTopSearch) return; window.__agroTopSearch=1;

  function ready(fn){ if(document.readyState!=='loading') fn(); else document.addEventListener('DOMContentLoaded',fn); }

  var CSS=''
   +'.ats-wrap{position:relative;z-index:880;padding:6px 12px 8px;margin:0 0 2px;transition:background .2s,box-shadow .2s}'
   +'.ats-wrap.fixed{position:fixed!important;inset-inline:0!important;top:var(--ats-top,0px)!important;margin:0!important;z-index:880!important;background:rgba(6,22,16,.90)!important;-webkit-backdrop-filter:blur(14px) saturate(1.1)!important;backdrop-filter:blur(14px) saturate(1.1)!important;border-bottom:1px solid rgba(255,255,255,.14)!important;box-shadow:0 10px 24px -20px rgba(0,0,0,.7)}'
   +'.ats-ph{display:none}'
   +'.ats-card{position:relative;display:block!important;max-width:760px;margin:0 auto;border-radius:14px;background:rgba(255,255,255,.12)!important;-webkit-backdrop-filter:blur(10px) saturate(1.15);backdrop-filter:blur(10px) saturate(1.15);border:1px solid rgba(255,255,255,.42)!important;box-shadow:0 6px 18px -14px rgba(0,0,0,.7)!important;padding:6px 9px 6px}'
   +'.ats-wrap{background:rgba(6,22,16,.62)!important;-webkit-backdrop-filter:blur(14px) saturate(1.15)!important;backdrop-filter:blur(14px) saturate(1.15)!important;border-bottom:1px solid rgba(255,255,255,.18)!important;box-shadow:0 10px 22px -18px rgba(0,0,0,.8)!important}'
   +'.ats-f{background:rgba(255,255,255,.18)!important;border:1px solid rgba(255,255,255,.45)!important}'
   +'.ats-wrap .ats-card .ats-go,.ats-wrap .ats-go{background:#E8912A!important;background-image:none!important;border:1px solid rgba(255,255,255,.35)!important;border-radius:9px!important;box-shadow:0 4px 12px -6px rgba(0,0,0,.5)!important;color:#20160a!important;-webkit-text-fill-color:#20160a!important;font-weight:900!important}'
   +'.ats-wrap.fixed .ats-card{background:rgba(255,255,255,.06)!important;border-color:rgba(255,255,255,.22)!important}'
   +'.ats-lbl{display:block!important;margin:0 2px 4px!important;padding:0!important;background:none!important;border:0!important;font-size:11px!important;font-weight:800!important;line-height:1.4!important;color:rgba(255,255,255,.85)!important}'
   +'.ats-f{display:flex;align-items:center;gap:5px;background:rgba(255,255,255,.12);border:1px solid rgba(255,255,255,.28);border-radius:12px;padding:2px 8px 2px 4px}'
   +'.ats-ic{flex:0 0 auto;color:#e3c469;font-size:15px;line-height:1;display:inline-flex}'
   +'.ats-f input{flex:1;min-width:0;border:0;outline:0;background:transparent !important;box-shadow:none !important;font-family:inherit;font-size:14.5px;padding:8px 4px;color:#fff}'
   +'.ats-f input::placeholder{color:rgba(255,255,255,.75);opacity:1}'
   +'.ats-f input::-webkit-search-cancel-button{display:none}'
   +'.ats-x{flex:0 0 auto;width:22px;height:22px;border-radius:50%;border:1px solid rgba(255,255,255,.35);background:rgba(255,255,255,.16);color:#fff;font-size:13px;line-height:1;cursor:pointer;display:none;align-items:center;justify-content:center;font-family:inherit}'
   +'.ats-x.on{display:inline-flex}'
   +'.ats-go{flex:0 0 auto;background:#c9a227;color:#1b1405;font-weight:900;font-size:12.5px;padding:8px 13px;border-radius:9px;text-decoration:none;display:inline-flex;align-items:center}'
   +'.ats-box{max-width:760px;margin:6px auto 0;background:rgba(20,60,44,.94);-webkit-backdrop-filter:blur(10px);backdrop-filter:blur(10px);border:1px solid rgba(255,255,255,.22);border-radius:12px;padding:6px 4px;max-height:60vh;overflow:auto}'
   +'.ats-box[hidden]{display:none}'
   +'.ats-box a,.ats-box b,.ats-box strong,.ats-box *{color:#fff}'
   +'.ats-wrap:focus-within .ats-card{border-color:rgba(122,232,175,.9);box-shadow:0 0 0 2px rgba(70,200,140,.2)}'
   +'.ats-wrap{display:flex!important;align-items:center!important;gap:8px!important}'
   +'.ats-card{flex:1 1 auto!important;min-width:0!important}'
   +'.ats-back{position:absolute!important;right:6px!important;left:auto!important;top:50%!important;transform:translateY(-50%)!important;order:0!important;width:36px!important;height:36px!important;min-width:36px!important;display:inline-flex!important;align-items:center!important;justify-content:center!important;border-radius:12px!important;background:rgba(255,255,255,.16)!important;border:1px solid rgba(255,255,255,.42)!important;color:#fff!important;text-decoration:none!important;box-shadow:0 6px 16px -12px rgba(0,0,0,.7)!important;margin:0!important;padding:0!important}'
   +'.ats-wrap{position:relative!important}'
   +'.ats-wrap:has(.hg-back) .ats-card{margin-right:46px!important;margin-left:auto!important}'
   +'.ats-back svg{width:16px!important;height:16px!important;stroke:#fff!important;fill:none!important}'
   +'@media(max-width:560px){.ats-wrap{padding:3px 8px 5px}.ats-lbl{display:none!important}.ats-card{padding:3px 6px;border-radius:12px}.ats-f{padding:1px 6px 1px 2px;border-radius:10px}.ats-f input{font-size:14px;padding:7px 3px}.ats-go{font-size:12px;padding:6px 11px;border-radius:8px}.ats-ic{font-size:14px}}';

  var hd=null;
  function topOffset(gap){
    gap=gap||0;
    if(!hd) return gap;
    var b=hd.getBoundingClientRect().bottom;
    var sb=document.getElementById('fx-secbar');
    var extra=0;
    if(sb && window.innerWidth<=1120 && getComputedStyle(sb).display!=='none') extra=sb.offsetHeight||0;
    return b>0?Math.round(b+extra):gap;
  }

  /* تثبيت عنصر موجود (شريط بحث الصفحة نفسه) */
  function stickExisting(el){
    var ph=document.createElement('div'); ph.className='ats-ph';
    el.parentNode.insertBefore(ph,el);
    var base=el.getAttribute('style')||'';
    function placeBack(){var wrap=el.parentNode;if(!wrap)return;var bk=document.querySelector('.hg-back');if(!bk)return;if(wrap.contains(bk)&&!bk.parentNode.isSameNode(wrap)){wrap.insertBefore(bk,wrap.firstChild);}wrap.classList.toggle('has-back',wrap.contains(bk));}
    [0,250,700,1400,2400,3800].forEach(function(t){setTimeout(placeBack,t)});
    var fixed=false;
    function run(){placeBack();
      var top=topOffset(0);
      document.documentElement.style.setProperty('--ats-top',top+'px');
      var nat=fixed?ph.getBoundingClientRect().top:el.getBoundingClientRect().top;
      if(!fixed && nat<top){
        ph.style.height=el.offsetHeight+'px'; ph.style.display='block';
        el.setAttribute('data-ats','1');
        el.style.cssText=base+';position:fixed!important;top:'+top+'px!important;left:0!important;right:0!important;width:auto!important;max-width:none!important;margin:0!important;padding:6px 12px!important;border-radius:0!important;border:0!important;border-bottom:1px solid rgba(255,255,255,.14)!important;background:rgba(6,22,16,.90)!important;-webkit-backdrop-filter:blur(14px) saturate(1.1)!important;backdrop-filter:blur(14px) saturate(1.1)!important;z-index:880!important;box-shadow:0 10px 24px -20px rgba(0,0,0,.7)!important';
        fixed=true;
      } else if(fixed && nat>=top){
        el.style.cssText=base; ph.style.display='none'; ph.style.height='0px';
        fixed=false;
      } else if(fixed){
        el.style.top=top+'px';
      }
    }
    var tick=false;
    function onScroll(){ if(!tick){ tick=true; (window.requestAnimationFrame||function(f){setTimeout(f,16)})(function(){tick=false;run();}); } }
    window.addEventListener('scroll',onScroll,{passive:true});
    window.addEventListener('resize',onScroll);
    window.addEventListener('load',run);
    setTimeout(run,60);
  }

  function inject(){
    if(document.querySelector('.ats-wrap')) return;
    hd=document.querySelector('header.hg');

    /* لو الصفحة فيها شريط بحث في الهيرو، نثبّته هو بدل ما نكرّر */
    var existing=document.querySelector('.cp-search, .hp-searchwrap, .cc-topwrap');
    if(existing){ stickExisting(existing); return; }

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

    /* شريط البحث تحت الهيدر على طول (مش جوه الهيرو) */
    var heroEl=null, inHero=false;
    if(hd){ var anchorEl=hd.closest('.shell-top')||hd;
      if(anchorEl&&anchorEl.parentNode){ anchorEl.parentNode.insertBefore(wrap,anchorEl.nextSibling); } }
    /* زر الرجوع على يمين شريط البحث */
    var bk=document.querySelector('.hg-back');
    if(bk){ bk.classList.add('ats-back'); wrap.insertBefore(bk,wrap.firstChild); }

    var ph=document.createElement('div'); ph.className='ats-ph';
    if(wrap.parentNode) wrap.parentNode.insertBefore(ph,wrap);
    function hoist(){
      var chips=document.querySelector('.pro-chips');
      if(!chips||!wrap.parentNode||chips.parentNode!==wrap.parentNode) return;
      var pos=chips.compareDocumentPosition(wrap);
      if(pos & Node.DOCUMENT_POSITION_FOLLOWING){ wrap.parentNode.insertBefore(wrap,chips); wrap.parentNode.insertBefore(ph,chips); }
    }
    setTimeout(hoist,400); setTimeout(hoist,900); setTimeout(hoist,1600);

    var fixed=false;
    function run(){
      if(inHero){ ph.style.display='none'; ph.style.height='0px'; wrap.classList.remove('fixed'); return; }
      var top=topOffset();
      document.documentElement.style.setProperty('--ats-top',top+'px');
      var nat=fixed?ph.getBoundingClientRect().top:wrap.getBoundingClientRect().top;
      if(!fixed && nat<top){
        ph.style.height=(wrap.offsetHeight||52)+'px'; ph.style.display='block';
        wrap.classList.add('fixed'); fixed=true;
      } else if(fixed && nat>=top){
        wrap.classList.remove('fixed'); ph.style.display='none'; ph.style.height='0px'; fixed=false;
      }
    }
    var tick=false;
    function onScroll(){ if(!tick){ tick=true; (window.requestAnimationFrame||function(f){setTimeout(f,16)})(function(){tick=false;run();}); } }
    window.addEventListener('scroll',onScroll,{passive:true});
    window.addEventListener('resize',onScroll);
    window.addEventListener('load',run);
    setTimeout(run,60);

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
  }

  ready(inject);
})();

/* ===== إحصاءات Google (GA4) — مجانية بدون إعلانات: بتعدّ الزوار والزيارات ===== */
(function(){
  window.dataLayer=window.dataLayer||[];
  window.gtag=window.gtag||function(){window.dataLayer.push(arguments);};
  function L(){ if(window.__agroGA) return; window.__agroGA=1;
    var s=document.createElement('script');
    s.async=true; s.src='https://www.googletagmanager.com/gtag/js?id=G-J0T9DHT8CJ';
    document.head.appendChild(s);
    gtag('js', new Date());
    gtag('config', 'G-J0T9DHT8CJ');
  }
  ['scroll','pointerdown','keydown','touchstart'].forEach(function(e){window.addEventListener(e,L,{once:true,passive:true});});
  setTimeout(L,4000);
})();
