(function(){
  var WA='https://wa.me/?text=';
  function url(){ return 'https://karim-rabie-4172.github.io/agrotech-diagnose/'+location.pathname.replace(/^\//,''); }
  function inject(){
    if(document.getElementById('ag-share')) return;
    var a=document.createElement('button');
    a.id='ag-share'; a.type='button';
    a.setAttribute('aria-label','شارك التطبيق على واتساب');
    a.innerHTML='<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="18" cy="5" r="3"/><circle cx="6" cy="12" r="3"/><circle cx="18" cy="19" r="3"/><path d="M8.6 13.5l6.8 4M15.4 6.5l-6.8 4"/></svg><span>شارك</span>';
    a.style.cssText='position:fixed;left:14px;bottom:calc(14px + env(safe-area-inset-bottom,0px));z-index:60;display:flex;align-items:center;gap:7px;background:#0b2e22;color:#fff;border:none;border-radius:999px;padding:11px 16px;font-family:inherit;font-weight:800;font-size:14px;box-shadow:0 6px 18px rgba(11,46,34,.28);cursor:pointer';
    a.addEventListener('click',function(){
      var msg='جرّب موقع أجرو تيك للتنمية الزراعية — أمراض ومبيدات ومعدلات فترة الأمان:\n'+url();
      window.open(WA+encodeURIComponent(msg),'_blank');
    });
    document.body.appendChild(a);
  }
  if(document.readyState==='loading') document.addEventListener('DOMContentLoaded',inject); else inject();
})();
