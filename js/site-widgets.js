/* عناصر مشتركة في كل الصفحات: زرار واتساب عائم */
(function(){
  if(window.__agroWidgets) return; window.__agroWidgets=1;
  var PHONE='201101871185';
  function pageName(){
    var t=(document.title||'').split('|')[0].trim();
    if(!t) t=document.body.getAttribute('data-page')||'الموقع';
    return t;
  }
  function waHref(){
    var msg='مرحبًا، جاي من صفحة «'+pageName()+'» على موقع اجرو تيك جروب، وعايز أسأل عن: ';
    return 'https://wa.me/'+PHONE+'?text='+encodeURIComponent(msg);
  }
  function build(){
    if(document.querySelector('.wa-float')) return;
    var a=document.createElement('a');
    a.className='wa-float';
    a.href=waHref();
    a.target='_blank';
    a.rel='noopener';
    a.setAttribute('aria-label','تواصل معنا على واتساب');
    a.innerHTML='<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M21 11.5a8.5 8.5 0 0 1-12.6 7.4L3 20.5l1.7-5.2A8.5 8.5 0 1 1 21 11.5z"/><path d="M8.6 9.1c.3 2.4 2.1 4.2 4.5 4.5l1.1-1.2 1.9.8-.4 1.6c-3.6.5-6.9-2.8-6.4-6.4l1.6-.4.8 1.9z"/></svg><span>واتساب</span>';
    a.addEventListener('click',function(){ a.href=waHref(); });
    document.body.appendChild(a);
  }

  /* ---- زرار مشاركة (واتساب + Web Share API) في صفحات المحصول/المرض/الآفة ---- */
  function shareBlock(){
    if(!document.body.hasAttribute('data-share')) return;
    if(document.querySelector('.share-bar')) return;
    function titleNow(){ return (document.title||'').split('|')[0].trim()||'اجرو تيك جروب'; }
    var url=location.href.split('#')[0];
    var bar=document.createElement('div');
    bar.className='share-bar';
    bar.innerHTML='<span class="share-label">شارك الصفحة:</span>'
      +'<a class="share-btn share-wa" href="#" target="_blank" rel="noopener" aria-label="مشاركة على واتساب">'
      +'<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M21 11.5a8.5 8.5 0 0 1-12.6 7.4L3 20.5l1.7-5.2A8.5 8.5 0 1 1 21 11.5z"/><path d="M8.6 9.1c.3 2.4 2.1 4.2 4.5 4.5l1.1-1.2 1.9.8-.4 1.6c-3.6.5-6.9-2.8-6.4-6.4l1.6-.4.8 1.9z"/></svg>واتساب</a>'
      +'<button type="button" class="share-btn share-more" aria-label="مشاركة">مشاركة</button>';
    var wa=bar.querySelector('.share-wa'), more=bar.querySelector('.share-more');
    function link(){ wa.href='https://wa.me/?text='+encodeURIComponent(titleNow()+' — اجرو تيك جروب\n'+url); }
    link();
    wa.addEventListener('click',link);
    if(navigator.share){
      more.addEventListener('click',function(){
        var t=titleNow();
        navigator.share({title:t,text:t,url:url}).catch(function(){});
      });
    } else {
      more.hidden=true;
    }
    var hero=document.querySelector('.page-hero')||document.querySelector('h1');
    if(hero&&hero.parentNode){ hero.parentNode.insertBefore(bar,hero.nextSibling); }
    else document.body.insertBefore(bar,document.body.firstChild);
  }
  /* عدّاد زيارات بسيط: خدمة عدّاد خارجية مجانية بدون تسجيل — بيبدأ العد من يوم التركيب */
  function countHit(){
    try{
      var f=(location.pathname.split('/').pop()||'').replace(/\.html$/,'');
      if(!f || f.indexOf('agrotech-diagnose')>-1) f='index';
      if(f==='' ) f='index';
      var u='https://abacus.jasoncameron.dev/hit/agrotech-karim-4172/'+encodeURIComponent(f);
      fetch(u,{mode:'cors',cache:'no-store'}).catch(function(){});
    }catch(e){}
  }
  function boot(){ build(); shareBlock(); countHit(); }
  if(document.readyState==='loading') document.addEventListener('DOMContentLoaded',boot); else boot();
})();

/* ===== وضع بدون إنترنت: شريط تنبيه + تنزيل الموقع للاستخدام في الحقل ===== */
(function(){
  var btn=document.getElementById('offline-dl');
  if(!btn) return;
  var out=document.getElementById('offline-dl-out');
  function say(t){ if(out) out.textContent=t; }
  btn.addEventListener('click',function(){
    if(!('serviceWorker' in navigator) || !navigator.serviceWorker.controller){
      say('المتصفح ده مش بيدعم التخزين بدون إنترنت، أو الصفحة لسه بتحمّل. جرّب تحديث الصفحة.');
      return;
    }
    btn.disabled=true; say('بيتم تنزيل الموقع للاستخدام بدون إنترنت…');
    navigator.serviceWorker.addEventListener('message',function(e){
      var d=e.data||{};
      if(d.type==='WARM_PROGRESS'){
        say('بيتم التنزيل: '+d.done+' من '+d.total+(d.failed?' (فشل '+d.failed+')':''));
        if(d.done>=d.total){
          btn.disabled=false;
          say('تم. الموقع دلوقتي بيفتح من غير إنترنت على الجهاز ده ('+(d.failed? d.total-d.failed+' ملف':'كل الملفات')+').');
        }
      }
    });
    navigator.serviceWorker.controller.postMessage({type:'WARM'});
  });
})();

