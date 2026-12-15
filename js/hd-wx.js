/* هيدر الرئيسية: الطقس + قرار الرش — Open-Meteo (مجاني، بدون مفتاح).
   نفس قواعد قرار الرش الموجودة في js/agro-weather.js:
   مطر دلوقتي → ما ينفعش · ريح > ١٥ كم/س → ما ينفعش · ريح > ١٠ → بحذر · غير كده → ينفع.
   لو الطلب فشل، الشريحة تفضل «—» ومفيش أرقام مخترعة. */
(function(){
  var PLACE='agrotech.weather.place', CACHE='agrotech.wx.cache.v2';
  var DEF={n:'الإسكندرية',lat:31.2001,lon:29.9187};
  var AR='٠١٢٣٤٥٦٧٨٩';
  function ar(s){ return String(s).replace(/\d/g,function(d){ return AR[+d]; }); }
  function place(){
    try{ var p=JSON.parse(localStorage.getItem(PLACE)||'null'); if(p&&p.lat) return p; }catch(e){}
    return DEF;
  }
  function cond(wc){
    if(wc===0) return 'صافي';
    if(wc===1) return 'صافي غالبًا';
    if(wc===2) return 'غائم جزئيًا';
    if(wc===3) return 'غائم';
    if(wc===45||wc===48) return 'شبورة';
    if(wc>=51&&wc<=57) return 'رذاذ';
    if(wc>=61&&wc<=67) return 'مطر';
    if(wc>=71&&wc<=77) return 'ثلج';
    if(wc>=80&&wc<=82) return 'زخات مطر';
    if(wc===85||wc===86) return 'زخات ثلج';
    if(wc>=95) return 'عاصفة رعدية';
    return '';
  }
  function icon(wc){
    if(wc<=1) return '<circle cx="12" cy="12" r="4.2"/><path d="M12 2v2.6M12 19.4V22M2 12h2.6M19.4 12H22M4.9 4.9l1.8 1.8M17.3 17.3l1.8 1.8M19.1 4.9l-1.8 1.8M6.7 17.3l-1.8 1.8"/>';
    if(wc<=3)  return '<path d="M7.5 18h9a3.5 3.5 0 0 0 .3-7 5 5 0 0 0-9.6-1A3.6 3.6 0 0 0 7.5 18z"/>';
    if(wc<=48) return '<path d="M4 9h10M6 13h13M4 17h11"/>';
    if(wc<=82) return '<path d="M7.5 14h9a3.5 3.5 0 0 0 .3-7 5 5 0 0 0-9.6-1A3.6 3.6 0 0 0 7.5 14z"/><path d="M9 17l-1 3M13 17l-1 3M17 17l-1 3"/>';
    return '<path d="M7.5 14h9a3.5 3.5 0 0 0 .3-7 5 5 0 0 0-9.6-1A3.6 3.6 0 0 0 7.5 14z"/><path d="M12 17l-1.5 3h3l-1.5 3"/>';
  }
  /* قرار الرش — نفس عتبات agro-weather.js */
  function spray(wind,rain){
    if(rain>0) return {k:'bad', t:'ما ينفعش ترش', why:'في مطر دلوقتي — الرشّ بيغسل بالمطر.'};
    if(wind>15) return {k:'bad', t:'ما ينفعش ترش', why:'الريح '+ar(Math.round(wind))+' كم/س — الرشّ بيتطاير.'};
    if(wind>10) return {k:'warn', t:'رشّ بحذر', why:'الريح متوسطة ('+ar(Math.round(wind))+' كم/س) — رش بضغط منخفض ورشة خشنة.'};
    return {k:'ok', t:'ينفع ترش', why:'الريح '+ar(Math.round(wind))+' كم/س ومفيش مطر — الظروف مناسبة.'};
  }
  function paint(d){
    var tEl=document.getElementById('wx-chip-t'), iEl=document.getElementById('wx-chip-i'),
        cEl=document.getElementById('wx-chip-c'), sEl=document.getElementById('spray-t'),
        sLink=document.getElementById('spray-link');
    if(tEl) tEl.textContent=ar(d.temp)+'°';
    if(cEl) cEl.textContent=d.cond||'';
    if(iEl&&typeof d.wc==='number') iEl.innerHTML=icon(d.wc);
    var sp=spray(d.wind,d.rain);
    if(sEl){ sEl.textContent=sp.t; }
    if(sLink){ sLink.setAttribute('data-k',sp.k); sLink.setAttribute('title',sp.t+' — '+sp.why+' تفاصيل على صفحة طقس اليوم.'); }
    var chip=document.getElementById('wx-chip');
    if(chip) chip.setAttribute('title',(d.place||'')+' · '+ar(d.temp)+'° '+(d.cond||'')+' · '+sp.t);
  }
  function go(){
    var tEl=document.getElementById('wx-chip-t'); if(!tEl) return;
    var p=place();
    try{
      var c=JSON.parse(localStorage.getItem(CACHE)||'null');
      if(c&&c.lat===p.lat&&(Date.now()-c.at)<20*60*1000){ paint(c); return; }
    }catch(e){}
    if(!window.fetch) return;
    var url='https://api.open-meteo.com/v1/forecast?latitude='+p.lat+'&longitude='+p.lon
      +'&current=temperature_2m,weather_code,wind_speed_10m,precipitation&timezone=auto';
    var ctl=(typeof AbortController!=='undefined')?new AbortController():null;
    var timer=setTimeout(function(){ if(ctl) ctl.abort(); },9000);
    fetch(url, ctl?{signal:ctl.signal}:{}).then(function(r){
      if(!r.ok) throw new Error('bad'); return r.json();
    }).then(function(res){
      clearTimeout(timer);
      var cur=res&&res.current; if(!cur) return;
      var v=cur.temperature_2m;
      if(typeof v!=='number'||!isFinite(v)) return;
      var d={temp:Math.round(v), wc:cur.weather_code, cond:cond(cur.weather_code),
             wind:(typeof cur.wind_speed_10m==='number'?cur.wind_speed_10m:0),
             rain:(typeof cur.precipitation==='number'?cur.precipitation:0),
             place:p.n, lat:p.lat, at:Date.now()};
      paint(d);
      try{ localStorage.setItem(CACHE,JSON.stringify(d)); }catch(e){}
    }).catch(function(){ clearTimeout(timer); });
  }
  if(document.readyState==='loading') document.addEventListener('DOMContentLoaded',go); else go();
})();
