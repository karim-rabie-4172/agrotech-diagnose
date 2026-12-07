(function(){
  try{ if(sessionStorage.getItem('ag-splash')) return; sessionStorage.setItem('ag-splash','1'); }catch(e){}
  var el=document.createElement('div');
  el.id='ag-splash';
  el.style.cssText='position:fixed;inset:0;z-index:9999;background:#0b2e22;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:12px;transition:opacity .3s ease;padding:24px;text-align:center';
  el.innerHTML='<div style="color:#e8d9a8;font-family:inherit;font-size:17px;font-weight:700">بسم الله الرحمن الرحيم</div>'
    +'<img src="icons/brand/logo-emblem-sm.png" alt="أجرو تيك" width="96" height="94" style="width:96px;height:auto;filter:drop-shadow(0 6px 18px rgba(0,0,0,.35));margin-top:6px">'
    +'<div style="color:#fff;font-family:inherit;font-weight:900;font-size:26px">أجرو تيك</div>'
    +'<div style="color:#cfe0d4;font-family:inherit;font-size:13.5px;margin-top:-6px">للتنمية الزراعية</div>'
    +'<button id="ag-splash-enter" type="button" style="margin-top:16px;background:#c9a227;color:#0b2e22;border:none;border-radius:999px;padding:12px 26px;font-family:inherit;font-weight:900;font-size:15px;cursor:pointer">اضغط الدخول</button>'
    +'<div id="ag-splash-hint" style="color:#9db8a8;font-family:inherit;font-size:11.5px;min-height:14px"></div>';
  var done=false, audio=null, started=false;
  function hide(){
    if(done) return; done=true;
    el.style.opacity='0';
    setTimeout(function(){ if(el.parentNode) el.parentNode.removeChild(el); },320);
  }
  /* التشغيل: مرة واحدة بس، ولو المتصفح رفض بنسمح بمحاولة تانية عند أول لمسة */
  function startAudio(){
    if(started||!audio) return;
    started=true;
    try{
      var p=audio.play();
      if(p&&p.then){ p.then(function(){}).catch(function(){ started=false; showHint(); }); }
    }catch(e){ started=false; showHint(); }
  }
  function showHint(){
    var h=document.getElementById('ag-splash-hint');
    if(h&&!h.textContent) h.textContent='اضغط في أي مكان لتشغيل الصوت';
  }
  /* التحميل المسبق: الملف بيتحمّل كامل وبيتخزن في كاش الموقع، والتشغيل التلقائي بعد ما يبقى جاهز تمامًا */
  function preload(){
    try{
      audio=new Audio();
      audio.preload='auto';
      audio.src='audio/intro.mp3';
      window.__agIntro=audio;
      try{ audio.load(); }catch(e){}
      try{ if(window.fetch) fetch('audio/intro.mp3',{cache:'force-cache'}).catch(function(){}); }catch(e){}
      function ready(){ if(audio.readyState>=4) startAudio(); }
      audio.addEventListener('canplaythrough',ready);
      audio.addEventListener('loadeddata',ready);
      var tries=0, iv=setInterval(function(){
        if(done||started||++tries>40){ clearInterval(iv); return; }
        if(audio.readyState>=4){ clearInterval(iv); startAudio(); }
      },150);
    }catch(e){ audio=null; }
  }
  function enter(){
    startAudio();
    hide();
  }
  function mount(){
    document.body.appendChild(el);
    preload();
    var b=document.getElementById('ag-splash-enter');
    b.addEventListener('click',enter);
    /* أول لمسة في أي مكان على الشاشة تشغّل الصوت لو المتصفح رفض التشغيل التلقائي */
    el.addEventListener('pointerdown',function(){ startAudio(); },true);
    el.addEventListener('touchstart',function(){ startAudio(); },true);
  }
  if(document.body) mount(); else document.addEventListener('DOMContentLoaded',mount);
})();
