/* hdr-order: ترتيب موحّد للهيدر في كل أنواع الهيدر بالموقع (2026-12-20، تعديل كريم)
   من اليمين للشمال: اللوجو · بادج الحرارة · الكاميرا · ☰ | وزرار «رجوع» جنب خانة البحث. */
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
