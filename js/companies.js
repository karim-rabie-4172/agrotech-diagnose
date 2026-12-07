/* دليل الأسماء التجارية حسب المادة الفعالة — من data/products.json */
(function(){
  var root=document.getElementById('co-list'), q=document.getElementById('co-q'), st=document.getElementById('co-status');
  if(!root) return;
  var GROUPS=[], ALL=[];
  function esc(s){ return String(s==null?'':s).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]}) }
  function norm(s){ return String(s||'').toLowerCase().replace(/[\u064B-\u0652\u0640]/g,'').replace(/[أإآ]/g,'ا').replace(/ى/g,'ي').replace(/ة/g,'ه').replace(/\s+/g,' ').trim() }

  function build(){
    var map={};
    ALL.forEach(function(p){
      var k=norm(p.active);
      if(!map[k]) map[k]={active:p.active, ar:p.active_ar||'', items:[]};
      map[k].items.push(p);
      if(!map[k].ar && p.active_ar) map[k].ar=p.active_ar;
    });
    GROUPS=Object.keys(map).map(function(k){ return map[k] }).sort(function(a,b){ return b.items.length-a.items.length });
  }
  function card(g){
    var names=g.items.slice().sort(function(a,b){ return b.n_crops-a.n_crops }).slice(0,4).map(function(p){ return p.trade }).join(' · ');
    return '<div class="prod acc" role="button" tabindex="0" aria-expanded="false">'
      + '<div class="acc-head"><div class="prod-top"><b>'+esc(g.active)+'</b><span class="prod-use">'+g.items.length+' اسم تجاري</span></div><span class="acc-caret" aria-hidden="true">+</span></div>'
      + '<div class="acc-brief">'+(g.ar?esc(g.ar)+' — ':'')+esc(names)+'</div>'
      + '<div class="acc-panel" hidden><div class="act-list">'
      + g.items.slice().sort(function(a,b){ return b.n_crops-a.n_crops }).map(function(p){
          return '<div class="act-row"><div class="act-main"><b><a href="products.html?t='+encodeURIComponent(p.trade)+'" style="color:inherit">'+esc(p.trade)+'</a></b>'
            + '<span class="act-meta">'+esc((p.crop_names||[]).join(' · '))+'</span></div>'
            + '<div class="act-nums"><span>'+p.n_crops+' محصول</span></div></div>';
        }).join('')
      + '</div><p class="calc-note">الوكيل/الشركة: غير متوفر في بيانات المكتبة — راجع ملصق العبوة أو اسأل التاجر.</p></div></div>';
  }
  function render(){
    var t=norm(q.value.trim());
    var list=GROUPS.filter(function(g){
      if(!t) return true;
      return norm(g.active).indexOf(t)>-1 || norm(g.ar).indexOf(t)>-1 || g.items.some(function(p){ return norm(p.trade).indexOf(t)>-1 });
    });
    root.innerHTML='<div class="prod-grid">'+list.slice(0,60).map(card).join('')+'</div>';
    st.textContent=list.length+' مادة فعالة · '+(t?'فلترة على «'+q.value.trim()+'»':'كل المواد الفعالة في المكتبة');
    [].forEach.call(root.querySelectorAll('.prod.acc'),function(c){
      function tog(){ var p=c.querySelector('.acc-panel'); p.hidden=!p.hidden; c.classList.toggle('is-open',!p.hidden); c.setAttribute('aria-expanded',p.hidden?'false':'true'); var k=c.querySelector('.acc-caret'); if(k) k.textContent=p.hidden?'+':'−'; }
      c.addEventListener('click',function(e){ if(e.target.closest('a')) return; tog(); });
      c.addEventListener('keydown',function(e){ if(e.key==='Enter'||e.key===' '){ e.preventDefault(); tog(); } });
    });
  }
  q.addEventListener('input',render);
  fetch('data/products.json?v=246').then(function(r){return r.json()}).then(function(d){ ALL=d.products||[]; build(); render(); })
    .catch(function(){ root.innerHTML='<p class="calc-out">مش قادر أحمّل البيانات.</p>' });
})();
