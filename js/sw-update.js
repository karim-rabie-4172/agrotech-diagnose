/* v473: يعرض زر تحديث لما يبقى فيه Service Worker جديد مستني */
(function(){
  if(!('serviceWorker' in navigator)) return;
  function banner(reg){
    if(document.getElementById('swup')) return;
    var d=document.createElement('div');
    d.id='swup';
    d.textContent='فيه تحديث — اضغط لتحديث';
    d.style.cssText='position:fixed;bottom:14px;left:50%;transform:translateX(-50%);z-index:99999;background:#0b2e22;color:#fff;padding:11px 18px;border-radius:999px;font:700 14px system-ui,-apple-system,Tahoma,Arial;box-shadow:0 8px 24px rgba(0,0,0,.35);cursor:pointer';
    d.addEventListener('click',function(){ try{ if(reg.waiting) reg.waiting.postMessage({type:'SKIP_WAITING'}); }catch(e){} });
    document.body.appendChild(d);
  }
  navigator.serviceWorker.addEventListener('controllerchange',function(){ location.reload(); });
  navigator.serviceWorker.getRegistration().then(function(reg){
    if(!reg) return;
    if(reg.waiting) banner(reg);
    reg.addEventListener('updatefound',function(){
      var nw=reg.installing; if(!nw) return;
      nw.addEventListener('statechange',function(){
        if(nw.state==='installed' && navigator.serviceWorker.controller) banner(reg);
      });
    });
  });
})();
