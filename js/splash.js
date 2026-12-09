(function(){
  try{ if(sessionStorage.getItem('ag-splash')) return; sessionStorage.setItem('ag-splash','1'); }catch(e){}
  var el=document.createElement('div');
  el.id='ag-splash';
  el.style.cssText='position:fixed;inset:0;z-index:9999;background:#0b2e22;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:10px;transition:opacity .3s ease;padding:20px;text-align:center;overflow:auto';
  el.innerHTML='<div style="color:#e8d9a8;font-family:inherit;font-size:15px;font-weight:700">بسم الله الرحمن الرحيم</div>'
    +'<img src="images/brand/kareem-portrait-2026.webp" alt="م. كريم ربيع" width="164" height="164" style="width:min(164px,44vh);height:auto;aspect-ratio:1;border-radius:50%;object-fit:cover;border:3px solid rgba(201,162,39,.75);box-shadow:0 10px 28px rgba(0,0,0,.45);margin-top:4px">'
    +'<div style="color:#fff;font-family:inherit;font-weight:900;font-size:22px;margin-top:4px">م. كريم ربيع</div>'
    +'<div style="color:#cfe0d4;font-family:inherit;font-size:13px;margin-top:-6px">مهندس مكافحة آفات — إنتاج نباتي</div>'
    +'<div style="display:flex;align-items:center;gap:8px;margin-top:6px">'
    +'<img src="images/brand/logo-2026-group.jpg" alt="اجرو تيك جروب" width="40" height="40" style="width:40px;height:40px;border-radius:9px;background:#fff;object-fit:contain">'
    +'<span style="color:#e8d9a8;font-family:inherit;font-weight:900;font-size:16px">اجرو تيك جروب</span></div>'
    +'<a href="tel:+201101871185" style="color:#fff;font-family:inherit;font-weight:800;font-size:14px;margin-top:2px;text-decoration:none;letter-spacing:.6px;direction:ltr;opacity:.9">01101871185</a>'
    +'<button id="ag-splash-enter" type="button" style="margin-top:14px;background:#c9a227;color:#0b2e22;border:none;border-radius:999px;padding:11px 26px;font-family:inherit;font-weight:900;font-size:15px;cursor:pointer">اضغط الدخول</button>';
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
    setTimeout(hide,1600);
    ['scroll','touchstart','wheel','keydown','pointerdown'].forEach(function(ev){
      window.addEventListener(ev,hide,{once:true,passive:true});
    });
  }
  if(document.body) mount(); else document.addEventListener('DOMContentLoaded',mount);
})();
