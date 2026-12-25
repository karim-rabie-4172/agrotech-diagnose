/* شرايط الهيدر الصغيرة: رجوع + كاميرا (شخّص نباتك) + درجة الحرارة */
(function(){
  if(window.__hgMini) return; window.__hgMini=1;
  var IC={
    back:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M9 5l7 7-7 7"/></svg>',
    cam:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="M4 8h3l1.5-2h7L17 8h3a1 1 0 0 1 1 1v9a1 1 0 0 1-1 1H4a1 1 0 0 1-1-1V9a1 1 0 0 1 1-1z"/><circle cx="12" cy="13" r="3.4"/></svg>',
    wa:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="M20.5 11.6a8.4 8.4 0 0 1-12.3 7.4L3.6 20.4l1.4-4.5A8.4 8.4 0 1 1 20.5 11.6z"/><path d="M8.8 8.2c.3-.6.6-.6.9-.6h.6c.2 0 .5 0 .7.5l.7 1.6c.1.3 0 .5-.1.7l-.5.6c-.1.2-.2.3 0 .6.5.8 1.2 1.5 2.1 1.9.3.1.4.1.6-.1l.6-.7c.2-.2.4-.2.6-.1l1.6.8c.3.1.4.3.4.5 0 .7-.4 1.4-.9 1.7-.4.3-1 .4-1.6.3-1.1-.2-2.6-.9-3.8-2-1-1-1.7-2.2-1.9-3.1-.1-.7 0-1.6.4-2.1z"/></svg>',
    ai:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3.2l1.6 3.9 3.9 1.6-3.9 1.6L12 14.2l-1.6-3.9L6.5 8.7l3.9-1.6z"/><path d="M18 14.5l.8 1.9 1.9.8-1.9.8-.8 1.9-.8-1.9-1.9-.8 1.9-.8z"/><path d="M5.6 15.4l.6 1.4 1.4.6-1.4.6-.6 1.4-.6-1.4-1.4-.6 1.4-.6z"/></svg>'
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
})();
