/* طقس اليوم وقرار الرش — Open-Meteo (مجاني، بدون مفتاح). لو المصدر وقع بنقول «تعذر جلب الطقس» ومفيش أرقام مخترعة. */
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
  function saved(){
    try{ var p=JSON.parse(localStorage.getItem(KEY)||'null'); if(p&&p.lat) return p; }catch(e){}
    return PLACES[0];
  }
  function save(p){ try{ localStorage.setItem(KEY, JSON.stringify(p)); }catch(e){} }
  function esc(s){return String(s==null?'':s).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}

  var css=''
   +'#wx-sec{padding:18px 0 4px;background:#f7f5ee;border-bottom:1px solid rgba(11,46,34,.07)}'
   +'#wx-sec .wx-wrap{max-width:1080px;margin:0 auto;padding:0 16px}'
   +'#wx-sec h2{font-size:17px;color:#0b2e22;margin:0 0 8px}'
   +'.wx-card{background:#fff;border:1px solid #e3ece5;border-radius:16px;padding:14px;box-shadow:0 2px 8px rgba(15,81,50,.05)}'
   +'.wx-top{display:flex;align-items:center;gap:10px;flex-wrap:wrap;margin-bottom:10px}'
   +'.wx-verdict{font-weight:800;font-size:15px;padding:6px 12px;border-radius:999px}'
   +'.wx-yes{background:#e6f4ea;color:#12513a;border:1px solid #b7dcc4}'
   +'.wx-no{background:#fdecec;color:#8a1c1c;border:1px solid #f3c2c2}'
   +'.wx-warn{background:#fff6e0;color:#7a5a00;border:1px solid #eddcae}'
   +'.wx-nums{display:flex;gap:14px;flex-wrap:wrap;font-size:13px;color:#33463a}'
   +'.wx-nums b{color:#0b2e22}'
   +'.wx-why{margin:8px 0 0;font-size:12.5px;line-height:1.9;color:#4a5c50}'
   +'.wx-pick{font-size:12.5px;color:#0b2e22;margin-top:6px}'
   +'#wx-sec select{font:inherit;font-size:12.5px;border:1px solid #cfdccf;border-radius:10px;padding:5px 8px;background:#fff;color:#0b2e22}';
  var st=document.createElement('style'); st.textContent=css; document.head.appendChild(st);

  function insertCard(){
    var host=document.getElementById('wx-sec');
    if(host){
      if(host.querySelector('.wx-card')) return null;
      host.innerHTML='<div class="wx-wrap"><h2>طقس اليوم وقرار الرش</h2>'
        +'<div class="wx-card" id="wx-card"><p class="wx-why" style="margin:0">بجيب الطقس…</p></div></div>';
      return host;
    }
    var hero=document.querySelector('.page-hero')||document.querySelector('.hero')||document.querySelector('main')||document.querySelector('body > section');
    if(!hero) return null;
    var sec=document.createElement('section'); sec.id='wx-sec';
    sec.innerHTML='<div class="wx-wrap"><h2>طقس اليوم وقرار الرش</h2>'
      +'<div class="wx-card" id="wx-card"><p class="wx-why" style="margin:0">بجيب الطقس…</p></div></div>';
    hero.insertAdjacentElement('afterend', sec);
    return sec;
  }

  function decide(d, place){
    var c=d.current||{}, reasons=[], ok=true, warn=false;
    var temp=c.temperature_2m, wind=c.wind_speed_10m, rain=c.precipitation, rh=c.relative_humidity_2m;
    var h=(d.hourly||{}), times=h.time||[], probs=h.precipitation_probability||[], winds=h.wind_speed_10m||[], temps=h.temperature_2m||[], rains=h.precipitation||[];
    var now=new Date(), next=[];
    for(var i=0;i<times.length;i++){
      var t=new Date(times[i]);
      if(t>=now && next.length<8) next.push(i);
    }
    var maxProb=0, maxRain=0;
    next.forEach(function(i){ if((probs[i]||0)>maxProb) maxProb=probs[i]||0; if((rains[i]||0)>maxRain) maxRain=rains[i]||0; });
    if(rain>0 || maxRain>0.3 || maxProb>=50){ ok=false; reasons.push('في مطر متوقع ('+Math.round(maxProb)+'% احتمال في الساعات الجاية) — الرش بيغسل بالمطر.'); }
    if(wind>15){ ok=false; reasons.push('الريح '+Math.round(wind)+' كم/س — الرش بيتطاير ومش بيوصل للورق.'); }
    else if(wind>10){ warn=true; reasons.push('الريح متوسطة ('+Math.round(wind)+' كم/س) — رش بضغط منخفض ورشة خشنة.'); }
    if(temp>35){ ok=false; reasons.push('الحرارة '+Math.round(temp)+'° — تبخر سريع وخطر لفحة على الورق.'); }
    else if(temp<12){ warn=true; reasons.push('الحرارة '+Math.round(temp)+'° — امتصاص بطيء، الأفضل بعد ما الجو يدفى.'); }
    if(rh>=90){ warn=true; reasons.push('الرطوبة '+Math.round(rh)+'% — تبليل الورق بيفضل كتير، راقب الأمراض الفطرية.'); }
    if(!reasons.length) reasons.push('مفيش مطر ولا ريح قوية ولا حرارة عالية في الساعات الجاية.');

    /* أفضل وقت: أول ساعتين الريح ≤12 والحرارة 18–30 واحتمال مطر ≤20% */
    var best=null;
    for(var j=0;j<next.length;j++){
      var i=next[j];
      if((winds[i]||99)<=12 && (temps[i]||99)>=18 && (temps[i]||99)<=30 && (probs[i]||0)<=20){
        best={t:times[i], w:winds[i], tp:temps[i]}; break;
      }
    }
    return {ok:ok, warn:warn, reasons:reasons, best:best, temp:temp, wind:wind, rh:rh, rain:rain, maxProb:maxProb};
  }

  function render(sec, d, place){
    var card=sec.querySelector('#wx-card');
    var r=decide(d, place);
    var cls=r.ok?(r.warn?'wx-warn':'wx-yes'):'wx-no';
    var label=r.ok?(r.warn?'ينفع ترش — بحذر':'ينفع ترش النهاردة'):'ما ينفعش ترش النهاردة';
    var bestTxt=r.best? ('أفضل وقت: '+new Date(r.best.t).toLocaleTimeString('ar-EG',{hour:'2-digit',minute:'2-digit'})+' (ريح '+Math.round(r.best.w)+' كم/س · حرارة '+Math.round(r.best.tp)+'°)')
                        : 'مفيش ساعتين مناسبتين في الـ8 ساعات الجاية — راجع تاني بعد شوية.';
    card.innerHTML='<div class="wx-top"><span class="wx-verdict '+cls+'">'+esc(label)+'</span>'
      +'<span style="font-size:12.5px;color:#5c6f63">'+esc(place.n)+'</span>'
      +'<select id="wx-place" aria-label="اختار المنطقة">'+PLACES.map(function(p){return '<option value="'+p.lat+','+p.lon+'"'+(p.n===place.n?' selected':'')+'>'+p.n+'</option>'}).join('')+'</select></div>'
      +'<div class="wx-nums"><span>حرارة <b>'+Math.round(r.temp)+'°</b></span><span>ريح <b>'+Math.round(r.wind)+' كم/س</b></span>'
      +'<span>رطوبة <b>'+Math.round(r.rh)+'%</b></span><span>مطر دلوقتي <b>'+(r.rain>0?Math.round(r.rain*10)/10+' مم':'مفيش')+'</b></span></div>'
      +'<p class="wx-why">'+r.reasons.map(function(x){return '• '+esc(x)}).join('<br>')+'</p>'
      +'<p class="wx-pick">'+esc(bestTxt)+'</p>'
      +'<p class="wx-why" style="color:#8a978c;font-size:11.5px">المصدر: Open-Meteo — الطقس بيتحدّث كل ساعة. القرار إرشادي، والملصق والتوصية هما المرجع.</p>';
    var sel=card.querySelector('#wx-place');
    sel.addEventListener('change',function(){
      var v=sel.value.split(','), p=null;
      PLACES.forEach(function(x){ if(String(x.lat)===v[0]&&String(x.lon)===v[1]) p=x; });
      if(!p) return;
      save(p); card.innerHTML='<p class="wx-why" style="margin:0">بجيب طقس '+esc(p.n)+'…</p>';
      load(sec, p);
    });
  }

  function load(sec, place){
    var url='https://api.open-meteo.com/v1/forecast?latitude='+place.lat+'&longitude='+place.lon
      +'&current=temperature_2m,relative_humidity_2m,precipitation,wind_speed_10m'
      +'&hourly=temperature_2m,relative_humidity_2m,precipitation,precipitation_probability,wind_speed_10m'
      +'&timezone=auto&forecast_days=2';
    var ctl=(typeof AbortController!=='undefined')?new AbortController():null;
    var timer=setTimeout(function(){ if(ctl) ctl.abort(); }, 9000);
    fetch(url, ctl?{signal:ctl.signal}:{}).then(function(r){
      if(!r.ok) throw new Error('bad');
      return r.json();
    }).then(function(d){
      clearTimeout(timer);
      if(!d || !d.current) throw new Error('empty');
      render(sec, d, place);
      try{ productsBlock(sec, decide(d, place)); }catch(e){}
    }).catch(function(){
      clearTimeout(timer);
      var card=sec.querySelector('#wx-card');
      card.innerHTML='<p class="wx-why" style="margin:0;color:#8a1c1c">تعذر جلب الطقس دلوقتي — مفيش أرقام مخترعة. جرّب تحديث الصفحة بعد شوية.</p>';
    });
  }


  /* ===== مستحضرات تناسب ظروف النهاردة (لمحاصيل «مزرعتي») ===== */
  var M=['يناير','فبراير','مارس','أبريل','مايو','يونيو','يوليو','أغسطس','سبتمبر','أكتوبر','نوفمبر','ديسمبر'];
  function sulfurOrOil(active){
    var a=String(active||'');
    return /كبريت|sulfur|sulphur/i.test(a) ? 'sulfur' : (/زيت|oil/i.test(a) ? 'oil' : '');
  }
  function productsBlock(sec, r){
    var farm=[]; try{ farm=JSON.parse(localStorage.getItem('agrotech.farm.v1')||'[]'); }catch(e){}
    if(!farm.length) return;
    var box=document.createElement('div');
    box.className='wx-card'; box.style.marginTop='10px';
    box.innerHTML='<p class="wx-why" style="margin:0">بجيب مستحضرات محاصيلك…</p>';
    sec.querySelector('.wx-wrap').appendChild(box);
    Promise.all([
      fetch('data/calendar.json?v=369').then(function(x){return x.json()}).catch(function(){return {crops:[]}}),
      fetch('data/library.json?v=369').then(function(x){return x.json()}).catch(function(){return []}),
      fetch('data/crops.json?v=369').then(function(x){return x.json()}).catch(function(){return []})
    ]).then(function(a){
      var cal=(a[0]&&a[0].crops)||[], lib=a[1]||[], crops=a[2]||[];
      var m=new Date().getMonth(), out='', total=0;
      farm.forEach(function(k){
        var cr=crops.filter(function(c){return c.key===k})[0]; if(!cr) return;
        var c=cal.filter(function(x){ return x.key===k || x.crop_ar===cr.name })[0];
        if(!c){ return; }
        var items=(c.months&&c.months[m])||[];
        if(!items.length) return;
        var pests=items.map(function(i){return i.pest});
        var rows=lib.filter(function(x){ return pests.indexOf(x.pest)>-1 && String(x.crop||'').indexOf(cr.name)>-1; });
        if(!rows.length) return;
        var seen={}, keep=[], dropped=[];
        rows.forEach(function(x){
          var key=(x.trade||'')+'|'+(x.pest||'');
          if(seen[key]) return; seen[key]=1;
          var so=sulfurOrOil(x.active);
          if(so && r.temp>=30){ dropped.push({x:x, why:'كبريت/زيت في حرارة '+Math.round(r.temp)+'° — قاعدة عامة معروفة (مش مسجلة في بيانات الموقع)، خطر لفحة على الورق.'}); return; }
          if(r.maxProb>=50){ dropped.push({x:x, why:'مطر متوقع — الرش بيغسل قبل ما يشتغل.'}); return; }
          keep.push(x);
        });
        if(!keep.length && !dropped.length) return;
        total+=keep.length;
        out+='<div class="group-head"><h3>'+esc(cr.name)+' — '+M[m]+'</h3><span class="group-count">'+(keep.length?keep.length+' مستحضر':'مفيش مرشّح')+'</span></div>';
        out+='<div class="act-list">'+keep.slice(0,4).map(function(x){
          return '<div class="act-row"><div class="act-main"><b>'+esc(x.trade||'—')+'</b><span class="act-meta">'+esc(x.pest||'')+' · '+esc(x.active||'')+'</span></div>'
            +'<div class="act-nums"><span>'+esc((typeof x.rate==='string'?x.rate:(x.rate&&x.rate.raw)||'—'))+'</span><span>أمان '+(x.phi?x.phi+' يوم':'—')+'</span></div></div>';
        }).join('')+'</div>';
        if(dropped.length){
          out+='<div class="calc-card" style="margin:8px 0 16px;border-color:#eddcae;background:#fff8e6"><p style="margin:0 0 6px;font-weight:700;color:#7a5a00">مستبعد النهاردة ('+dropped.length+')</p>'
            +dropped.slice(0,5).map(function(dd){ return '<p style="margin:0 0 4px;font-size:12.5px">• '+esc(dd.x.trade||'')+' — '+esc(dd.why)+'</p>'; }).join('')+'</div>';
        }
      });
      if(!out){ box.innerHTML='<p class="wx-why" style="margin:0">محاصيلك ملهاش بنود مكافحة مكتوبة لشهر '+M[m]+' في الكتاب — مفيش ترشيح من غير قاعدة.</p>'; return; }
      box.innerHTML='<div class="wx-top" style="margin-bottom:6px"><b style="font-size:14px;color:#0b2e22">مستحضرات تناسب ظروف النهاردة</b></div>'
        +'<p class="wx-why" style="margin:0 0 8px">'+total+' مستحضر من بنود شهر '+M[m]+' على محاصيلك. الاستبعاد بقاعدة مكتوبة جنبه، واللي ملهوش قاعدة مسجلة مبيتستبعدش.</p>'+out;
    }).catch(function(){ box.innerHTML='<p class="wx-why" style="margin:0;color:#8a1c1c">تعذر جلب مستحضرات اليوم.</p>'; });
  }

  function boot(){
    var sec=insertCard();
    if(!sec) return;
    load(sec, saved());
  }
  if(document.readyState==='loading') document.addEventListener('DOMContentLoaded', boot); else boot();
})();
