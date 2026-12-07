/* فهرس المواد الفعالة — طبقة قراءة جاهزة للاستيراد.
   بتقرا data/actives-index.json وبتفضى لو مفيش صفوف.
   البحث بالمادة الفعالة يطلّع الأسماء التجارية وبالعكس، من غير أي صف مخترع. */
(function(){
  var cache=null;
  function esc(s){return String(s==null?'':s).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}
  function norm(s){
    return (s||'').toString().toLowerCase()
      .replace(/[\u064B-\u0652\u0670\u0640]/g,'')
      .replace(/[أإآ]/g,'ا').replace(/ى/g,'ي').replace(/ة/g,'ه').replace(/ؤ/g,'و').replace(/ئ/g,'ي')
      .replace(/[^\w\u0600-\u06FF ]+/g,' ').replace(/\s+/g,' ').trim();
  }
  function load(){
    if(cache) return Promise.resolve(cache);
    return fetch('data/actives-index.json?v=274').then(function(r){return r.json()})
      .then(function(d){ cache=(d&&d.rows)||[]; return cache; })
      .catch(function(){ cache=[]; return cache; });
  }
  function byActive(term){
    var q=norm(term); if(!q) return [];
    return (cache||[]).filter(function(r){
      return norm(r.active_ar).indexOf(q)>-1 || norm(r.active_en).indexOf(q)>-1;
    });
  }
  function byTrade(term){
    var q=norm(term); if(!q) return [];
    return (cache||[]).filter(function(r){
      return (r.trades||[]).some(function(t){ return norm(t).indexOf(q)>-1 });
    });
  }
  function tradesFor(active){ return byActive(active).map(function(r){return r.trades||[]}).reduce(function(a,b){return a.concat(b)},[]); }
  function empty(){ return !(cache&&cache.length); }
  window.AgroActives={ load:load, rows:function(){return (cache||[]).slice()}, byActive:byActive, byTrade:byTrade, tradesFor:tradesFor, empty:empty, norm:norm, esc:esc };
})();
