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
      if(navigator.sendBeacon){ navigator.sendBeacon(u); } else { fetch(u).catch(function(){}); }
    }catch(e){}
  }
  function boot(){ build(); shareBlock(); countHit(); }
  if(document.readyState==='loading') document.addEventListener('DOMContentLoaded',boot); else boot();
})();
