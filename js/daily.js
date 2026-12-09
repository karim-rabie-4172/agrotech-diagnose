/* «النهاردة» — كروت اليوم في الرئيسية: مرض، مجموعة كيميائية، مادة فعالة، مستحضر.
   الاختيار بيدور بالتاريخ: كل الناس في نفس اليوم بيشوفوا نفس الحاجة، وكل القوائم بتتلف كلها. */
(function(){
  var D=document.getElementById('daily-grid'); if(!D) return;
  var EP=new Date(2026,0,1).getTime();
  function esc(s){return String(s==null?'':s).replace(/[&<>"]/g,function(m){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[m]})}
  function pick(a,i){ if(!a||!a.length) return null; var n=a.length; return a[((i%n)+n)%n]; }
  function today(){ var n=new Date(); return new Date(n.getFullYear(),n.getMonth(),n.getDate()); }
  function idx(){ return Math.round((today()-EP)/86400000); }
  function dateTxt(){
    try{ return today().toLocaleDateString('ar-EG',{weekday:'long',day:'numeric',month:'long',year:'numeric'}); }
    catch(e){ return ''; }
  }
  function card(kind,title,body,link,linkTxt){
    return '<div class="daily-card"><p class="daily-kicker">'+title+'</p>'+body+
      (link?'<a class="daily-link" href="'+esc(link)+'">'+esc(linkTxt)+' ←</a>':'')+'</div>';
  }
  function num(v){ return '<bdi dir="ltr">'+esc(v)+'</bdi>'; }
  function row(k,v,raw){ return v?('<div class="daily-row"><span>'+k+'</span><b>'+(raw?v:esc(v))+'</b></div>'):''; }

  fetch('data/daily-pool.json?v=487').then(function(r){ return r.json() }).then(function(P){
    var i=idx(), out='';
    var dz=pick(P.diseases,i);
    if(dz){
      var body='<a class="daily-photo" href="'+esc(dz[3])+'"><img src="'+esc(dz[2])+'" alt="'+esc(dz[0])+'" loading="lazy"></a>'+
        '<h4 class="daily-name">'+esc(dz[0])+'</h4>'+
        '<p class="daily-sub">محصول: '+esc(dz[1])+'</p>'+
        row('المادة الفعالة',dz[4])+row('المعدل',dz[5]&&num(dz[5]),1)+
        row('فترة الأمان',dz[6]!==''?(dz[6]+' يوم'):'')+row('البيانات',dz[7]&&num(dz[7]),1)+
        '<p class="daily-note">وصف الأعراض بالتفصيل مش موجود كنص في البيانات — شوف الصورة وصفحة المرض.</p>';
      out+=card('disease','مرض النهاردة',body,dz[3],'صفحة المرض');
    }
    var g=pick(P.groups,i);
    if(g){
      var acts=(g[4]||[]).map(function(a){return a[0]===a[1]?esc(a[0]):(esc(a[0])+' <span class="daily-en">'+esc(a[1])+'</span>')}).join(' · ');
      var body2='<h4 class="daily-name">'+esc(g[2])+'</h4>'+
        '<p class="daily-sub">كود '+esc(g[1])+' — لجنة '+esc(g[0])+'</p>'+
        row('مواد فعالة في بيانات الموقع في المجموعة',g[3])+
        (acts?'<p class="daily-note">أمثلة: '+acts+'</p>':'')+
        '<p class="daily-note">قاعدة المقاومة: متكررش نفس المجموعة أكتر من ٣ مرات في الموسم.</p>';
      out+=card('group','مجموعة كيميائية النهاردة',body2,'program.html?v=487#res-warn','برنامج الرش وتدوير المجموعات');
    }
    var a=pick(P.actives,i);
    if(a){
      var grp=a[3]?('كود '+esc(a[3])+' — '+esc(a[2])+(a[4]?' — '+esc(a[4]):'')):
                ((a[9]&&a[9].length)?('مجموعات المكوّنات: '+a[9].map(esc).join(' · ')):'غير متوفر في البيانات');
      var body3='<h4 class="daily-name">'+esc(a[1])+'</h4>'+(a[1]===a[0]?'':('<p class="daily-sub daily-en">'+esc(a[0])+'</p>'))+
        row('المجموعة',grp)+row('المعدل',a[5]&&num(a[5]),1)+row('فترة الأمان',a[6]?(a[6]+' يوم'):'')+
        row('محاصيل في البيانات',a[8])+
        (a[7]&&a[7].length?'<p class="daily-note">أسماء تجارية من توصيات بيانات الموقع: '+a[7].map(esc).join(' · ')+'</p>':'');
      out+=card('active','مادة فعالة النهاردة',body3,'actives.html?v=487&a='+encodeURIComponent(a[0]),'دليل المادة الفعالة');
    }
    var pr=pick(P.products,i);
    if(pr){
      var body4='<h4 class="daily-name">'+esc(pr[0])+'</h4>'+
        '<p class="daily-sub">'+esc(pr[1])+(pr[4]?(' '+esc(pr[4])+'%'):'')+(pr[3]?(' — '+esc(pr[3])):'')+'</p>'+
        row('المادة الفعالة',pr[2]||pr[1])+row('شكل التحضير',pr[3])+
        row('الاستخدام',pr[8]+(pr[9]?(' — '+pr[9]):''))+row('المعدل',pr[6]&&num(pr[6]),1)+
        row('فترة الأمان',pr[7]!==''?(pr[7]+' يوم'):'')+row('رقم التسجيل',pr[5])+
        row('عدد الاستخدامات في البيانات',pr[11])+
        '<p class="daily-note">الشركة المصنّعة: غير متوفر في البيانات.</p>';
      out+=card('product','مستحضر النهاردة',body4,'products.html?v=487&t='+encodeURIComponent(pr[0]),'صفحة المستحضر');
    }
    D.innerHTML=out;
    var dt=document.getElementById('daily-date'); if(dt) dt.textContent=dateTxt();
    var sec=document.getElementById('daily'); if(sec) sec.style.display='block';
  }).catch(function(){ var sec=document.getElementById('daily'); if(sec) sec.style.display='none'; });
})();
