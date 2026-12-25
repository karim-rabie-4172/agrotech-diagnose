/* شرايط الهيدر الصغيرة: رجوع + كاميرا (شخّص نباتك) + درجة الحرارة */
(function(){
  if(window.__hgMini) return; window.__hgMini=1;
  var IC={
    back:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M9 5l7 7-7 7"/></svg>',
    cam:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="M4 8h3l1.5-2h7L17 8h3a1 1 0 0 1 1 1v9a1 1 0 0 1-1 1H4a1 1 0 0 1-1-1V9a1 1 0 0 1 1-1z"/><circle cx="12" cy="13" r="3.4"/></svg>',
    wa:'<svg viewBox="0 0 175.216 175.552" preserveAspectRatio="xMidYMid meet" aria-hidden="true"><defs><linearGradient id="agWaG" x1="85.915" x2="86.535" y1="32.567" y2="137.092" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#57d163"/><stop offset="1" stop-color="#23b33a"/></linearGradient></defs><path fill="url(#agWaG)" d="M87.184 25.227c-33.733 0-61.166 27.423-61.178 61.13a60.98 60.98 0 0 0 9.349 32.535l1.455 2.313-6.179 22.558 23.146-6.069 2.235 1.324c9.387 5.571 20.15 8.517 31.126 8.523h.023c33.707 0 61.14-27.426 61.153-61.135a60.75 60.75 0 0 0-17.895-43.251 60.75 60.75 0 0 0-43.235-17.928z"/><path fill="#fff" fill-rule="evenodd" d="M68.772 55.603c-1.378-3.061-2.828-3.123-4.137-3.176l-3.524-.043c-1.226 0-3.218.46-4.902 2.3s-6.435 6.287-6.435 15.332 6.588 17.785 7.506 19.013 12.718 20.381 31.405 27.75c15.529 6.124 18.689 4.906 22.061 4.6s10.877-4.447 12.408-8.74 1.532-7.971 1.073-8.74-1.685-1.226-3.525-2.146-10.877-5.367-12.562-5.981-2.91-.919-4.137.921-4.746 5.979-5.819 7.206-2.144 1.381-3.984.462-7.76-2.861-14.784-9.124c-5.465-4.873-9.154-10.891-10.228-12.73s-.114-2.835.808-3.751c.825-.824 1.838-2.147 2.759-3.22s1.224-1.84 1.836-3.065.307-2.301-.153-3.22-4.032-10.011-5.666-13.647"/></svg>',
    ai:'<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="#0E4A33" d="M10.9 1.3 13.35 7.05 19.1 9.5 13.35 11.95 10.9 17.7 8.45 11.95 2.7 9.5 8.45 7.05z"/><path fill="#C08A1E" d="M18.5 13.3l1.15 2.85 2.85 1.15-2.85 1.15-1.15 2.85-1.15-2.85L14.5 17.3l2.85-1.15z"/><path fill="#C08A1E" d="M5.1 14.7l.8 1.95 1.95.8-1.95.8-.8 1.95-.8-1.95-1.95-.8 1.95-.8z"/></svg>',
  };
  var CSS='.hg-mini{width:40px;height:40px;border-radius:12px;display:inline-flex;align-items:center;justify-content:center;'
    +'background:rgba(255,255,255,.72);border:1px solid rgba(20,60,40,.20);color:#1B3B26;text-decoration:none;font-family:inherit;'
    +'font-size:12.5px;font-weight:900;flex:0 0 auto;line-height:1}'
    +'.hg-mini svg{width:18px;height:18px}'
    +'.hg-mini.hg-temp{width:auto;min-width:46px;padding:0 8px;font-size:12px}'
    +'@media(max-width:1120px){.hg-mini{width:34px;height:34px;border-radius:10px}.hg-mini svg{width:16px;height:16px}'
    +'.hg-mini.hg-temp{min-width:42px;padding:0 6px;font-size:11px}}'
    +'@media(max-width:420px){.hg-mini{width:29px;height:29px;border-radius:9px}.hg-mini svg{width:14px;height:14px}.hg-mini.hg-temp{min-width:34px;padding:0 4px;font-size:10px}.hg-tools{gap:4px!important}}'
    /* واتساب والمساعد جوّه مجموعة المنيو/الكاميرا/الحرارة — بين الكاميرا والحرارة */
    +'body header.hg .hg-wa{order:7!important}body header.hg .hg-ai{order:7!important}';
  function add(){
    var t=document.querySelector('header.hg .hg-tools'); if(!t||t.querySelector('.hg-mini')) return;
    var st=document.createElement('style'); st.textContent=CSS; document.head.appendChild(st);
    var here=(location.pathname.split('/').pop()||'index.html').toLowerCase();
    var frag=document.createDocumentFragment();
    /* الرئيسية من غير زرار رجوع — الزرار ثابت في باقي الصفحات */
    var _isHome=/(^|\/)(index\.html)?$/.test(location.pathname);
    if(!_isHome){
      var b=document.createElement('a'); b.className='hg-mini hg-back'; b.href='#';
      b.setAttribute('aria-label','رجوع'); b.title='رجوع'; b.innerHTML=IC.back;
      b.addEventListener('click',function(e){e.preventDefault(); if(history.length>1) history.back(); else location.href='index.html';});
      frag.appendChild(b);
    }
    var c=document.createElement('a'); c.className='hg-mini hg-cam'; c.href='diagnose.html';
    c.setAttribute('aria-label','شخّص نباتك'); c.title='شخّص نباتك'; c.innerHTML=IC.cam;
    frag.appendChild(c);
    var w=document.createElement('a'); w.className='hg-mini hg-temp'; w.href='weather.html';
    w.setAttribute('aria-label','درجة الحرارة الآن'); w.title='درجة الحرارة الآن'; w.textContent=''; w.style.display='none';
    frag.appendChild(w);
    /* واتساب + المساعد الذكي (كريم ٢٥ ديسمبر) */
    var wa=document.createElement('a'); wa.className='hg-mini hg-wa'; wa.href='https://wa.me/201101871185';
    wa.target='_blank'; wa.rel='noopener'; wa.setAttribute('aria-label','واتساب'); wa.title='واتساب'; wa.innerHTML=IC.wa;
    frag.appendChild(wa);
    var ai=document.createElement('a'); ai.className='hg-mini hg-ai'; ai.href='#';
    ai.setAttribute('aria-label','المساعد الذكي'); ai.title='المساعد الذكي'; ai.innerHTML=IC.ai;
    ai.addEventListener('click',function(e){e.preventDefault();
      var b=document.getElementById('ac-btn'); if(b){ b.click(); return; }
      if(window.__agroChatOpen){ window.__agroChatOpen(); return; }
      location.href='diagnose.html';});
    frag.appendChild(ai);
    /* نفس مقاس وشكل أيقونات الهيدر بالظبط */
    function syncMini(){
      var c=t.querySelector('.hg-cam'); if(!c) return;
      var cs=getComputedStyle(c);
      [wa,ai].forEach(function(e){
        e.style.setProperty('width',cs.width,'important');
        e.style.setProperty('height',cs.height,'important');
        e.style.setProperty('min-width',cs.width,'important');
        e.style.setProperty('border-radius',cs.borderRadius,'important');
        e.style.setProperty('background',cs.backgroundColor,'important');
        e.style.setProperty('border','1px solid '+cs.borderTopColor,'important');
        e.style.setProperty('color',cs.color,'important');
        e.style.setProperty('flex','0 0 auto','important');
      });
      var svg=c.querySelector('svg'); if(svg){var ss=getComputedStyle(svg);
        [wa,ai].forEach(function(e){var k=e.querySelector('svg'); if(k){k.style.setProperty('width',ss.width,'important');k.style.setProperty('height',ss.height,'important');}});}
    }
    syncMini(); window.addEventListener('resize',syncMini); setTimeout(syncMini,600);
    t.appendChild(frag);
    /* زرار الرجوع بينزل جنب شريط البحث على اليمين */
    var _card=document.querySelector('.ats-card'), _bk2=t.querySelector('.hg-back');
    if(_bk2){ _bk2.classList.add('ats-back'); var _w=document.querySelector('.ats-wrap'); if(_w){ _w.insertBefore(_bk2,_w.firstChild); } else if(_card){ _card.insertBefore(_bk2,_card.firstChild); } }
    /* زرار الرجوع جنب زرار البحث بالظبط */
    var _s=t.querySelector('.hg-ic[href*="search"]'), _b=t.querySelector('.hg-back');
    if(_s&&_b) t.insertBefore(_b,_s);
    /* حط واتساب والمساعد في نفس مجموعة المنيو والكاميرا والحرارة (شمال)، مش جنب اللوجو */
    try{
      var _tmp=t.querySelector('.hg-temp')||document.querySelector('header.hg .hg-temp');
      if(_tmp&&_tmp.parentElement){ var _par=_tmp.parentElement;
        _par.insertBefore(ai,_tmp.nextSibling); _par.insertBefore(wa,ai); }
      /* الترتيب المرئي في الهيدر بيجي من CSS order: نحطهم بين الكاميرا والحرارة */
      wa.style.setProperty('order','7.7','important');
      ai.style.setProperty('order','7.4','important');
    }catch(e){}
    var K='agrotech.mini.temp', TTL=30*60*1000;
    try{
      var raw=localStorage.getItem(K), o=raw?JSON.parse(raw):null;
      if(o && (Date.now()-o.t)<TTL && typeof o.v==='number'){ w.textContent=Math.round(o.v)+'°'; w.style.display=''; return; }
    }catch(e){}
    fetch('https://api.open-meteo.com/v1/forecast?latitude=31.20&longitude=29.92&current=temperature_2m&timezone=Africa%2FCairo')
      .then(function(r){return r.json()})
      .then(function(d){ var v=d&&d.current&&d.current.temperature_2m;
        if(typeof v==='number'){ w.textContent=Math.round(v)+'°'; w.style.display=''; try{localStorage.setItem(K,JSON.stringify({v:v,t:Date.now()}))}catch(e){} }
      }).catch(function(){});
  }
  if(document.readyState==='loading') document.addEventListener('DOMContentLoaded',add); else add();
})();
/* زرار الرجوع: يتنقل لصف البحث على اليمين (بعد ما الصف يتعمل) */
(function(){function place(){var c=document.querySelector('.ats-card'),w=document.querySelector('.ats-wrap'),b=document.querySelector('.hg-back');if(!b)return;b.classList.add('ats-back');if(w){if(w.contains(b))return;w.insertBefore(b,w.firstChild);return;}if(!c||c.contains(b))return;c.insertBefore(b,c.firstChild);}
[200,700,1500,2600,4000].forEach(function(t){setTimeout(place,t)});})();

