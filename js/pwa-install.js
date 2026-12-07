/* زر «ثبّت التطبيق» — بيظهر بس لما المتصفح يدعم التثبيت، ومعاه كارت تعليمات لسفاري على iOS */
(function(){
  var KEY='agrotech-install-dismissed-v1';
  var deferred=null, card=null, btn=null, preview=(location.search.indexOf('pwa-preview')>-1);
  function standalone(){ return (window.matchMedia&&window.matchMedia('(display-mode: standalone)').matches)||window.navigator.standalone===true; }
  function ios(){ return /iphone|ipad|ipod/i.test(navigator.userAgent||''); }
  function dismissed(){ try{ return localStorage.getItem(KEY)==='1'; }catch(e){ return false; } }
  function esc(s){ return String(s==null?'':s).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]}); }
  function css(){
    if(document.getElementById('pwa-css')) return;
    var st=document.createElement('style'); st.id='pwa-css';
    st.textContent='#pwa-card{position:fixed;inset-inline:12px;bottom:78px;z-index:70;background:linear-gradient(150deg,#0b2e22,#123f2f);color:#f2ecdc;border:1px solid rgba(230,205,141,.45);border-radius:18px;padding:14px 16px;box-shadow:0 14px 34px rgba(0,0,0,.28);font-family:inherit;display:none}'
    +'#pwa-card.on{display:block}'
    +'#pwa-card .pwa-h{display:flex;align-items:center;gap:10px;margin-bottom:6px}'
    +'#pwa-card .pwa-h img{width:34px;height:34px;border-radius:9px;flex:0 0 auto}'
    +'#pwa-card b{font-size:16px;font-weight:900;color:#e6cd8d}'
    +'#pwa-card p{margin:0 0 10px;font-size:13.5px;line-height:1.85;color:#dfe8e1}'
    +'#pwa-card .pwa-row{display:flex;gap:8px;align-items:center}'
    +'#pwa-card button{font-family:inherit;font-weight:800;font-size:14px;border-radius:999px;padding:9px 18px;border:0;cursor:pointer}'
    +'#pwa-card .pwa-go{background:#e6cd8d;color:#0b2e22}'
    +'#pwa-card .pwa-no{background:transparent;color:#cfe0d6;border:1px solid rgba(230,205,141,.35)}'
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
+'#pwa-card .pwa-x{position:absolute;inset-inline-end:10px;top:8px;background:transparent;color:#9fb3a7;font-size:20px;padding:4px 8px;line-height:1}';
    document.head.appendChild(st);
  }
  function build(mode){
    if(card) return card;
    css();
    card=document.createElement('div');
    card.id='pwa-card'; card.setAttribute('role','dialog'); card.setAttribute('dir','rtl');
    var h=document.createElement('div'); h.className='pwa-h';
    var img=document.createElement('img'); img.src='icons/brand/logo-emblem-sm.png'; img.alt='';
    var b=document.createElement('b'); b.textContent='ثبّت التطبيق';
    h.appendChild(img); h.appendChild(b);
    var p=document.createElement('p');
    if(mode==='ios'){
      p.className='pwa-ios';
      p.innerHTML='<span class="pwa-lead">من سفاري على الآيفون، خطوتين وبس:</span>'
      +'<span class="pwa-steps">'
      +'<span class="pwa-step"><span class="pwa-ico"><svg viewBox="0 0 24 24" fill="none" stroke="#0b2e22" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="M12 15V3"/><path d="M8 7l4-4 4 4"/><path d="M5 13v6a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2v-6"/></svg></span>'
      +'<b class="pwa-n">١</b><span class="pwa-t">دوس زر المشاركة<br><em>في شريط سفاري اللي تحت</em></span></span>'
      +'<span class="pwa-arrow">&#8592;</span>'
      +'<span class="pwa-step"><span class="pwa-ico"><svg viewBox="0 0 24 24" fill="none" stroke="#0b2e22" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><rect x="4" y="4" width="16" height="16" rx="4"/><path d="M12 8v8M8 12h8"/></svg></span>'
      +'<b class="pwa-n">٢</b><span class="pwa-t">اختار<br><em>«إضافة إلى الشاشة الرئيسية»</em></span></span>'
      +'</span>';
    } else {
      p.innerHTML='خلي أجرو تيك على شاشة تليفونك — بيفتح أسرع، ومن غير نت كمان.';
    }
    var row=document.createElement('div'); row.className='pwa-row';
    btn=document.createElement('button'); btn.className='pwa-go'; btn.type='button';
    btn.textContent = mode==='ios' ? 'تمام' : 'ثبّت';
    var no=document.createElement('button'); no.className='pwa-no'; no.type='button'; no.textContent='مش دلوقتي';
    row.appendChild(btn); row.appendChild(no);
    var x=document.createElement('button'); x.className='pwa-x'; x.type='button'; x.setAttribute('aria-label','إغلاق'); x.innerHTML='&times;';
    card.appendChild(x); card.appendChild(h); card.appendChild(p); card.appendChild(row);
    document.body.appendChild(card);
    function hide(save){ card.classList.remove('on'); if(save){ try{ localStorage.setItem(KEY,'1'); }catch(e){} } }
    no.addEventListener('click',function(){ hide(true); });
    x.addEventListener('click',function(){ hide(true); });
    btn.addEventListener('click',function(){
      if(mode==='ios'){ hide(true); return; }
      hide(true);
      if(deferred&&deferred.prompt){ deferred.prompt(); deferred=null; }
    });
    return card;
  }
  function show(mode){ if(dismissed()&&!preview) return; if(standalone()&&!preview) return; build(mode).classList.add('on'); }
  window.addEventListener('beforeinstallprompt',function(e){ e.preventDefault(); deferred=e; show('android'); });
  window.addEventListener('appinstalled',function(){ if(card) card.classList.remove('on'); deferred=null; });
  window.addEventListener('load',function(){
    if(preview){ show(location.search.indexOf('pwa-preview=ios')>-1?'ios':'android'); return; }
    if(ios()&&!standalone()) setTimeout(function(){ show('ios'); },4000);
  });
})();
