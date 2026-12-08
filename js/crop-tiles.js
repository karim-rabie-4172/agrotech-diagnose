/* «تصفّح بالمحصول» — ٣ سيكشنات مقفولة (خضر / فاكهة / محاصيل حقلية) تحت الهيرو */
(function(){
  if(document.getElementById('ct-sec')) return;
  var hero=document.querySelector('.page-hero');
  if(!hero) return;
  var isCrops=/crops\.html$/.test(location.pathname);
  if(document.querySelector('.crop-grid') && !isCrops) return;
  if(/crop\.html$/.test(location.pathname)) return;
  var css=''
   +'#ct-sec{padding:22px 0 6px;background:#f7f5ee;border-bottom:1px solid rgba(11,46,34,.07)}'
   +'#ct-sec .ct-wrap{max-width:1080px;margin:0 auto;padding:0 16px}'
   +'#ct-sec h2{font-size:17px;color:#0b2e22;margin:0 0 4px}'
   +'#ct-sec p.ct-sub{margin:0 0 12px;font-size:12.5px;color:#5c6f63;line-height:1.7}'
   +'#ct-secs{display:flex;flex-direction:column;gap:9px}'
   +'.ct-box{border:1px solid #d8e4da;border-radius:14px;background:#fff;overflow:hidden;box-shadow:0 2px 8px rgba(15,81,50,.05)}'
   +'.ct-head{width:100%;display:flex;align-items:center;gap:10px;justify-content:space-between;padding:14px 14px;background:#0b2e22;color:#fff;border:0;font:inherit;font-size:15px;font-weight:800;cursor:pointer;text-align:right}'
   +'.ct-head .ct-nm{flex:1;text-shadow:0 1px 4px rgba(0,0,0,.6),0 0 2px rgba(0,0,0,.5)}'
   +'.ct-head .ct-cnt{font-size:12px;font-weight:600;background:rgba(255,255,255,.16);border-radius:999px;padding:3px 10px}'
   +'.ct-head .ct-ar{transition:transform .18s ease;font-size:12px;opacity:.9}'
   +'.ct-box.open .ct-head .ct-ar{transform:rotate(180deg)}'
   +'.ct-body{padding:10px 10px 12px;border-top:1px solid #e3ece5}'
   +'.ct-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(96px,1fr));gap:8px}'
   +'.ct-tile{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:2px;padding:12px 6px;background-image:linear-gradient(180deg,rgba(11,46,34,.58),rgba(11,46,34,.42)),var(--ti);background-size:cover;background-position:center;border:1px solid rgba(246,242,230,.18);border-radius:14px;text-decoration:none;color:#f6f2e6;text-align:center;box-shadow:0 2px 8px rgba(15,81,50,.14)}'
   +'.ct-tile b{font-size:13px;line-height:1.4;font-weight:700;color:#f6f2e6;text-shadow:0 1px 4px rgba(0,0,0,.6),0 0 2px rgba(0,0,0,.5)}'
   +'.ct-tile span{font-size:10.5px;color:#cfe0d2}'
   +'.ct-ico{width:25px;height:25px;flex:0 0 auto;color:#f0d79a}'
   +'.ct-more{display:inline-block;margin-top:10px;font-size:12.5px;color:#12513a;font-weight:700;text-decoration:none}'
   +'.ct-head{background-image:linear-gradient(90deg,rgba(11,46,34,.5),rgba(11,46,34,.34)),var(--cth);background-size:cover;background-position:center}'
   +'.ct-img{width:46px;height:46px;border-radius:12px;object-fit:cover;display:block;margin-bottom:5px;background:#eef4ef}';
  var st=document.createElement('style'); st.textContent=css; document.head.appendChild(st);

  Promise.all([
    fetch('data/crops.json').then(function(r){return r.json()}).catch(function(){return []}),
    fetch('data/crop-counts.json').then(function(r){return r.json()}).catch(function(){return {}})
  ]).then(function(res){
    var crops=res[0]||[], counts=res[1]||{};
    if(!crops.length) return;
    var SECS=[['veg','الخضر'],['fruit','الفاكهة'],['field','المحاصيل الحقلية']];
    var ICON={"veg": "<svg class=\"ct-ico\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"1.7\" stroke-linecap=\"round\" stroke-linejoin=\"round\" aria-hidden=\"true\"><circle cx=\"12\" cy=\"14\" r=\"6.2\"/><path d=\"M12 7.8V5.2\"/><path d=\"M9.3 6.5 12 7.9l2.7-1.4\"/></svg>", "fruit": "<svg class=\"ct-ico\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"1.7\" stroke-linecap=\"round\" stroke-linejoin=\"round\" aria-hidden=\"true\"><path d=\"M12 7.2V4.4\"/><circle cx=\"12\" cy=\"10\" r=\"2.5\"/><circle cx=\"9.3\" cy=\"14.2\" r=\"2.5\"/><circle cx=\"14.7\" cy=\"14.2\" r=\"2.5\"/><circle cx=\"12\" cy=\"18.4\" r=\"2.5\"/></svg>", "field": "<svg class=\"ct-ico\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"1.7\" stroke-linecap=\"round\" stroke-linejoin=\"round\" aria-hidden=\"true\"><path d=\"M12 21V7\"/><path d=\"M12 9c-2.2 0-3.4-1.3-3.4-3.4C10.8 5.6 12 6.9 12 9z\"/><path d=\"M12 9c2.2 0 3.4-1.3 3.4-3.4C13.2 5.6 12 6.9 12 9z\"/><path d=\"M12 14c-2.2 0-3.4-1.3-3.4-3.4C10.8 10.6 12 11.9 12 14z\"/><path d=\"M12 14c2.2 0 3.4-1.3 3.4-3.4C13.2 10.6 12 11.9 12 14z\"/><path d=\"M12 19c-2.2 0-3.4-1.3-3.4-3.4C10.8 15.6 12 16.9 12 19z\"/><path d=\"M12 19c2.2 0 3.4-1.3 3.4-3.4C13.2 15.6 12 16.9 12 19z\"/></svg>"};
    var sec=document.createElement('section'); sec.id='ct-sec';
    sec.innerHTML='<div class="ct-wrap"><h2>تصفّح بالمحصول</h2>'
      +'<p class="ct-sub">افتح القسم اللي محتاجه — تلاقي أمراض وآفات المحصول وبرنامج المكافحة والمستحضرات المسجّلة عليه بالمعدلات.</p>'
      +'<div id="ct-secs"></div>'
      +'<a class="ct-more" href="library.html">المكتبة كاملة — كل الملفات والجداول ←</a></div>';
    if(isCrops){
      [].forEach.call(document.querySelectorAll('.library-page .crop-grid'), function(e){ e.parentNode.removeChild(e); });
      [].forEach.call(document.querySelectorAll('.library-page h2'), function(e){ e.parentNode.removeChild(e); });
    }
    hero.insertAdjacentElement('afterend', sec);
    var host=sec.querySelector('#ct-secs');
    function nOf(c){ return (counts[c.key]||{}).n||0; }
    host.innerHTML=SECS.map(function(s){
      var list=crops.filter(function(c){ return (c.section||'veg')===s[0] })
        .sort(function(a,b){ return nOf(b)-nOf(a) || String(a.name).localeCompare(String(b.name),'ar') });
      var tiles=list.map(function(c){
        var n=nOf(c);
        return '<a class="ct-tile" href="crop.html?c='+encodeURIComponent(c.key)+'" style="--ti:url(\'images/heroes/'+encodeURIComponent(c.key)+'.jpg\')">'
          +'<img class="ct-img" src="images/heroes/'+encodeURIComponent(c.key)+'.jpg" alt="" loading="lazy" decoding="async" onerror="this.remove()" style="--ti:url(\'images/heroes/'+encodeURIComponent(c.key)+'.jpg\')">'
          +'<b>'+c.name+'</b><span>'+(n?n+' مستحضر':'الملف')+'</span></a>';
      }).join('');
      var HIMG={"veg":"tomato","fruit":"citrus","field":"wheat"};
      return '<div class="ct-box" data-s="'+s[0]+'" style="--cth:url(\'images/heroes/'+HIMG[s[0]]+'.jpg\')">'
        +'<button type="button" class="ct-head" aria-expanded="false">'+(ICON[s[0]]||'')+'<span class="ct-nm">'+s[1]+'</span><span class="ct-cnt">'+list.length+' محصول</span><span class="ct-ar">▼</span></button>'
        +'<div class="ct-body" hidden><div class="ct-grid">'+tiles+'</div></div>'
        +'</div>';
    }).join('');
    [].forEach.call(host.querySelectorAll('.ct-box'),function(box){
      var head=box.querySelector('.ct-head'), body=box.querySelector('.ct-body');
      head.addEventListener('click',function(){
        var open=box.classList.toggle('open');
        body.hidden=!open;
        head.setAttribute('aria-expanded',open?'true':'false');
      });
    });
  }).catch(function(){});
})();
