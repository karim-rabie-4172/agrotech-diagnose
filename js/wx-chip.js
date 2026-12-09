/* شريحة «طقس اليوم» في هيدر الصفحات الداخلية — نفس مصدر بيانات صفحة النهاردة (Open-Meteo).
   لو الطلب فشل أو الإذن مرفوض، الشريحة تفضل «—» ومفيش أرقام مخترعة. */
(function(){
  var KEY='agrotech.weather.place';
  var DEF={n:'الإسكندرية',lat:31.2001,lon:29.9187};
  function saved(){
    try{ var p=JSON.parse(localStorage.getItem(KEY)||'null'); if(p&&p.lat) return p; }catch(e){}
    return DEF;
  }
  function go(){
    var t=document.getElementById('wx-chip-t');
    if(!t||!window.fetch) return;
    var p=saved();
    var url='https://api.open-meteo.com/v1/forecast?latitude='+p.lat+'&longitude='+p.lon
      +'&current=temperature_2m&timezone=auto';
    var ctl=(typeof AbortController!=='undefined')?new AbortController():null;
    var timer=setTimeout(function(){ if(ctl) ctl.abort(); },9000);
    fetch(url, ctl?{signal:ctl.signal}:{}).then(function(r){
      if(!r.ok) throw new Error('bad');
      return r.json();
    }).then(function(d){
      clearTimeout(timer);
      var v=d&&d.current&&d.current.temperature_2m;
      if(typeof v==='number'&&isFinite(v)) t.textContent=Math.round(v)+'°';
    }).catch(function(){ clearTimeout(timer); });
  }
  if(document.readyState==='loading') document.addEventListener('DOMContentLoaded',go); else go();
})();
