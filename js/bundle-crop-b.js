/* js/hd-stuck.js */
/* هيدر أجروتك: يقيس ارتفاعه الفعلي، يخلي الشفاف معتم مع الاسكرول، ويظبط الصفحات ذات الهيرو الفاتح */
(function(){
  var top=document.querySelector('.shell-top'); if(!top) return;
  function measure(){
    var h=Math.round(top.getBoundingClientRect().height);
    if(h>0) document.documentElement.style.setProperty('--hd-h', h+'px');
  }
  function upd(){ if(window.scrollY>40) top.classList.add('is-stuck'); else top.classList.remove('is-stuck'); }
  /* صفحات الهيرو الفاتح (page-hero) من غير صورة: الهيدر يبقى على شريط غامق */
  if(document.querySelector('.page-hero') && !document.querySelector('.ph-hero') && !document.querySelector('.t-hero')) document.body.classList.add('hd-dark');
  measure(); upd();
  window.addEventListener('scroll',upd,{passive:true});
  window.addEventListener('resize',measure);
  window.addEventListener('load',measure);
})();

;
/* js/hdr-order.js */
/* hdr-order: ترتيب موحّد للهيدر في كل أنواع الهيدر بالموقع (2026-12-20، تعديل كريم)
   من اليمين للشمال: اللوجو · بادج الحرارة · الكاميرا ·  | وزرار «رجوع» جنب خانة البحث. */
(function(){
  if(window.__agroHdrOrder) return; window.__agroHdrOrder=1;
  function run(){
    var h=document.querySelector('header.hd,header.hd-v3,header.t-head')||document.querySelector('header');
    if(!h) return;
    var top=h.querySelector('.hd-top')||h.querySelector('.row')||h.querySelector('.w');
    var brand=top&&top.querySelector('.hd-brand,.brand,.t-brand');
    var wx=top&&top.querySelector('#wx-chip,.hd-wx');
    var cam=top&&top.querySelector('.hd-ic,a[href^="camera.html"]');
    var burger=document.getElementById('mn-btn');
    if(top){
      [brand,wx,cam].forEach(function(el){ if(el&&el.parentNode!==top) top.appendChild(el); });
      if(brand) top.insertBefore(brand, top.firstElementChild);
      if(burger&&burger.parentNode!==top) top.appendChild(burger);
      else if(burger&&top.lastElementChild!==burger) top.appendChild(burger);
    }
    var back=h.querySelector('.agback')||document.querySelector('.agback');
    var srch=h.querySelector('.hd-search')||h.querySelector('form[role="search"]')||document.querySelector('.srch form')||document.querySelector('form[role="search"]');
    if(back&&srch&&srch.parentNode&&(back.parentNode!==srch.parentNode||back.nextElementSibling!==srch)){
      srch.parentNode.insertBefore(back, srch);
    }
  }
  if(document.readyState==='loading') document.addEventListener('DOMContentLoaded',run); else run();
  setTimeout(run,350); setTimeout(run,1100); setTimeout(run,2200);
})();

;
/* js/crop-varieties.js */
/* اجروتيك — قسم «أصناف مشهورة في مصر» على صفحة المحصول، من data/crop-varieties.json */
(function () {
  'use strict';
  var m = location.pathname.match(/\/crop-([a-z0-9\-]+)(?:\.html)?\/?$/i);
  if (!m) return;
  var key = m[1].toLowerCase();
  function esc(s){return String(s==null?'':s).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c];});}
  fetch('data/crop-varieties.json?v=4',{cache:'reload'}).then(function(r){return r.json();}).then(function(d){
    var e=d[key]; if(!e||!e.items||!e.items.length) return;
    if(document.getElementById('varieties')) return;
    var sec=document.createElement('section');
    sec.className='t-sec'; sec.id='varieties';
    sec.innerHTML='<h2 class="v-h">أصناف مشهورة في مصر</h2>'+
      '<p class="v-src">'+(e.src?('المصدر: <a href="'+esc(e.src.url)+'" target="_blank" rel="noopener">'+esc(e.src.label)+'</a>'):'أصناف معروفة في الزراعة المصرية، من نشرات الإرشاد الزراعي وبيانات المحصول المدرجة في الموقع.')+'</p>'+
      '<ul class="v-list">'+e.items.map(function(t){return '<li>'+esc(t)+'</li>';}).join('')+'</ul>';
    var st=document.createElement('style');
    st.textContent='#varieties .v-h{font-size:19px;color:#0b2e22;margin:0 0 4px}#varieties .v-src{font-size:12.5px;color:#5b6a61;margin:0 0 10px}#varieties .v-src a{color:#14503a}'+
      '#varieties .v-list{margin:0;padding:0 18px 0 0;list-style:disc}#varieties .v-list li{font-size:14px;line-height:1.9;color:#1f2a24;margin:0 0 6px}'+
      '@media(max-width:520px){#varieties .v-list li{font-size:13.5px}}';
    sec.appendChild(st);
    var anchor=document.getElementById('cycle')||document.getElementById('program');
    if(anchor&&anchor.parentNode) anchor.parentNode.insertBefore(sec,anchor);
    else { var mn=document.querySelector('main')||document.body; mn.appendChild(sec); }
  }).catch(function(){});
})();

;
/* js/hit.js */
/* عدّاد الزوار — بيبعت زيارة واحدة لكل صفحة في الجلسة (بدون كوكيز) */
(function(){
  try{
    if(location.protocol!=='https:'&&location.hostname!=='localhost') return;
    var KEY='ag-hit';
    var p=location.pathname.split('/').pop()||'index.html';
    var seen={};
    try{ seen=JSON.parse(sessionStorage.getItem(KEY)||'{}'); }catch(e){}
    if(seen[p]) return;
    seen[p]=1;
    try{ sessionStorage.setItem(KEY,JSON.stringify(seen)); }catch(e){}
    var body=JSON.stringify({p:p});
    if(navigator.sendBeacon){
      try{ navigator.sendBeacon('/api/hit', new Blob([body],{type:'application/json'})); return; }catch(e){}
    }
    fetch('/api/hit',{method:'POST',headers:{'content-type':'application/json'},body:body,keepalive:true}).catch(function(){});
  }catch(e){}
})();
