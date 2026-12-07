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
  if(document.readyState==='loading') document.addEventListener('DOMContentLoaded',build); else build();
})();
