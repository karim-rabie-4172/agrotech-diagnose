/* النشرة الجوية ٧ أيام — Open-Meteo (مجاني، بدون مفتاح). لو البيانات وقع: «غير متاح» ومفيش أرقام مخترعة. */
(function(){
  var KEY='agrotech.weather.place';
  var PLACES=[
    {n:'الإسكندرية', lat:31.2001, lon:29.9187},
    {n:'القاهرة', lat:30.0444, lon:31.2357},
    {n:'الدقهلية — المنصورة', lat:31.0409, lon:31.3785},
    {n:'البحيرة — دمنهور', lat:31.0341, lon:30.4682},
    {n:'الغربية — طنطا', lat:30.7865, lon:31.0004},
    {n:'الشرقية — الزقازيق', lat:30.5877, lon:31.5020},
    {n:'كفر الشيخ', lat:31.1107, lon:30.9388},
    {n:'المنوفية — شبين الكوم', lat:30.5556, lon:31.0090},
    {n:'الفيوم', lat:29.3084, lon:30.8428},
    {n:'بني سويف', lat:29.0661, lon:31.0994},
    {n:'المنيا', lat:28.1099, lon:30.7503},
    {n:'أسيوط', lat:27.1809, lon:31.1837},
    {n:'سوهاج', lat:26.5591, lon:31.6957},
    {n:'الأقصر', lat:25.6872, lon:32.6396},
    {n:'أسوان', lat:24.0889, lon:32.8998},
    {n:'مطروح', lat:31.3543, lon:27.2373},
    {n:'شمال سيناء — العريش', lat:31.1316, lon:33.7984}
  ];
  var AR_NUM=['٠','١','٢','٣','٤','٥','٦','٧','٨','٩'];
  var AR_DAY=['الأحد','الاثنين','الثلاثاء','الأربعاء','الخميس','الجمعة','السبت'];
  var AR_MON=['يناير','فبراير','مارس','أبريل','مايو','يونيو','يوليو','أغسطس','سبتمبر','أكتوبر','نوفمبر','ديسمبر'];
  function arNum(n){ return String(n).split('').map(function(c){ return AR_NUM[+c]||c }).join(''); }
  function esc(s){ return String(s==null?'':s).replace(/[&<>"]/g,function(c){ return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c] }); }
  function saved(){
    try{ var p=JSON.parse(localStorage.getItem(KEY)||'null'); if(p&&p.lat) return p; }catch(e){}
    return PLACES[0];
  }
  function save(p){ try{ localStorage.setItem(KEY, JSON.stringify(p)); }catch(e){} }

  var box=document.getElementById('fc-body');
  var sel=document.getElementById('fc-place');
  var head=document.getElementById('fc-head');
  if(!box||!sel) return;

  sel.innerHTML=PLACES.map(function(p){
    return '<option value="'+p.lat+','+p.lon+'">'+esc(p.n)+'</option>';
  }).join('');
  var start=saved();
  sel.value=start.lat+','+start.lon;

  function verdict(d){
    var reasons=[], state='yes';
    if(d.prob>=50 || d.rain>0.3){ state='no'; reasons.push('احتمال مطر '+arNum(d.prob)+'%'); }
    if(d.wind>15){ state='no'; reasons.push('ريح '+arNum(d.wind)+' كم/س'); }
    else if(d.wind>10 && state==='yes'){ state='warn'; reasons.push('ريح متوسطة '+arNum(d.wind)+' كم/س'); }
    if(d.tmax>35){ state='no'; reasons.push('حرارة عظمى '+arNum(d.tmax)+'°'); }
    else if(d.tmin<12 && state==='yes'){ state='warn'; reasons.push('صغرى '+arNum(d.tmin)+'°'); }
    if(d.rh!=null && d.rh>=90 && state==='yes'){ state='warn'; reasons.push('رطوبة '+arNum(d.rh)+'%'); }
    if(!reasons.length) reasons.push('مفيش مطر ولا ريح قوية ولا حرارة عالية');
    return {state:state, txt:reasons.join(' · ')};
  }

  function draw(days, place){
    var out='';
    days.forEach(function(d,i){
      var v=verdict(d);
      var cls=v.state==='no'?'no':(v.state==='warn'?'warn':'yes');
      var label=v.state==='no'?'ما ينفعش ترش':(v.state==='warn'?'ينفع ترش — بحذر':'ينفع ترش');
      var dt=d.date;
      var dayTxt=AR_DAY[dt.getDay()]+' '+arNum(dt.getDate())+' '+AR_MON[dt.getMonth()];
      out+='<div class="fc-day">'
        +'<div class="fc-top"><b>'+(i===0?'النهاردة':dayTxt)+'</b>'
        +'<span class="fc-v '+cls+'">'+esc(label)+'</span></div>'
        +(i===0?'<div class="fc-date">'+esc(dayTxt)+'</div>':'')
        +'<div class="fc-nums">'
        +'<span>عظمى <b>'+(d.tmax==null?'—':arNum(d.tmax)+'°')+'</b></span>'
        +'<span>صغرى <b>'+(d.tmin==null?'—':arNum(d.tmin)+'°')+'</b></span>'
        +'<span>ريح <b>'+(d.wind==null?'—':arNum(d.wind)+' كم/س')+'</b></span>'
        +'<span>رطوبة <b>'+(d.rh==null?'—':arNum(d.rh)+'%')+'</b></span>'
        +'<span>مطر <b>'+(d.prob==null?'—':arNum(d.prob)+'%')+'</b></span>'
        +'</div>'
        +'<p class="fc-why">'+esc(v.txt)+'</p>'
        +'</div>';
    });
    box.innerHTML=out;
    if(head) head.textContent='نشرة '+place.n+' — ٧ أيام';
  }

  function fail(msg){
    box.innerHTML='<p class="fc-fail">'+esc(msg)+'</p>';
    if(head) head.textContent='النشرة الجوية — ٧ أيام';
  }

  function load(place){
    box.innerHTML='<p class="fc-load">بجيب النشرة…</p>';
    var url='https://api.open-meteo.com/v1/forecast?latitude='+place.lat+'&longitude='+place.lon
      +'&daily=temperature_2m_max,temperature_2m_min,precipitation_sum,precipitation_probability_max,wind_speed_10m_max,relative_humidity_2m_mean'
      +'&timezone=auto&forecast_days=7';
    var ctl=(typeof AbortController!=='undefined')?new AbortController():null;
    var timer=setTimeout(function(){ if(ctl) ctl.abort(); }, 12000);
    fetch(url, ctl?{signal:ctl.signal}:{}).then(function(r){
      clearTimeout(timer);
      if(!r.ok) throw new Error('http');
      return r.json();
    }).then(function(j){
      var d=j.daily||{};
      var times=d.time||[];
      if(!times.length) return fail('النشرة غير متاحة دلوقتي — البيانات رجّع بيانات فاضية.');
      var days=times.map(function(t,i){
        return {
          date:new Date(t+'T00:00:00'),
          tmax:d.temperature_2m_max?Math.round(d.temperature_2m_max[i]):null,
          tmin:d.temperature_2m_min?Math.round(d.temperature_2m_min[i]):null,
          wind:d.wind_speed_10m_max?Math.round(d.wind_speed_10m_max[i]):null,
          rh:(d.relative_humidity_2m_mean&&d.relative_humidity_2m_mean[i]!=null)?Math.round(d.relative_humidity_2m_mean[i]):null,
          prob:(d.precipitation_probability_max&&d.precipitation_probability_max[i]!=null)?Math.round(d.precipitation_probability_max[i]):null,
          rain:(d.precipitation_sum&&d.precipitation_sum[i]!=null)?d.precipitation_sum[i]:0
        };
      });
      draw(days, place);
    }).catch(function(){ clearTimeout(timer); fail('النشرة غير متاحة دلوقتي — تعذر الاتصال بمصدر الطقس. جرّب تحدّث الصفحة بعد شوية.'); });
  }

  sel.addEventListener('change', function(){
    var v=sel.value.split(','), p=null;
    PLACES.forEach(function(x){ if(String(x.lat)===v[0]&&String(x.lon)===v[1]) p=x; });
    if(!p) return;
    save(p); load(p);
  });

  load(start);
})();
