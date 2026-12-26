/* js/pwa-install.js */
/* زر «ثبّت التطبيق» + كارت تعليمات لكل الحالات: أندرويد، iOS (كل المتصفحات)، ومتصفحات جوّا التطبيقات */
(function(){
  var KEY='agrotech-install-dismissed-v2';
  var deferred=null, card=null, btn=null, mode_=null, back=null;
  var qs=location.search||'';
  var preview=qs.indexOf('pwa-preview')>-1;
  var ua=navigator.userAgent||'';
  function standalone(){ return (window.matchMedia&&window.matchMedia('(display-mode: standalone)').matches)||window.navigator.standalone===true; }
  function ios(){ return /iphone|ipad|ipod/i.test(ua) || (navigator.platform==='MacIntel' && navigator.maxTouchPoints>1); }
  function inapp(){ return /(WhatsApp|FBAN|FBAV|FB_IAB|Instagram|Line\/|Twitter|Snapchat|MicroMessenger|GSA\/|Pinterest)/i.test(ua); }
  function dismissed(){ if(ios()||inapp()) return false; try{ return localStorage.getItem(KEY)==='1'; }catch(e){ return false; } }
  function css(){
    if(document.getElementById('pwa-css')) return;
    var st=document.createElement('style'); st.id='pwa-css';
    st.textContent='#pwa-card{position:fixed;inset-inline:12px;bottom:78px;z-index:70;background:linear-gradient(150deg,#0b2e22,#123f2f);color:#f2ecdc;border:1px solid rgba(230,205,141,.45);border-radius:18px;padding:14px 16px;box-shadow:0 14px 34px rgba(0,0,0,.28);font-family:inherit;display:none}'
    +'#pwa-card.on{display:block}'
+'#pwa-back{position:fixed;inset:0;background:rgba(6,20,15,.58);z-index:69;display:none}'
+'#pwa-back.on{display:block}'
+'#pwa-card.modal{inset:auto;left:50%;top:50%;transform:translate(-50%,-50%);width:min(92vw,360px);max-height:84vh;overflow:auto;bottom:auto;padding-bottom:calc(14px + env(safe-area-inset-bottom))}'

    +'#pwa-card .pwa-h{display:flex;align-items:center;gap:10px;margin-bottom:6px}'
    +'#pwa-card .pwa-h img{width:34px;height:34px;border-radius:9px;flex:0 0 auto}'
    +'#pwa-card b{font-size:16px;font-weight:900;color:#e6cd8d}'
    +'#pwa-card p{margin:0 0 10px;font-size:13.5px;line-height:1.85;color:#dfe8e1}'
    +'#pwa-card .pwa-row{display:flex;gap:8px;align-items:center}'
    +'#pwa-card button{font-family:inherit;font-weight:800;font-size:14px;border-radius:999px;padding:9px 18px;border:0;cursor:pointer}'
    +'#pwa-card .pwa-go{background:#e6cd8d;color:#0b2e22}'
    +'#pwa-card .pwa-no{background:transparent;color:#cfe0d6;border:1px solid rgba(230,205,141,.35)}'
    +'#pwa-card .pwa-x{position:absolute;inset-inline-end:10px;top:8px;background:transparent;color:#9fb3a7;font-size:20px;padding:4px 8px;line-height:1}'
    +'#pwa-card p.pwa-ios{margin:0 0 10px}'
    +'#pwa-card .pwa-lead{display:block;font-size:13px;color:#cfe0d6;margin-bottom:8px}'
    +'#pwa-card .pwa-steps{display:flex;align-items:stretch;gap:6px}'
    +'#pwa-card .pwa-step{flex:1;display:flex;align-items:center;gap:8px;background:rgba(255,255,255,.06);border:1px solid rgba(230,205,141,.22);border-radius:12px;padding:8px}'
    +'#pwa-card .pwa-ico{width:34px;height:34px;flex:0 0 auto;border-radius:9px;background:#e6cd8d;display:grid;place-items:center}'
    +'#pwa-card .pwa-ico svg{width:20px;height:20px}'
    +'#pwa-card .pwa-n{color:#e6cd8d;font-size:13px;font-weight:900;flex:0 0 auto}'
    +'#pwa-card .pwa-t{font-size:11.5px;line-height:1.6;color:#f2ecdc;font-weight:700}'
    +'#pwa-card .pwa-t em{font-style:normal;font-weight:600;color:#b9cbbf;font-size:10.5px}'
    +'#pwa-card .pwa-arrow{color:#e6cd8d;font-size:15px;align-self:center;flex:0 0 auto}'
    +'.inst-block{max-width:760px;margin:26px auto 10px;padding:0 16px}'
+'#inst-block .inst-in{display:flex;align-items:center;gap:12px;background:linear-gradient(150deg,#0b2e22,#123f2f);color:#f2ecdc;border:1px solid rgba(230,205,141,.4);border-radius:18px;padding:14px 16px;box-shadow:0 12px 28px -22px rgba(11,46,34,.9)}'
+'#inst-block .inst-in img{width:40px;height:40px;border-radius:10px;flex:0 0 auto}'
+'#inst-block .inst-t{flex:1;min-width:0}'
+'#inst-block .inst-t b{display:block;font-size:15.5px;font-weight:900;color:#e6cd8d;margin-bottom:3px}'
+'#inst-block .inst-t span{display:block;font-size:12.5px;line-height:1.7;color:#dfe8e1}'
+'#inst-block button{font-family:inherit;font-weight:900;font-size:13.5px;border-radius:999px;padding:10px 18px;border:0;background:#e6cd8d;color:#0b2e22;cursor:pointer;flex:0 0 auto}'
+'.foot-install{display:inline-flex;align-items:center;gap:6px;padding:6px 14px;border-radius:999px;background:rgba(230,205,141,.14);border:1px solid rgba(230,205,141,.38);color:#f2ecdc !important;font-weight:800;font-size:13px;text-decoration:none}'
    +'.foot-install:hover{background:rgba(230,205,141,.26)}';
    document.head.appendChild(st);
  }
  var ICO_SHARE='<svg viewBox="0 0 24 24" fill="none" stroke="#0b2e22" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="M12 15V3"/><path d="M8 7l4-4 4 4"/><path d="M5 13v6a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2v-6"/></svg>';
  var ICO_ADD='<svg viewBox="0 0 24 24" fill="none" stroke="#0b2e22" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><rect x="4" y="4" width="16" height="16" rx="4"/><path d="M12 8v8M8 12h8"/></svg>';
  function bodyFor(mode){
    if(mode==='ios') return '<span class="pwa-lead">من سفاري على الآيفون، خطوتين وبس:</span>'
      +'<span class="pwa-steps">'
      +'<span class="pwa-step"><span class="pwa-ico">'+ICO_SHARE+'</span><b class="pwa-n">١</b><span class="pwa-t">اضغط زر المشاركة<br><em>في شريط سفاري اللي تحت</em></span></span>'
      +'<span class="pwa-arrow">&#8592;</span>'
      +'<span class="pwa-step"><span class="pwa-ico">'+ICO_ADD+'</span><b class="pwa-n">٢</b><span class="pwa-t">اختار<br><em>«إضافة إلى الشاشة الرئيسية»</em></span></span>'
      +'</span>';
    if(mode==='inapp') return 'إنت فاتح اللينك جوّا تطبيق تاني. <b style="color:#e6cd8d">افتح اللينك في سفاري</b> الأول (من زرار المشاركة فوق)، وبعدين ثبّته من هناك.';
    if(mode==='generic') return 'من قائمة المتصفح اختار <b style="color:#e6cd8d">«تثبيت التطبيق»</b> أو «إضافة إلى الشاشة الرئيسية».';
    return 'خلي اجروتيك جروب على شاشة تليفونك — بيفتح أسرع، ومن غير نت كمان.';
  }
  function applyMode(mode){
    if(mode==='android'){ card.className=''; return; }
    card.className='modal';
    if(!back){ back=document.createElement('div'); back.id='pwa-back'; document.body.appendChild(back);
      back.addEventListener('click',function(){ card.classList.remove('on'); back.classList.remove('on'); }); }
  }
  function build(mode){
    mode_=mode;
    if(card){ var pp=card.querySelector('p'); pp.className=(mode==='ios'?'pwa-ios':''); pp.innerHTML=bodyFor(mode); btn.textContent=(mode==='android'?'ثبّت':'تمام'); applyMode(mode); return card; }
    css();
    card=document.createElement('div');
    card.id='pwa-card'; card.setAttribute('role','dialog'); card.setAttribute('dir','rtl');
    var h=document.createElement('div'); h.className='pwa-h';
    var img=document.createElement('img'); img.src='images/brand/logo-2026.jpg'; img.alt='';
    var b=document.createElement('b'); b.textContent='ثبّت التطبيق';
    h.appendChild(img); h.appendChild(b);
    var p=document.createElement('p'); p.innerHTML=bodyFor(mode); if(mode==='ios') p.className='pwa-ios';
    var row=document.createElement('div'); row.className='pwa-row';
    btn=document.createElement('button'); btn.className='pwa-go'; btn.type='button'; btn.textContent=(mode==='android'?'ثبّت':'تمام');
    var no=document.createElement('button'); no.className='pwa-no'; no.type='button'; no.textContent='مش دلوقتي';
    row.appendChild(btn); row.appendChild(no);
    var x=document.createElement('button'); x.className='pwa-x'; x.type='button'; x.setAttribute('aria-label','إغلاق'); x.innerHTML='&times;';
    card.appendChild(x); card.appendChild(h); card.appendChild(p); card.appendChild(row);
    document.body.appendChild(card);
    applyMode(mode);
    function hide(save){ card.classList.remove('on'); if(back) back.classList.remove('on'); if(save){ try{ localStorage.setItem(KEY,'1'); }catch(e){} } }
    no.addEventListener('click',function(){ hide(true); });
    x.addEventListener('click',function(){ hide(true); });
    btn.addEventListener('click',function(){
      if(mode_==='android' && deferred && deferred.prompt){ var d=deferred; deferred=null; hide(true); d.prompt(); return; }
      hide(true);
    });
    return card;
  }
  function show(mode){
    var c=build(mode); c.classList.add('on');
    if(mode!=='android'){ if(!back){ back=document.createElement('div'); back.id='pwa-back'; back.addEventListener('click',function(){ c.classList.remove('on'); back.classList.remove('on'); }); document.body.appendChild(back); } back.classList.add('on'); }
  }
  function openFromMenu(){
    if(deferred && deferred.prompt) return show('android');
    if(inapp()) return show('inapp');
    if(ios()) return show('ios');
    return show('generic');
  }
  function installBlock(){
    if(document.getElementById('inst-block')) return;
    var foot=document.querySelector('footer');
    if(!foot) return;
    css();
    var wrap=document.createElement('section');
    wrap.id='inst-block'; wrap.setAttribute('dir','rtl');
    var box=document.createElement('div'); box.className='inst-in';
    var img=document.createElement('img'); img.src='images/brand/logo-2026.jpg'; img.alt='';
    var tx=document.createElement('div'); tx.className='inst-t';
    var bb=document.createElement('b'); bb.textContent='ثبّت التطبيق';
    var sp=document.createElement('span');
    sp.textContent=(ios()?'على الآيفون: من سفاري، خطوتين وتلاقي اجروتيك جروب على الشاشة الرئيسية.':'خلي اجروتيك جروب على شاشة تليفونك — بيفتح أسرع، وبيشتغل من غير نت.');
    tx.appendChild(bb); tx.appendChild(sp);
    var bt=document.createElement('button'); bt.type='button'; bt.textContent=(deferred?'ثبّت':'إزاي أثبّت؟');
    bt.addEventListener('click',function(){ openFromMenu(); });
    box.appendChild(img); box.appendChild(tx); box.appendChild(bt);
    wrap.appendChild(box);
    foot.parentNode.insertBefore(wrap, foot);
  }
  function footLink(){
    var foot=document.querySelector('footer .foot')||document.querySelector('footer');
    if(!foot||document.getElementById('pwa-foot')) return;
    css();
    var a=document.createElement('a'); a.id='pwa-foot'; a.className='foot-install'; a.href='#';
    a.innerHTML='<svg viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="#e6cd8d" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M12 15V3"/><path d="M8 7l4-4 4 4"/><path d="M5 13v6a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2v-6"/></svg> ثبّت التطبيق';
    a.addEventListener('click',function(e){ e.preventDefault(); openFromMenu(); });
    foot.appendChild(a);
  }
  window.addEventListener('beforeinstallprompt',function(e){ e.preventDefault(); deferred=e;
    var bt=document.querySelector('#inst-block button'); if(bt) bt.textContent='ثبّت'; });
  window.addEventListener('appinstalled',function(){ if(card) card.classList.remove('on'); deferred=null; });
  window.pwaInstallOpen=openFromMenu;
  window.addEventListener('load',function(){
    footLink(); installBlock();
    var ob=document.getElementById('pwa-open'); if(ob) ob.addEventListener('click',function(e){ e.preventDefault(); openFromMenu(); });
    if(preview){
      if(qs.indexOf('pwa-preview=ios')>-1) show('ios');
      else if(qs.indexOf('pwa-preview=inapp')>-1) show('inapp');
      else if(qs.indexOf('pwa-preview=generic')>-1) show('generic');
      else show('android');
      return;
    }
    if(standalone()||dismissed()) return;
    /* مفيش بوب أب تلقائي: التثبيت بقى بلوك تحت الصفحة قبل الفوتر، وبيفتح بالزرار بس */
  });
})();

