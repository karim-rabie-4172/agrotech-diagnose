(function(){
  try{ if(sessionStorage.getItem('ag-splash')) return; sessionStorage.setItem('ag-splash','1'); }catch(e){}
  var el=document.createElement('div');
  el.id='ag-splash';
  el.style.cssText='position:fixed;inset:0;z-index:9999;background:#0b2e22;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:12px;transition:opacity .3s ease;padding:24px;text-align:center';
  el.innerHTML='<div style="color:#e8d9a8;font-family:inherit;font-size:17px;font-weight:700">بسم الله الرحمن الرحيم</div>'
    +'<img src="images/brand/logo-2026.jpg" alt="اجرو تيك جروب" width="96" height="94" style="width:96px;height:auto;filter:drop-shadow(0 6px 18px rgba(0,0,0,.35));margin-top:6px">'
    +'<div style="color:#fff;font-family:inherit;font-weight:900;font-size:26px">اجرو تيك جروب</div>'
    +'<div style="color:#cfe0d4;font-family:inherit;font-size:13.5px;margin-top:-6px">للتنمية الزراعية</div>'
    +'<img src="images/brand/kareem-face-2026.webp" alt="م. كريم ربيع" width="116" height="116" style="width:116px;height:116px;border-radius:50%;object-fit:cover;border:2px solid rgba(201,162,39,.7);margin-top:12px;box-shadow:0 8px 24px rgba(0,0,0,.4)">'
    +'<div style="color:#fff;font-family:inherit;font-weight:800;font-size:15px;margin-top:0">م. كريم ربيع</div>'
    +'<div style="color:#cfe0d4;font-family:inherit;font-size:12.5px;margin-top:-6px">مهندس مكافحة آفات</div>'
    +'<a href="tel:+201101871185" style="color:#e8d9a8;font-family:inherit;font-weight:800;font-size:14px;margin-top:-2px;text-decoration:none;letter-spacing:.6px;direction:ltr">٠١١٠١٨٧١١٨٥</a>'
    +'<button id="ag-splash-enter" type="button" style="margin-top:16px;background:#c9a227;color:#0b2e22;border:none;border-radius:999px;padding:12px 26px;font-family:inherit;font-weight:900;font-size:15px;cursor:pointer">اضغط الدخول</button>';
  var done=false;
  function hide(){
    if(done) return; done=true;
    el.style.opacity='0';
    setTimeout(function(){ if(el.parentNode) el.parentNode.removeChild(el); },320);
  }
  function mount(){
    document.body.appendChild(el);
    var btn=document.getElementById('ag-splash-enter');
    if(btn) btn.addEventListener('click',hide);
    setTimeout(hide,1200);
    ['scroll','touchstart','wheel','keydown','pointerdown'].forEach(function(ev){
      window.addEventListener(ev,hide,{once:true,passive:true});
    });
  }
  if(document.body) mount(); else document.addEventListener('DOMContentLoaded',mount);
})();
