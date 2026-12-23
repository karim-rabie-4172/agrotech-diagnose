/* شرايط الهيدر الصغيرة: رجوع + كاميرا (شخّص نباتك) + درجة الحرارة */
(function(){
  if(window.__hgMini) return; window.__hgMini=1;
  var IC={
    back:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M9 5l7 7-7 7"/></svg>',
    cam:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="M4 8h3l1.5-2h7L17 8h3a1 1 0 0 1 1 1v9a1 1 0 0 1-1 1H4a1 1 0 0 1-1-1V9a1 1 0 0 1 1-1z"/><circle cx="12" cy="13" r="3.4"/></svg>'
  };
  var CSS='.hg-mini{width:40px;height:40px;border-radius:12px;display:inline-flex;align-items:center;justify-content:center;'
    +'background:rgba(255,255,255,.72);border:1px solid rgba(20,60,40,.20);color:#1B3B26;text-decoration:none;font-family:inherit;'
    +'font-size:12.5px;font-weight:900;flex:0 0 auto;line-height:1}'
    +'.hg-mini svg{width:18px;height:18px}'
    +'.hg-mini.hg-temp{width:auto;min-width:46px;padding:0 8px;font-size:12px}'
    +'@media(max-width:1120px){.hg-mini{width:34px;height:34px;border-radius:10px}.hg-mini svg{width:16px;height:16px}'
    +'.hg-mini.hg-temp{min-width:42px;padding:0 6px;font-size:11px}}'
    +'@media(max-width:420px){.hg-mini{width:30px;height:30px}.hg-mini.hg-temp{min-width:38px;font-size:10.5px}}';
  function add(){
    var t=document.querySelector('header.hg .hg-tools'); if(!t||t.querySelector('.hg-mini')) return;
    var st=document.createElement('style'); st.textContent=CSS; document.head.appendChild(st);
    var here=(location.pathname.split('/').pop()||'index.html').toLowerCase();
    var frag=document.createDocumentFragment();
    if(here!=='index.html' && here!==''){
      var b=document.createElement('a'); b.className='hg-mini hg-back'; b.href='#';
      b.setAttribute('aria-label','رجوع'); b.title='رجوع'; b.innerHTML=IC.back;
      b.addEventListener('click',function(e){e.preventDefault(); if(history.length>1) history.back(); else location.href='index.html';});
      frag.appendChild(b);
    }
    var c=document.createElement('a'); c.className='hg-mini hg-cam'; c.href='diagnose.html';
    c.setAttribute('aria-label','شخّص نباتك'); c.title='شخّص نباتك'; c.innerHTML=IC.cam;
    frag.appendChild(c);
    var w=document.createElement('a'); w.className='hg-mini hg-temp'; w.href='weather.html';
    w.setAttribute('aria-label','درجة الحرارة الآن'); w.title='درجة الحرارة الآن'; w.textContent='—°';
    frag.appendChild(w);
    t.appendChild(frag);
    /* زرار الرجوع بينزل جنب شريط البحث على اليمين */
    var _card=document.querySelector('.ats-card'), _bk2=t.querySelector('.hg-back');
    if(_card&&_bk2){ _bk2.classList.add('ats-back'); _card.insertBefore(_bk2,_card.firstChild); }
    /* زرار الرجوع جنب زرار البحث بالظبط */
    var _s=t.querySelector('.hg-ic[href*="search"]'), _b=t.querySelector('.hg-back');
    if(_s&&_b) t.insertBefore(_b,_s);
    var K='agrotech.mini.temp', TTL=30*60*1000;
    try{
      var raw=localStorage.getItem(K), o=raw?JSON.parse(raw):null;
      if(o && (Date.now()-o.t)<TTL && typeof o.v==='number'){ w.textContent=Math.round(o.v)+'°'; return; }
    }catch(e){}
    fetch('https://api.open-meteo.com/v1/forecast?latitude=31.20&longitude=29.92&current=temperature_2m&timezone=Africa%2FCairo')
      .then(function(r){return r.json()})
      .then(function(d){ var v=d&&d.current&&d.current.temperature_2m;
        if(typeof v==='number'){ w.textContent=Math.round(v)+'°'; try{localStorage.setItem(K,JSON.stringify({v:v,t:Date.now()}))}catch(e){} }
      }).catch(function(){});
  }
  if(document.readyState==='loading') document.addEventListener('DOMContentLoaded',add); else add();
})();
/* زرار الرجوع: يتنقل لصف البحث على اليمين (بعد ما الصف يتعمل) */
(function(){function place(){var c=document.querySelector('.ats-card'),b=document.querySelector('.hg-back');if(!c||!b||c.contains(b))return;b.classList.add('ats-back');c.insertBefore(b,c.firstChild);}
[200,700,1500,2600,4000].forEach(function(t){setTimeout(place,t)});})();
