/* اجرو تيك — قسم «أصناف مشهورة في مصر» على صفحة المحصول، من data/crop-varieties.json */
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
