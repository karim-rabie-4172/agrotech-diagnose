/* مرض اليوم: مرض واحد لكل الزوار في نفس اليوم، بيتغير تلقائيًا كل يوم */
(function(){
  function dayKey(d){return d.getFullYear()+'-'+(d.getMonth()+1)+'-'+d.getDate();}
  function hash(s){var h=2166136261;for(var i=0;i<s.length;i++){h^=s.charCodeAt(i);h=Math.imul(h,16777619);}return h>>>0;}
  function arabicDate(d){
    try{return d.toLocaleDateString('ar-EG',{weekday:'long',day:'numeric',month:'long',year:'numeric'});}
    catch(e){return dayKey(d);}
  }
  function fill(list){
    var now=new Date();
    var i=hash(dayKey(now))%list.length;
    var r=list[i];
    var img=document.getElementById('dt-img');
    var t=document.getElementById('dt-t');
    var lead=document.getElementById('dt-lead');
    var crop=document.getElementById('dt-crop');
    var kind=document.getElementById('dt-kind');
    var date=document.getElementById('dt-date');
    var go=document.getElementById('dt-go');
    var cropPage=document.getElementById('dt-crop-page');
    var link='amrad-crop-'+r.ck+'.html'+(r.a?('#'+r.a):'');
    if(img){img.src=r.img;img.alt='صورة '+r.n+' على '+r.c;}
    if(t)t.textContent=r.n;
    if(lead)lead.textContent=r.d||('مرض يصيب '+r.c+' — شوف الأعراض والصورة والتفاصيل كاملة.');
    if(crop)crop.textContent='المحصول: '+r.c;
    if(kind)kind.textContent=r.k||'مرض';
    if(date)date.textContent=arabicDate(now);
    if(go){go.href=link;go.textContent='شوف المرض كامل';}
    if(cropPage)cropPage.href='amrad-crop-'+r.ck+'.html';
    try{document.title=r.n+' — مرض اليوم | أجروتك جروب';}catch(e){}
  }
  function start(){
    fetch('data/disease-today.json',{cache:'no-cache'})
      .then(function(r){return r.json();})
      .then(function(list){if(list&&list.length)fill(list);})
      .catch(function(){});
  }
  if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',start);else start();
})();