/* شريط البحث: زجاج أبيض زي الهيدر — تثبيت ألوان النص بعد مسح التباين */
(function(){function fix(){var c=document.querySelector('.ats-card');if(!c)return;
 var _mob=window.innerWidth<=860;
 c.style.setProperty('background',_mob?'rgba(255,255,255,.28)':'rgba(255,255,255,.26)','important');
 c.style.setProperty('background-image',_mob
   ?'linear-gradient(112deg,rgba(255,255,255,.52) 0%,rgba(255,255,255,.24) 34%,rgba(255,255,255,.20) 62%,rgba(255,255,255,.44) 100%)'
   :'linear-gradient(112deg,rgba(255,255,255,.50) 0%,rgba(255,255,255,.22) 34%,rgba(255,255,255,.18) 62%,rgba(255,255,255,.42) 100%)','important');
 c.style.setProperty('border-color','rgba(255,255,255,.62)','important');
 c.style.setProperty('-webkit-backdrop-filter',_mob?'blur(26px) saturate(180%) contrast(1.04)':'blur(30px) saturate(180%) contrast(1.04)','important');
 c.style.setProperty('backdrop-filter',_mob?'blur(26px) saturate(180%) contrast(1.04)':'blur(30px) saturate(180%) contrast(1.04)','important');
 c.style.setProperty('box-shadow',_mob
   ?'0 20px 40px -22px rgba(6,32,22,.55),0 2px 8px -5px rgba(6,32,22,.22),inset 0 1px 0 rgba(255,255,255,.85)'
   :'0 26px 52px -26px rgba(6,32,22,.55),0 4px 10px -6px rgba(6,32,22,.20),inset 0 1px 0 rgba(255,255,255,.80),inset 0 -1px 0 rgba(255,255,255,.35)','important');
 var ic=c.querySelector('.ats-ic');
 if(ic){ic.style.setProperty('color','#0E4A33','important');ic.style.setProperty('-webkit-text-fill-color','#0E4A33','important');ic.style.setProperty('text-shadow','none','important');ic.style.setProperty('filter','none','important');}
 var inp=c.querySelector('#ats-q')||c.querySelector('input');
 if(inp){inp.style.setProperty('-webkit-appearance','none','important');inp.style.setProperty('appearance','none','important');inp.style.setProperty('box-shadow','none','important');inp.style.setProperty('-webkit-backdrop-filter','none','important');inp.style.setProperty('backdrop-filter','none','important');inp.style.setProperty('color','#fff','important');inp.style.setProperty('-webkit-text-fill-color','#fff','important');inp.style.setProperty('background','transparent','important');inp.style.setProperty('border','0','important');inp.style.setProperty('text-shadow','0 1px 2px rgba(0,0,0,.55),0 0 10px rgba(0,0,0,.30)','important');}
 var go=c.querySelector('.ats-go');
 if(go){go.style.setProperty('background','#F5720B','important');go.style.setProperty('background-image','linear-gradient(180deg,#FB811E 0%,#F5720B 55%,#E05F00 100%)','important');go.style.setProperty('color','#fff','important');go.style.setProperty('-webkit-text-fill-color','#fff','important');go.style.setProperty('font-weight','900','important');go.style.setProperty('border','1px solid rgba(255,255,255,.36)','important');go.style.setProperty('opacity','1','important');go.style.setProperty('text-shadow','0 1px 2px rgba(90,35,0,.35)','important');}
 var bk=document.querySelector('.ats-back');
 if(bk){bk.style.setProperty('background','rgba(255,255,255,.26)','important');bk.style.setProperty('border-color','rgba(255,255,255,.58)','important');
   var sv=bk.querySelector('svg')||bk.querySelector('path'); if(sv){sv.style.setProperty('stroke','#0B3A28','important');}}
}
[150,500,1200,2200,3600,5200].forEach(function(t){setTimeout(fix,t)});
window.addEventListener('scroll',function(){setTimeout(fix,60)},{passive:true});
/* صور مكسورة: بدل أيقونة الصورة المكسورة نحط ورقة محايدة — مفيش مربع مكسور يظهر للزائر */
(function(){
  var PH="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E%3Crect width='64' height='64' fill='%23EAF1E2'/%3E%3Cpath d='M47 15C30 15 19 24 19 37c0 4 1 7 3 9 11 0 25-7 25-22 0-4 0-9 0-9Z' fill='none' stroke='%235b8a4a' stroke-width='2.6' stroke-linejoin='round'/%3E%3Cpath d='M22 45c3-8 9-15 18-19' fill='none' stroke='%235b8a4a' stroke-width='2.6' stroke-linecap='round'/%3E%3C/svg%3E";
  function fixImg(t){ if(!t||t.tagName!=='IMG'||t.__ph)return; t.__ph=1;
    t.removeAttribute('srcset'); t.src=PH; t.style.setProperty('object-fit','contain','important');
    t.setAttribute('data-ph','1'); t.alt=t.alt||''; }
  document.addEventListener('error',function(e){ var t=e.target; if(t&&t.tagName==='IMG') fixImg(t); },true);
  function sweep(){ var im=document.images; for(var i=0;i<im.length;i++){ var x=im[i]; if(x.complete&&x.naturalWidth===0&&x.currentSrc!==PH) fixImg(x); } }
  window.addEventListener('load',function(){setTimeout(sweep,1200)});
  [1500,4000,8000].forEach(function(t){setTimeout(sweep,t)});
})();
})();
