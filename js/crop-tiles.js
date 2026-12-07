/* «تصفّح بالمحصول» — مربعات الخضر والفاكهة والمحاصيل الحقلية تظهر في كل صفحة تحت الهيرو */
(function(){
  if(document.getElementById('ct-sec')) return;
  var hero=document.querySelector('.page-hero');
  if(!hero) return;
  if(document.querySelector('.crop-grid')) return;
  if(/crop\.html$/.test(location.pathname)) return;
  var css=''
   +'#ct-sec{padding:22px 0 6px;background:#f7f5ee;border-bottom:1px solid rgba(11,46,34,.07)}'
   +'#ct-sec .ct-wrap{max-width:1080px;margin:0 auto;padding:0 16px}'
   +'#ct-sec h2{font-size:17px;color:#0b2e22;margin:0 0 4px}'
   +'#ct-sec p.ct-sub{margin:0 0 12px;font-size:12.5px;color:#5c6f63;line-height:1.7}'
   +'#ct-tabs{display:flex;gap:7px;flex-wrap:wrap;margin-bottom:12px}'
   +'#ct-tabs button{border:1px solid #cfdccf;background:#fff;color:#0b2e22;border-radius:999px;padding:6px 13px;font:inherit;font-size:12.5px;cursor:pointer}'
   +'#ct-tabs button.active{background:#0b2e22;color:#fff;border-color:#0b2e22}'
   +'.ct-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(96px,1fr));gap:8px}'
   +'.ct-tile{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:2px;padding:12px 6px;background:#fff;border:1px solid #e3ece5;border-radius:14px;text-decoration:none;color:#0b2e22;text-align:center;box-shadow:0 2px 6px rgba(15,81,50,.04)}'
   +'.ct-tile b{font-size:13px;line-height:1.4;font-weight:700}'
   +'.ct-tile span{font-size:10.5px;color:#6b7a6b}'
   +'.ct-more{display:inline-block;margin-top:10px;font-size:12.5px;color:#12513a;font-weight:700;text-decoration:none}';
  var st=document.createElement('style'); st.textContent=css; document.head.appendChild(st);

  Promise.all([
    fetch('data/crops.json').then(function(r){return r.json()}).catch(function(){return []}),
    fetch('data/crop-counts.json').then(function(r){return r.json()}).catch(function(){return {}})
  ]).then(function(res){
    var crops=res[0]||[], counts=res[1]||{};
    if(!crops.length) return;
    var SECS=[['veg','الخضر'],['fruit','الفاكهة'],['field','المحاصيل الحقلية']];
    var sec=document.createElement('section'); sec.id='ct-sec';
    sec.innerHTML='<div class="ct-wrap"><h2>تصفّح بالمحصول</h2>'
      +'<p class="ct-sub">اختار المحصول الأول — تلاقي أمراضه وآفاته وبرنامج المكافحة والمستحضرات المسجّلة عليه بالمعدلات.</p>'
      +'<div id="ct-tabs"></div><div class="ct-grid" id="ct-grid"></div>'
      +'<a class="ct-more" href="library.html">المكتبة كاملة — كل الملفات والجداول ←</a></div>';
    hero.insertAdjacentElement('afterend', sec);
    var tabs=sec.querySelector('#ct-tabs'), grid=sec.querySelector('#ct-grid');
    function nOf(c){ return (counts[c.key]||{}).n||0; }
    function paint(secKey){
      var list=crops.filter(function(c){ return secKey==='all'||(c.section||'veg')===secKey });
      list=list.slice().sort(function(a,b){ return nOf(b)-nOf(a) || String(a.name).localeCompare(String(b.name),'ar'); });
      grid.innerHTML=list.map(function(c){
        var n=nOf(c);
        return '<a class="ct-tile" href="crop.html?c='+encodeURIComponent(c.key)+'"><b>'+c.name+'</b><span>'+(n?n+' مستحضر':'الملف')+'</span></a>';
      }).join('');
      [].forEach.call(tabs.querySelectorAll('button'),function(b){ b.classList.toggle('active', b.getAttribute('data-s')===secKey) });
    }
    function cnt(f){ return crops.filter(f).length; }
    tabs.innerHTML='<button type="button" data-s="all">كل المحاصيل ('+crops.length+')</button>'
      + SECS.map(function(s){ return '<button type="button" data-s="'+s[0]+'">'+s[1]+' ('+cnt(function(c){return (c.section||'veg')===s[0]})+')</button>' }).join('');
    tabs.addEventListener('click',function(e){ var b=e.target.closest('button'); if(b) paint(b.getAttribute('data-s')) });
    paint('all');
  }).catch(function(){});
})();
