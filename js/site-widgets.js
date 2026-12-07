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
    var msg='مرحبًا، جاي من صفحة «'+pageName()+'» على موقع أجرو تك، وعايز أسأل عن: ';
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
    function titleNow(){ return (document.title||'').split('|')[0].trim()||'أجرو تك'; }
    var url=location.href.split('#')[0];
    var bar=document.createElement('div');
    bar.className='share-bar';
    bar.innerHTML='<span class="share-label">شارك الصفحة:</span>'
      +'<a class="share-btn share-wa" href="#" target="_blank" rel="noopener" aria-label="مشاركة على واتساب">'
      +'<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M21 11.5a8.5 8.5 0 0 1-12.6 7.4L3 20.5l1.7-5.2A8.5 8.5 0 1 1 21 11.5z"/><path d="M8.6 9.1c.3 2.4 2.1 4.2 4.5 4.5l1.1-1.2 1.9.8-.4 1.6c-3.6.5-6.9-2.8-6.4-6.4l1.6-.4.8 1.9z"/></svg>واتساب</a>'
      +'<button type="button" class="share-btn share-more" aria-label="مشاركة">مشاركة</button>';
    var wa=bar.querySelector('.share-wa'), more=bar.querySelector('.share-more');
    function link(){ wa.href='https://wa.me/?text='+encodeURIComponent(titleNow()+' — أجرو تك\n'+url); }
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

/* عرض المعدلات: عزل اتجاهي + أرقام عربي-هندي عشان المعدل يتقرا صح على الموبايل */
(function(){
  if(window.__rateLtr) return; window.__rateLtr=1;
  var RE=/\d+(?:[.,]\d+)?\s*(?:سم3|سم|جم|جرام|كجم|مل|لتر|فدان|طن|جورة)(?:\s*\/\s*[\d.,]+\s*(?:لتر\s*ماء|فدان|كجم\s*تقاوي|كجم\s*درنات|تقاوي|جورة))?/g;
  var SKIP={SCRIPT:1,STYLE:1,TEXTAREA:1,INPUT:1,OPTION:1,BDI:1};
  function ar(s){ return s.replace(/[0-9]/g,function(d){ return '٠١٢٣٤٥٦٧٨٩'[+d]; }); }
  function fixNode(node){
    var t=node.nodeValue;
    if(!t || t.length>600 || !/\d/.test(t)) return;
    RE.lastIndex=0;
    if(!RE.test(t)) return;
    var p=node.parentNode;
    if(!p || SKIP[p.nodeName] || (p.closest && p.closest('bdi.rate-ltr,script,style'))) return;
    RE.lastIndex=0;
    var frag=document.createDocumentFragment(), last=0, m;
    while((m=RE.exec(t))){
      if(m.index>last) frag.appendChild(document.createTextNode(t.slice(last,m.index)));
      var b=document.createElement('bdi');
      b.className='rate-ltr'; b.setAttribute('dir','ltr');
      b.style.unicodeBidi='isolate';
      b.textContent=ar(m[0]);
      frag.appendChild(b);
      last=m.index+m[0].length;
    }
    if(!frag.childNodes.length) return;
    if(last<t.length) frag.appendChild(document.createTextNode(t.slice(last)));
    p.replaceChild(frag,node);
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
