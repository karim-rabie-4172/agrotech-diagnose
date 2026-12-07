(function(){
  try{ if(sessionStorage.getItem('ag-splash')) return; sessionStorage.setItem('ag-splash','1'); }catch(e){}
  var el=document.createElement('div');
  el.id='ag-splash';
  el.style.cssText='position:fixed;inset:0;z-index:9999;background:#0b2e22;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:14px;transition:opacity .32s ease';
  el.innerHTML='<div style="color:#e8d9a8;font-family:inherit;font-size:17px;margin-bottom:6px;font-weight:700">بسم الله الرحمن الرحيم</div><img src="icons/brand/logo-emblem-sm.png" alt="أجرو تيك" width="96" height="94" style="width:96px;height:auto;filter:drop-shadow(0 6px 18px rgba(0,0,0,.35))">'
    +'<div style="color:#fff;font-family:inherit;font-weight:900;font-size:26px;letter-spacing:.5px">أجرو تيك</div>'
    +'<div style="color:#cfe0d4;font-family:inherit;font-size:13.5px">للتنمية الزراعية</div>';
  function mount(){ document.body.appendChild(el); setTimeout(hide,900); }
  function hide(){ el.style.opacity='0'; setTimeout(function(){ if(el.parentNode) el.parentNode.removeChild(el); },340); }
  if(document.body) mount(); else document.addEventListener('DOMContentLoaded',mount);
})();