;
/* js/share.js */
(function(){
  var WA='https://wa.me/?text=';
  function url(){ return 'https://agrotech-diagnose.pages.dev/'+location.pathname.replace(/^\//,''); }
  function inject(){
    if(document.getElementById('ag-share')) return;
    var a=document.createElement('button');
    a.id='ag-share'; a.type='button';
    a.setAttribute('aria-label','شارك التطبيق على واتساب');
    a.innerHTML='<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="18" cy="5" r="3"/><circle cx="6" cy="12" r="3"/><circle cx="18" cy="19" r="3"/><path d="M8.6 13.5l6.8 4M15.4 6.5l-6.8 4"/></svg><span>شارك</span>';
    a.style.cssText='position:fixed;left:12px;bottom:calc(12px + env(safe-area-inset-bottom,0px));z-index:60;display:flex;align-items:center;gap:6px;background:#0b2e22;color:#fff;border:none;border-radius:999px;padding:9px 13px;font-family:inherit;font-weight:800;font-size:13px;box-shadow:0 6px 18px rgba(11,46,34,.28);cursor:pointer;opacity:1;transition:opacity .18s ease,transform .18s ease';
    /* مساحة تحت الصفحة عشان الزرار ما يقفش على آخر سطر في المحتوى */
    try{ if(!document.getElementById('ag-share-pad')){ var pad=document.createElement('style'); pad.id='ag-share-pad'; pad.textContent='body{padding-bottom:calc(58px + env(safe-area-inset-bottom,0px))}'; document.head.appendChild(pad); } }catch(e){}
    /* يختفي وهو داخل الفوتر أو آخر الصفحة */
    function watch(){
      var foot=document.querySelector('footer');
      if(!foot||!('IntersectionObserver' in window)) return;
      var io=new IntersectionObserver(function(es){
        es.forEach(function(en){
          if(en.isIntersecting){ a.style.opacity='0'; a.style.transform='translateY(8px)'; a.style.pointerEvents='none'; }
          else { a.style.opacity='1'; a.style.transform='none'; a.style.pointerEvents='auto'; }
        });
      },{rootMargin:'0px 0px -10% 0px',threshold:0});
      io.observe(foot);
    }
    a.addEventListener('click',function(){
      var msg='جرّب موقع اجروتيك جروب — أمراض ومبيدات ومعدلات فترة الأمان:\n'+url();
      window.open(WA+encodeURIComponent(msg),'_blank');
    });
    document.body.appendChild(a);
    watch();
  }
  if(document.readyState==='loading') document.addEventListener('DOMContentLoaded',inject); else inject();
})();

;
/* js/splash.js */
(function(){
  var force=false;
  try{ force=/[?&]splash=1/.test(location.search);
       if(!force && localStorage.getItem('ag-entered')==='1') return; }catch(e){}


  var CSS=''
    +'#ag-splash{position:fixed;inset:0;z-index:9999;overflow:hidden;display:flex;align-items:center;justify-content:center;padding:18px;box-sizing:border-box;direction:rtl;text-align:center;font-family:inherit;transition:opacity .3s ease}'
    +'#ag-splash .ag-bg{position:absolute;inset:0;background:#0b2e22 url("images/heroes/splash-mix-2026-900.webp") center/cover no-repeat;filter:brightness(.66) saturate(.92) contrast(1.02)}'
    +'-webkit-mask-image:linear-gradient(180deg,rgba(0,0,0,0),#000 34%);mask-image:linear-gradient(180deg,rgba(0,0,0,0),#000 34%)}'
    +'#ag-splash .ag-veil{position:absolute;inset:0;background:linear-gradient(180deg,rgba(4,24,16,.46),rgba(4,24,16,.40) 38%,rgba(4,24,16,.58) 70%,rgba(4,24,16,.80))}'+'#ag-splash .ag-veil:after{content:"";position:absolute;inset:0;background:radial-gradient(78% 58% at 50% 52%,rgba(3,20,13,.55) 0%,rgba(3,20,13,0) 74%)}'+'#ag-splash .ag-top{position:absolute;inset:0 0 auto 0;height:96px;z-index:2;background:linear-gradient(180deg,rgba(4,26,18,.55),rgba(4,26,18,0))}'
    +'#ag-splash .ag-in{position:relative;z-index:2;width:100%;max-width:390px;display:flex;flex-direction:column;align-items:center;gap:14px}'
    +'#ag-splash .ag-row{width:100%;display:flex;justify-content:center;align-items:center}'
    +'#ag-splash .ag-bism{color:#f4e6b8;font-size:16px;font-weight:800;text-shadow:0 1px 2px rgba(0,0,0,.8),0 3px 10px rgba(0,0,0,.7)}'
    +'#ag-splash .ag-photo{width:min(196px,46vh);height:auto;aspect-ratio:1/1;border-radius:50%;object-fit:cover;display:block;'
    +'border:3px solid rgba(201,162,39,.8);box-shadow:0 12px 30px rgba(0,0,0,.5)}'
    +'#ag-splash .ag-card{width:min(320px,88vw);box-sizing:border-box;margin:0 auto;padding:14px 18px 16px;border-radius:22px;'
    +'background:radial-gradient(120% 100% at 50% 45%,rgba(6,38,26,.58),rgba(6,38,26,.26) 72%,rgba(6,38,26,.08));'
    +'display:flex;flex-direction:column;align-items:center;gap:10px}'
    +'#ag-splash .ag-name{color:#fff;font-weight:900;font-size:25px;line-height:1.25;letter-spacing:0;text-shadow:0 1px 2px rgba(0,0,0,.85),0 3px 12px rgba(0,0,0,.75)}'
    +'#ag-splash .ag-role{color:#f2faf5;font-size:15px;font-weight:800;line-height:1.55;text-shadow:0 1px 2px rgba(0,0,0,.85),0 3px 10px rgba(0,0,0,.7)}'
    +'#ag-splash .ag-tel{color:#fff;font-weight:900;font-size:16px;letter-spacing:.6px;direction:ltr;text-decoration:none;opacity:.95;text-shadow:0 2px 8px rgba(0,0,0,.6)}'
    +'#ag-splash .ag-brand{position:absolute;top:12px;right:12px;z-index:3;display:flex;align-items:center;gap:8px}'
    +'#ag-splash .ag-corner{width:min(58px,15vw);height:auto;border-radius:12px;background:#fff;object-fit:contain;display:block;box-shadow:0 4px 14px rgba(0,0,0,.3)}'
    +'#ag-splash .ag-brand span{color:#f4e6b8;font-weight:900;font-size:min(17px,4.6vw);line-height:1.2;white-space:nowrap;text-shadow:0 1px 2px rgba(0,0,0,.85),0 3px 10px rgba(0,0,0,.7)}'
    +'@media(max-width:360px){#ag-splash .ag-role{font-size:13.5px}#ag-splash .ag-name{font-size:23px}#ag-splash .ag-tel{font-size:15px}}'
    +'@media(max-height:640px){#ag-splash .ag-photo{width:min(148px,36vh)}#ag-splash .ag-in{gap:10px}#ag-splash .ag-brand{top:10px;right:10px}#ag-splash .ag-corner{width:min(48px,13vw)}#ag-splash .ag-brand span{font-size:min(15px,4.2vw)}}'
    +'#ag-splash .ag-btn{background:#c9a227;color:#0b2e22;border:none;border-radius:999px;padding:11px 26px;font-family:inherit;font-weight:900;font-size:15px;cursor:pointer;box-shadow:0 8px 20px rgba(0,0,0,.35)}';

  var el=document.createElement('div');
  el.id='ag-splash';
  el.innerHTML='<div class="ag-bg"></div><div class="ag-veil"></div>'
    +'<div class="ag-brand">'+'<img class="ag-corner" src="images/brand/logo-corner-120.png" alt="اجروتيك جروب" width="58" height="58"><span>اجروتيك جروب</span></div>'
    +'<div class="ag-in">'
    +'<div class="ag-row ag-bism">بسم الله الرحمن الرحيم</div>'
    +'<div class="ag-row"><img class="ag-photo" src="images/brand/kareem-portrait-2026e.webp" alt="م. كريم ربيع" width="196" height="196"></div>'
    +'<div class="ag-card">'
    +'<div class="ag-name">م. كريم ربيع</div>'
    +'<div class="ag-role">مهندس مكافحة آفات</div>'
    +'<a class="ag-tel" href="tel:+201101871185">01101871185</a>'
    +'</div>'
    +'<div class="ag-row"><button id="ag-splash-enter" class="ag-btn" type="button">اضغط للدخول</button></div>'
    +'</div>';

  var done=false;
  function hide(){
    if(done) return; done=true;
    el.style.opacity='0';
    setTimeout(function(){ if(el.parentNode) el.parentNode.removeChild(el); },320);
  }
  function mount(){
    var st=document.createElement('style');
    st.id='ag-splash-css';
    st.textContent=CSS;
    document.head.appendChild(st);
    document.body.appendChild(el);
    var btn=document.getElementById('ag-splash-enter');
    if(btn) btn.addEventListener('click',function(){ try{ localStorage.setItem('ag-entered','1'); }catch(e){} hide(); });
  }
  if(document.body) mount(); else document.addEventListener('DOMContentLoaded',mount);
})();

;
/* js/visits.js */
(function(){
  var KEY='ag-visits-v1';
  function load(){ try{ return JSON.parse(localStorage.getItem(KEY)||'{}'); }catch(e){ return {}; } }
  function save(d){ try{ localStorage.setItem(KEY,JSON.stringify(d)); }catch(e){} }
  var d=load();
  d.total=(d.total||0)+1;
  d.pages=d.pages||{};
  var p=location.pathname.split('/').pop()||'index.html';
  d.pages[p]=(d.pages[p]||0)+1;
  d.last=d.last||[];
  d.last.unshift({p:p,t:Date.now()});
  d.last=d.last.slice(0,20);
  save(d);
})();

;
/* js/bidi.js */
/* shows formulation codes the right way round: SC%18.56 -> 18.56% SC (display only, data untouched) */
(function(){
  var RE=/\b(SC|EC|WG|SL|WP|SP|SG|OD|CS|FS|DP|GR|WS|TB|SE|ME|EW|ZC|ES|SC)%(\d+(?:[.,]\d+)?)/g;
  function fixText(node){
    var v=node.nodeValue;
    if(!v || v.indexOf('%')<0) return;
    var nv=v.replace(RE, function(m,code,num){ return '\u2066'+num+'% '+code+'\u2069'; });
    if(nv!==v) node.nodeValue=nv;
  }
  function walk(root){
    var it=document.createTreeWalker(root, NodeFilter.SHOW_TEXT, null, false), n;
    while((n=it.nextNode())){ if(n.parentNode && !/^(SCRIPT|STYLE|TEXTAREA)$/.test(n.parentNode.nodeName)) fixText(n); }
  }
  function init(){
    walk(document.body);
    if(window.MutationObserver){
      new MutationObserver(function(muts){
        muts.forEach(function(m){
          for(var i=0;i<m.addedNodes.length;i++){
            var nd=m.addedNodes[i];
            if(nd.nodeType===1) walk(nd);
            else if(nd.nodeType===3) fixText(nd);
          }
        });
      }).observe(document.body,{childList:true,subtree:true});
    }
  }
  if(document.readyState==='loading') document.addEventListener('DOMContentLoaded', init);
  else init();
})();

;
/* js/actives-ar.js */
/* adds the approved Arabic name of each active ingredient under the English one */
(function(){
  var MAP=null, missing={};
  function norm(s){ return s.toLowerCase().replace(/[0-9.]+%/g,'').replace(/\s+/g,' ').trim(); }
  function arFor(part){
    var k=norm(part);
    if(MAP && MAP[k] && MAP[k].length) return MAP[k][0];
    return null;
  }
  function render(cell){
    if(!cell || cell.dataset.arDone) return;
    if(cell.closest && cell.closest('.act-en')) return;
    if(cell.classList && cell.classList.contains('act-en')) return;
    var en=cell.textContent.trim();
    if(!en || en.indexOf('%')<0 && !/[A-Za-z]/.test(en)) return;
    var parts=en.split(/\s*\+\s*/), out=[];
    parts.forEach(function(p){
      var a=arFor(p);
      if(a) out.push(a); else { var k=norm(p); if(k) missing[k]=1; }
    });
    if(!out.length) return;
    var span=document.createElement('span');
    span.className='act-ar';
    span.textContent=out.join(' + ');
    var enSpan=document.createElement('span');
    enSpan.className='act-en';
    while(cell.firstChild){ enSpan.appendChild(cell.firstChild); }
    cell.appendChild(span);
    cell.appendChild(enSpan);
    cell.dataset.arDone='1';
  }
  function scan(){
    var sel='td[data-l="المادة الفعالة"], .p-act, .prod-act';
    var list=document.querySelectorAll(sel);
    for(var i=0;i<list.length;i++) render(list[i]);
  }
  function init(){
    fetch('data/actives-ar.json',{cache:'force-cache'}).then(function(r){return r.json()}).then(function(j){
      MAP=j; scan();
      window.__actMissing=Object.keys(missing);
      if(window.MutationObserver){
        var busy=false;
        new MutationObserver(function(){
          if(busy) return; busy=true;
          setTimeout(function(){ busy=false; scan(); window.__actMissing=Object.keys(missing); },120);
        }).observe(document.body,{childList:true,subtree:true});
      }
    }).catch(function(){});
  }
  if(document.readyState==='loading') document.addEventListener('DOMContentLoaded', init);
  else init();
})();

;
/* js/crop-chips.js */
/* مربعات المحاصيل: أخضر غامق شفاف + صورة المحصول على كل مربع */
(function(){
  function keyOf(href){
    if(!href) return null;
    if(href.indexOf('#')>-1) return null;
    var m=/crop-([a-z0-9-]+)\.html/.exec(href); if(m) return m[1];
    var q=/[?&]c=([a-z0-9-]+)/.exec(href); if(q) return q[1];
    return null;
  }
  function apply(){
    var chips=document.querySelectorAll('a.crop-chip[href]:not([data-cc])');
    for(var i=0;i<chips.length;i++){
      var a=chips[i];
      a.setAttribute('data-cc','1');
      if(!a.parentNode||!a.parentNode.classList||!a.parentNode.classList.contains('crop-grid')) continue;
      var k=keyOf(a.getAttribute('href'));
      if(!k) continue;
      var im=document.createElement('img');
      im.className='cc-img'; im.alt='';  im.decoding='async';
      im.src='images/heroes/'+k+'.jpg';
      im.onerror=function(){
        var p=this.parentNode;
        if(p){p.classList.remove('has-img'); if(this.parentNode===p) p.removeChild(this);}
      };
      a.classList.add('has-img');
      a.insertBefore(im,a.firstChild);
    }
  }
  function boot(){
    apply();
    try{
      var mo=new MutationObserver(function(){apply()});
      mo.observe(document.body,{childList:true,subtree:true});
    }catch(e){}
  }
  if(document.readyState==='loading') document.addEventListener('DOMContentLoaded',boot);
  else boot();
})();

/* أدوات المحصول: كارت آخر صفحة المحصول يوصّل لبرنامج التسميد والتقويم الموسمي وتقويم الرش */
(function(){
  if(window.__agroCropTools) return; window.__agroCropTools=1;
  var m=/\/crop-([a-z0-9-]+)\.html$/.exec(location.pathname);
  if(!m) return;
  var key=m[1];
  function boot(){
    if(document.querySelector('.crop-tools')) return;
    var host=document.querySelector('footer')||null;
    if(!host||!host.parentNode) return;
    var box=document.createElement('section');
    box.className='crop-tools';
    box.style.cssText='max-width:1000px;margin:26px auto 10px;padding:0 16px;font-family:Cairo,system-ui,Tahoma,sans-serif';
    var item='display:inline-block;text-decoration:none;font-weight:900;font-size:14.5px;padding:11px 18px;border-radius:999px;margin:0 0 8px 8px;border:1.5px solid rgba(11,46,34,.18)';
    box.innerHTML='<div style="border:1.5px solid rgba(11,46,34,.14);border-radius:16px;background:#fffdf6;padding:14px 16px">'
      +'<b style="display:block;font-size:17px;font-weight:900;color:#0b2e22;margin-bottom:10px">أدوات المحصول</b>'
      +'<a href="fert.html?c='+key+'" style="'+item+';background:#0b2e22;color:#f7f3e6;border-color:#0b2e22">برنامج التسميد</a>'
      +'<a href="season.html" style="'+item+';background:#fff;color:#0b2e22">التقويم الموسمي — الشهر ده</a>'
      +'<a href="calendar.html" style="'+item+';background:#fff;color:#0b2e22">تقويم الرش</a>'
      +'<a href="biocontrol.html" style="'+item+';background:#fff;color:#0b2e22">المكافحة الحيوية</a>'
      +'<a href="library.html" style="'+item+';background:#fff;color:#0b2e22">المكتبة والأدلة</a>'
      +'<span style="display:block;font-size:12px;font-weight:700;color:#5c6b62;margin-top:4px">أرقام التسميد من نشرات الإرشاد الزراعي المنشورة في المكتبة — واللي مش موجود في النشرة مكتوب «غير مذكور».</span>'
      +'</div>';
    host.parentNode.insertBefore(box,host);
  }
  if(document.readyState==='loading') document.addEventListener('DOMContentLoaded',boot); else boot();
})();

/* ===== فيديوهات المحصول: قسم «فيديوهات عن المحصول ده» في آخر صفحة المحصول =====
   بيقرا data/videos.json (بيانات الحلقات) و data/video-crops.json (ربط الحلقة بالمحصول).
   لو مفيش حلقة مربوطة بالمحصول ده القسم مش بيظهر خالص — مفيش قسم فاضي ولا كارت وهمي. */
(function(){
  if(window.__agroCropVideos) return; window.__agroCropVideos=1;
  var m=/\/crop-([a-z0-9-]+)\.html$/.exec(location.pathname);
  if(!m) return;
  var key=m[1];
  function esc(s){return String(s==null?'':s).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}
  function mmss(s){var t=Math.round(Number(s)||0),mm=Math.floor(t/60),x=t%60;return mm+':'+(x<10?'0':'')+x}
  function cropName(){
    var h=document.querySelector('.t-head h1, .page-hero h1, h1');
    if(h&&h.textContent.trim()) return h.textContent.trim().split(/[—|(]/)[0].trim();
    return (document.title||'').split(/[—|]/)[0].trim();
  }
  function css(){
    if(document.getElementById('cv-css')) return;
    var st=document.createElement('style'); st.id='cv-css';
    st.textContent=''
      +'.crop-videos .cv-h{display:flex;align-items:center;gap:10px;font-size:clamp(20px,4.4vw,26px);font-weight:900;color:var(--t-dark,#0b2e22);margin:0 0 6px;line-height:1.35}'
      +'.crop-videos .cv-h .num{flex:0 0 auto;width:34px;height:34px;border-radius:11px;background:var(--t-red,#0b2e22);color:#fff;display:inline-flex;align-items:center;justify-content:center;font-size:16px;font-weight:900}'
      +'.crop-videos .cv-lead{font-size:14.5px;font-weight:700;color:var(--t-muted,#5c6b62);margin:0 0 14px}'
      +'.cv-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:12px}'
      +'.cv-card{display:block;background:#fff;border:1.5px solid #dcd7c6;border-radius:16px;overflow:hidden;text-decoration:none;color:inherit}'
      +'.cv-card:hover{border-color:var(--t-red,#0b2e22)}'
      +'.cv-shot{position:relative;display:block;background:#0b2e22;line-height:0}'
      +'.cv-shot img{width:100%;height:auto;aspect-ratio:16/9;object-fit:cover;display:block}'
      +'.cv-play{position:absolute;inset:0;display:flex;align-items:center;justify-content:center}'
      +'.cv-play i{width:42px;height:42px;border-radius:50%;background:rgba(11,46,34,.8);color:#fff;display:flex;align-items:center;justify-content:center;font-style:normal;font-size:14px;padding-right:3px;box-sizing:border-box}'
      +'.cv-dur{position:absolute;bottom:6px;left:6px;background:rgba(11,46,34,.85);color:#fff;font-size:11px;font-weight:700;padding:2px 7px;border-radius:6px;line-height:1.6}'
      +'.cv-body{display:block;padding:10px 12px 12px}'
      +'.cv-body b{display:block;font-size:14.5px;font-weight:900;color:#0b2e22;line-height:1.5}'
      +'.cv-desc{display:block;font-size:12px;color:#5c7266;line-height:1.75;margin-top:3px}'
      +'.cv-cat{display:inline-block;margin-top:7px;background:var(--t-cream,#eef4ef);border:1px solid rgba(11,46,34,.14);border-radius:999px;padding:2px 9px;font-size:11px;font-weight:800;color:var(--t-dark,#0b2e22)}'
      +'.cv-all{margin:14px 0 0;font-size:13.5px;font-weight:900}'
      +'.cv-all a{color:var(--t-red,#0b2e22);text-decoration:none}';
    document.head.appendChild(st);
  }
  function countLabel(n){
    if(n===1) return 'حلقة واحدة قصيرة';
    if(n===2) return 'حلقتين قصيرتين';
    if(n<=10) return n+' حلقات قصيرة';
    return n+' حلقة قصيرة';
  }
  function build(videos){
    var host=document.querySelector('footer');
    if(!host||!host.parentNode) return;
    var shown=videos.slice(0,6);
    var cards=shown.map(function(v){
      return '<a class="cv-card" href="videos.html?v='+encodeURIComponent(v.id)+'">'
        +'<span class="cv-shot"><img src="'+esc(v.poster)+'" alt="'+esc(v.title)+'" width="320" height="180" loading="lazy" decoding="async">'
        +'<span class="cv-play"><i>▶</i></span><span class="cv-dur">'+mmss(v.dur)+'</span></span>'
        +'<span class="cv-body"><b>'+esc(v.title)+'</b><span class="cv-desc">'+esc(v.desc)+'</span>'
        +'<span class="cv-cat">'+esc(v.cat||'حلقة')+'</span></span></a>';
    }).join('');
    var name=cropName();
    var sec=document.createElement('section');
    sec.className='t-sec crop-videos';
    sec.innerHTML='<div class="w">'
      +'<div class="cv-h"><span class="num">▶</span> فيديوهات عن المحصول ده</div>'
      +'<p class="cv-lead">'+countLabel(videos.length)+' عن آفات وأمراض '+(name?esc(name):'المحصول ده')+' — من حلقات اجروتيك.</p>'
      +'<div class="cv-grid">'+cards+'</div>'
      +'<p class="cv-all"><a href="videos.html">كل الفيديوهات ←</a></p>'
      +'</div>';
    css();
    host.parentNode.insertBefore(sec,host);
  }
  function boot(){
    if(document.querySelector('.crop-videos')) return;
    fetch('data/videos.json?v=1',{cache:'no-store'})
      .then(function(r){ if(!r.ok) throw 0; return r.json() })
      .then(function(d){
        return fetch('data/video-crops.json?v=1',{cache:'no-store'})
          .then(function(r){ if(!r.ok) throw 0; return r.json() })
          .then(function(map){
            var mm=(map&&map.map)||{}, ids=[];
            Object.keys(mm).forEach(function(id){ if((mm[id]||[]).indexOf(key)>-1) ids.push(id) });
            if(!ids.length) return;                       /* مفيش حلقة للمحصول ده — القسم مخفي */
            var byId={}; (d.videos||[]).forEach(function(v){ byId[v.id]=v });
            var list=ids.map(function(id){ return byId[id] }).filter(Boolean)
                       .sort(function(a,b){ return (a.n||0)-(b.n||0) });
            if(!list.length) return;                      /* الحلقة مش موجودة في البيانات — منعرضش حاجة ناقصة */
            build(list);
          });
      })
      .catch(function(){});
  }
  if(document.readyState==='loading') document.addEventListener('DOMContentLoaded',boot); else boot();
})();

/* ===== لينك «الفيديوهات» في هيدر وفوتر صفحة المحصول =====
   صفحات المحاصيل بتتبني من أكتر من قالب، فبعض النسخ بتطلع من غير اللينك.
   الكود ده بيضمنه موجود في الهيدر والفوتر لو الصفحة نفسها مش حاطّاه. */
(function(){
  if(window.__agroCropVideoLink) return; window.__agroCropVideoLink=1;
  if(!/\/crop-[a-z0-9-]+\.html$/.test(location.pathname)) return;
  function boot(){
    var nav=document.querySelector('header .t-nav')||document.querySelector('header nav');
    if(nav && !nav.querySelector('a[href*="videos.html"]')){
      var a=document.createElement('a'); a.href='videos.html'; a.textContent='الفيديوهات';
      nav.appendChild(a);
    }
    var f=document.querySelector('footer');
    if(f && !f.querySelector('a[href*="videos.html"]')){
      var box=f.querySelector('.w')||f.querySelector('.wrap')||f;
      var b=document.createElement('a'); b.href='videos.html'; b.textContent='الفيديوهات';
      box.appendChild(document.createTextNode(' · '));
      box.appendChild(b);
    }
  }
  if(document.readyState==='loading') document.addEventListener('DOMContentLoaded',boot); else boot();
})();

;
/* js/wx-chip.js */
/* شريحة «طقس اليوم» في هيدر الصفحات الداخلية — نفس مصدر بيانات صفحة النهاردة (Open-Meteo).
   لو الطلب فشل أو الإذن مرفوض، الشريحة تفضل «—» ومفيش أرقام مخترعة. */
(function(){
  var KEY='agrotech.weather.place';
  var DEF={n:'الإسكندرية',lat:31.2001,lon:29.9187};
  function saved(){
    try{ var p=JSON.parse(localStorage.getItem(KEY)||'null'); if(p&&p.lat) return p; }catch(e){}
    return DEF;
  }
  function go(){
    var t=document.getElementById('wx-chip-t');
    if(!t||!window.fetch) return;
    var p=saved();
    var url='https://api.open-meteo.com/v1/forecast?latitude='+p.lat+'&longitude='+p.lon
      +'&current=temperature_2m&timezone=auto';
    var ctl=(typeof AbortController!=='undefined')?new AbortController():null;
    var timer=setTimeout(function(){ if(ctl) ctl.abort(); },9000);
    fetch(url, ctl?{signal:ctl.signal}:{}).then(function(r){
      if(!r.ok) throw new Error('bad');
      return r.json();
    }).then(function(d){
      clearTimeout(timer);
      var v=d&&d.current&&d.current.temperature_2m;
      if(typeof v==='number'&&isFinite(v)) t.textContent=Math.round(v)+'°';
    }).catch(function(){ clearTimeout(timer); });
  }
  if(document.readyState==='loading') document.addEventListener('DOMContentLoaded',go); else go();
})();
