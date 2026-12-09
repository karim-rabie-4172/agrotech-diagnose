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
    return 'خلي اجرو تيك جروب على شاشة تليفونك — بيفتح أسرع، ومن غير نت كمان.';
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
    sp.textContent=(ios()?'على الآيفون: من سفاري، خطوتين وتلاقي اجرو تيك جروب على الشاشة الرئيسية.':'خلي اجرو تيك جروب على شاشة تليفونك — بيفتح أسرع، وبيشتغل من غير نت.');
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
