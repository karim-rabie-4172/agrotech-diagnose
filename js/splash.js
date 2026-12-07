(function(){
  try{ if(sessionStorage.getItem('ag-splash')) return; sessionStorage.setItem('ag-splash','1'); }catch(e){}
  var el=document.createElement('div');
  el.id='ag-splash';
  el.style.cssText='position:fixed;inset:0;z-index:9999;background:#0b2e22;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:12px;transition:opacity .3s ease;padding:24px;text-align:center';
  el.innerHTML='<div style="color:#e8d9a8;font-family:inherit;font-size:17px;font-weight:700">بسم الله الرحمن الرحيم</div>'
    +'<img src="icons/brand/logo-emblem-sm.png" alt="أجرو تيك" width="96" height="94" style="width:96px;height:auto;filter:drop-shadow(0 6px 18px rgba(0,0,0,.35));margin-top:6px">'
    +'<div style="color:#fff;font-family:inherit;font-weight:900;font-size:26px">أجرو تيك</div>'
    +'<div style="color:#cfe0d4;font-family:inherit;font-size:13.5px;margin-top:-6px">للتنمية الزراعية</div>'
    +'<button id="ag-splash-enter" type="button" style="margin-top:16px;background:#c9a227;color:#0b2e22;border:none;border-radius:999px;padding:12px 26px;font-family:inherit;font-weight:900;font-size:15px;cursor:pointer;display:none">دوس للدخول</button>';
  var done=false, audio=null, timer=null;
  function hide(){
    if(done) return; done=true;
    if(timer) clearTimeout(timer);
    el.style.opacity='0';
    setTimeout(function(){ if(el.parentNode) el.parentNode.removeChild(el); },320);
  }
  function tryAudio(){
    try{
      audio=new Audio('audio/intro.mp3');
      audio.preload='auto'; window.__agIntro=audio;
      audio.addEventListener('error',function(){ if(!done) setTimeout(hide,900); });
      audio.addEventListener('canplaythrough',showButton);
      audio.addEventListener('loadedmetadata',showButton);
      var p=audio.play();
      if(p&&p.then){ p.then(function(){ setTimeout(hide,1600); }).catch(function(){ showButton(); }); }
      else { setTimeout(hide,1600); }
    }catch(e){ hide(); }
  }
  function showButton(){
    var b=document.getElementById('ag-splash-enter');
    if(!b||done) return;
    b.style.display='inline-block';
    b.addEventListener('click',function(){
      try{ if(audio){ audio.play().catch(function(){}); } }catch(e){}
      hide();
    });
    if(!timer) timer=setTimeout(hide,3200);
  }
  function mount(){ document.body.appendChild(el); tryAudio(); }
  if(document.body) mount(); else document.addEventListener('DOMContentLoaded',mount);
})();
