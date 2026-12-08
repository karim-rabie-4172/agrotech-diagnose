(function(){
  var WA='https://wa.me/?text=';
  function url(){ return 'https://karim-rabie-4172.github.io/agrotech-diagnose/'+location.pathname.replace(/^\//,''); }
  function inject(){
    if(document.getElementById('ag-share')) return;
    var a=document.createElement('button');
    a.id='ag-share'; a.type='button';
    a.setAttribute('aria-label','شارك التطبيق على واتساب');
    a.innerHTML='<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="18" cy="5" r="3"/><circle cx="6" cy="12" r="3"/><circle cx="18" cy="19" r="3"/><path d="M8.6 13.5l6.8 4M15.4 6.5l-6.8 4"/></svg><span>شارك</span>';
    a.style.cssText='position:fixed;left:12px;bottom:calc(12px + env(safe-area-inset-bottom,0px));z-index:60;display:flex;align-items:center;gap:6px;background:#0b2e22;color:#fff;border:none;border-radius:999px;padding:9px 13px;font-family:inherit;font-weight:800;font-size:13px;box-shadow:0 6px 18px rgba(11,46,34,.28);cursor:pointer;opacity:1;transition:opacity .18s ease,transform .18s ease';
    /* مساحة تحت الصفحة عشان الزرار ما يقفش على آخر سطر في المحتوى */
    try{ if(!document.getElementById('ag-share-pad')){ var pad=document.createElement('style'); pad.id='ag-share-pad'; pad.textContent='body{padding-bottom:calc(58px + env(safe-area-inset-bottom,0px))}'; document.head.appendChild(pad); } }catch(e){}
    /* يختفي وهو داخل الفوتر أو آخر الصفحة */
    function watch(){
      var foot=document.querySelector('footer');
      if(!foot||!('IntersectionObserver' in window)) return;
      var io=new IntersectionObserver(function(es){
        es.forEach(function(en){
          if(en.isIntersecting){ a.style.opacity='0'; a.style.transform='translateY(8px)'; a.style.pointerEvents='none'; }
          else { a.style.opacity='1'; a.style.transform='none'; a.style.pointerEvents='auto'; }
        });
      },{rootMargin:'0px 0px -10% 0px',threshold:0});
      io.observe(foot);
    }
    a.addEventListener('click',function(){
      var msg='جرّب موقع أجرو تيك للتنمية الزراعية — أمراض ومبيدات ومعدلات فترة الأمان:\n'+url();
      window.open(WA+encodeURIComponent(msg),'_blank');
    });
    document.body.appendChild(a);
    watch();
  }
  if(document.readyState==='loading') document.addEventListener('DOMContentLoaded',inject); else inject();
})();
