/* بانر الموسم: المحصول اللي شهره دلوقتي والآفات المتوقعة — من data/calendar.json */
(function(){
  var el=document.getElementById('season-banner');
  if(!el) return;
  var MONTHS=['يناير','فبراير','مارس','أبريل','مايو','يونيو','يوليو','أغسطس','سبتمبر','أكتوبر','نوفمبر','ديسمبر'];
  function esc(s){ return String(s==null?'':s).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]}) }
  function monthHits(crops,m){
    var out=[];
    crops.forEach(function(c){
      var pests=(c.months&&c.months[m])||[];
      if(pests.length) out.push({crop:c.crop_ar,pests:pests,worst:(c.worst||[]).indexOf(m)>-1});
    });
    return out;
  }
  fetch('data/calendar.json?v=485').then(function(r){return r.json()}).then(function(d){
    var crops=(d&&d.crops)||[], m=new Date().getMonth(), hits=monthHits(crops,m);
    var ahead=0, shown=m, fallback=false;
    if(!hits.length){
      for(var i=1;i<=3;i++){ var mm=(m+i)%12; var h=monthHits(crops,mm); if(h.length){ hits=h; shown=mm; ahead=i; fallback=true; break; } }
    }
    var rows='';
    hits.sort(function(a,b){ return (b.worst?1:0)-(a.worst?1:0) || b.pests.length-a.pests.length });
    hits.forEach(function(h){
      var names=h.pests.map(function(p){ return p.pest }).slice(0,3).join(' · ');
      rows+='<a class="season-row" href="calendar.html?m='+(shown+1)+'">'
        + '<b>'+esc(h.crop)+'</b>'
        + '<span class="season-pests">'+esc(names)+(h.pests.length>3?' · +'+(h.pests.length-3):'')+'</span>'
        + (h.worst?'<em class="season-worst">الأخطر</em>':'')
        + '</a>';
    });
    var head = fallback
      ? '<p class="kicker">بانر الموسم</p><h2>مفيش إصابة مسجّلة بالاسم في '+MONTHS[m]+'</h2><p>نصوص التوصيات ما ذكرتش آفة بالاسم في '+MONTHS[m]+' لأي من محاصيل البرنامج. أقرب شهر فيه إصابات: <b>'+MONTHS[shown]+'</b>.</p>'
      : '<p class="kicker">بانر الموسم</p><h2>الشهر ده: '+MONTHS[m]+' — المحاصيل اللي فيها إصابات متوقعة</h2><p>الآفات اللي نص «توقيت المكافحة» بيذكر شهر '+MONTHS[m]+' بالاسم، من توصيات بيانات الموقع. أغلب الآفات التانية مكتوبة «طول الموسم / عند ظهور الإصابة».</p>';
    el.innerHTML='<div class="wrap season-inner">'+head
      + (rows?'<div class="season-rows">'+rows+'</div>':'')
      + '<div class="season-actions"><a class="btn btn-gold" href="calendar.html">تقويم الرش الشهري</a>'
      + '<a class="btn btn-ghost" href="products.html">دليل المستحضرات</a></div>'
      + '<p class="season-note">الشهور مستخرجة آليًا من نص «توقيت المكافحة» — مفيش شهر مضاف من عندنا.</p></div>';
  }).catch(function(){ el.hidden=true; });
})();
