/* مربعات المحاصيل: أخضر غامق شفاف + صورة المحصول على كل مربع */
(function(){
  function keyOf(href){
    if(!href) return null;
    if(href.indexOf('#')>-1) return null;
    var m=/crop-([a-z0-9-]+)\.html/.exec(href); if(m) return m[1];
    var q=/[?&]c=([a-z0-9-]+)/.exec(href); if(q) return q[1];
    return null;
  }
  function apply(){
    var chips=document.querySelectorAll('a.crop-chip[href]:not([data-cc])');
    for(var i=0;i<chips.length;i++){
      var a=chips[i];
      a.setAttribute('data-cc','1');
      if(!a.parentNode||!a.parentNode.classList||!a.parentNode.classList.contains('crop-grid')) continue;
      var k=keyOf(a.getAttribute('href'));
      if(!k) continue;
      var im=document.createElement('img');
      im.className='cc-img'; im.alt='';  im.decoding='async';
      im.src='images/heroes/'+k+'.jpg';
      im.onerror=function(){
        var p=this.parentNode;
        if(p){p.classList.remove('has-img'); if(this.parentNode===p) p.removeChild(this);}
      };
      a.classList.add('has-img');
      a.insertBefore(im,a.firstChild);
    }
  }
  function boot(){
    apply();
    try{
      var mo=new MutationObserver(function(){apply()});
      mo.observe(document.body,{childList:true,subtree:true});
    }catch(e){}
  }
  if(document.readyState==='loading') document.addEventListener('DOMContentLoaded',boot);
  else boot();
})();

/* أدوات المحصول: كارت آخر صفحة المحصول يوصّل لبرنامج التسميد والتقويم الموسمي وتقويم الرش */
(function(){
  if(window.__agroCropTools) return; window.__agroCropTools=1;
  var m=/\/crop-([a-z0-9-]+)\.html$/.exec(location.pathname);
  if(!m) return;
  var key=m[1];
  function boot(){
    if(document.querySelector('.crop-tools')) return;
    var host=document.querySelector('footer')||null;
    if(!host||!host.parentNode) return;
    var box=document.createElement('section');
    box.className='crop-tools';
    box.style.cssText='max-width:1000px;margin:26px auto 10px;padding:0 16px;font-family:Cairo,system-ui,Tahoma,sans-serif';
    var item='display:inline-block;text-decoration:none;font-weight:900;font-size:14.5px;padding:11px 18px;border-radius:999px;margin:0 0 8px 8px;border:1.5px solid rgba(11,46,34,.18)';
    box.innerHTML='<div style="border:1.5px solid rgba(11,46,34,.14);border-radius:16px;background:#fffdf6;padding:14px 16px">'
      +'<b style="display:block;font-size:17px;font-weight:900;color:#0b2e22;margin-bottom:10px">أدوات المحصول</b>'
      +'<a href="fert.html?c='+key+'" style="'+item+';background:#0b2e22;color:#f7f3e6;border-color:#0b2e22">برنامج التسميد</a>'
      +'<a href="season.html" style="'+item+';background:#fff;color:#0b2e22">التقويم الموسمي — الشهر ده</a>'
      +'<a href="calendar.html" style="'+item+';background:#fff;color:#0b2e22">تقويم الرش</a>'
      +'<a href="biocontrol.html" style="'+item+';background:#fff;color:#0b2e22">المكافحة الحيوية</a>'
      +'<a href="library.html" style="'+item+';background:#fff;color:#0b2e22">المكتبة والأدلة</a>'
      +'<span style="display:block;font-size:12px;font-weight:700;color:#5c6b62;margin-top:4px">أرقام التسميد من نشرات الإرشاد الزراعي المنشورة في المكتبة — واللي مش موجود في النشرة مكتوب «غير مذكور».</span>'
      +'</div>';
    host.parentNode.insertBefore(box,host);
  }
  if(document.readyState==='loading') document.addEventListener('DOMContentLoaded',boot); else boot();
})();