/* حالة الاتصال: بيّن للمستخدم إنه أوفلاين، وآخر تحديث للنسخة المحفوظة */
(function(){
  var KEY='agrotech-last-sync';
  function fmt(ts){
    try{
      var d=new Date(Number(ts));
      if(isNaN(d.getTime())) return '';
      var p=function(n){return (n<10?'0':'')+n};
      return p(d.getDate())+'/'+p(d.getMonth()+1)+'/'+d.getFullYear()+' — '+p(d.getHours())+':'+p(d.getMinutes());
    }catch(e){ return ''; }
  }
  function lastSync(){ try{ return localStorage.getItem(KEY)||''; }catch(e){ return ''; } }
  function markSync(){ try{ localStorage.setItem(KEY,String(Date.now())); }catch(e){} }
  if(navigator.onLine) markSync();
  var bar=null;
  function show(){
    if(bar) return;
    var ts=lastSync();
    bar=document.createElement('div');
    bar.id='offline-bar';
    bar.setAttribute('role','status');
    bar.style.cssText='position:fixed;top:0;right:0;left:0;z-index:99999;background:#7a2e12;color:#fff;font-family:inherit;font-size:12.5px;line-height:1.5;padding:7px 12px;text-align:center;box-shadow:0 2px 8px rgba(0,0,0,.2)';
    bar.textContent='أوفلاين — بتشتغل من نسخة محفوظة على الجهاز'+(ts?(' · آخر تحديث: '+fmt(ts)):' · مفيش تحديث مسجّل');
    document.body.appendChild(bar);
    document.body.style.paddingTop=bar.offsetHeight+'px';
  }
  function hide(){ if(bar){ bar.parentNode.removeChild(bar); bar=null; document.body.style.paddingTop=''; } }
  function sync(){ if(navigator.onLine){ markSync(); hide(); } else { show(); } }
  window.addEventListener('online',sync);
  window.addEventListener('offline',sync);
  if(document.readyState==='loading') document.addEventListener('DOMContentLoaded',sync); else sync();
})();

/* عرض المعدلات: تحويل الأرقام لعربي-هندي بدون أي تغيير في اتجاه النص */
(function(){
  if(window.__rateLtr) return; window.__rateLtr=1;
  var RE=/\d+(?:[.,]\d+)?\s*(?:سم3|سم|جم|جرام|كجم|مل|لتر|فدان|طن|جورة)/;
  var SKIP={SCRIPT:1,STYLE:1,TEXTAREA:1,INPUT:1,OPTION:1};
  function ar(s){ return s.replace(/[0-9]/g,function(d){ return '٠١٢٣٤٥٦٧٨٩'[+d]; }); }
  function fixNode(node){
    var t=node.nodeValue;
    if(!t || t.length>600 || !/\d/.test(t) || !RE.test(t)) return;
    var p=node.parentNode;
    if(!p || SKIP[p.nodeName]) return;
    node.nodeValue=ar(t);
  }
  function run(root){
    try{
      var w=document.createTreeWalker(root||document.body,NodeFilter.SHOW_TEXT,null,false);
      var batch=[],n;
      while((n=w.nextNode())) batch.push(n);
      for(var i=0;i<batch.length;i++) fixNode(batch[i]);
    }catch(e){}
  }
  function boot(){ run(document.body); }
  if(document.readyState==='loading') document.addEventListener('DOMContentLoaded',boot); else boot();
  var t=null;
  try{
    new MutationObserver(function(){ clearTimeout(t); t=setTimeout(boot,400); }).observe(document.documentElement,{childList:true,subtree:true});
  }catch(e){}
})();

/* أدوات المحصول: كارت واحد آخر صفحة المحصول يوصّل لبرنامج التسميد والتقويم الموسمي وتقويم الرش */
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
      +'<a href="library.html" style="'+item+';background:#fff;color:#0b2e22">المكتبة والأدلة</a>'
      +'<span style="display:block;font-size:12px;font-weight:700;color:#5c6b62;margin-top:4px">أرقام التسميد من نشرات الإرشاد الزراعي المنشورة في المكتبة — واللي مش موجود في النشرة مكتوب «غير مذكور».</span>'
      +'</div>';
    host.parentNode.insertBefore(box,host);
  }
  if(document.readyState==='loading') document.addEventListener('DOMContentLoaded',boot); else boot();
})();
