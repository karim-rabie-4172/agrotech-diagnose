(function(){
  try{ if(sessionStorage.getItem('ag-splash')) return; sessionStorage.setItem('ag-splash','1'); }catch(e){}

  var CSS=''
    +'#ag-splash{position:fixed;inset:0;z-index:9999;overflow:hidden;display:flex;align-items:center;justify-content:center;padding:18px;box-sizing:border-box;direction:rtl;text-align:center;font-family:inherit;transition:opacity .3s ease}'
    +'#ag-splash .ag-bg{position:absolute;inset:0;background:#0b2e22 url("images/heroes/berseem.jpg") center/cover no-repeat}'
    +'#ag-splash .ag-mango{position:absolute;inset:42% 0 0 0;background:url("images/heroes/mango.jpg") center/cover no-repeat;'
    +'-webkit-mask-image:linear-gradient(180deg,rgba(0,0,0,0),#000 34%);mask-image:linear-gradient(180deg,rgba(0,0,0,0),#000 34%)}'
    +'#ag-splash .ag-veil{position:absolute;inset:0;background:linear-gradient(180deg,rgba(6,38,26,.42),rgba(6,38,26,.50) 45%,rgba(6,38,26,.78))}'
    +'#ag-splash .ag-in{position:relative;z-index:2;width:100%;max-width:390px;display:flex;flex-direction:column;align-items:center;gap:14px}'
    +'#ag-splash .ag-row{width:100%;display:flex;justify-content:center;align-items:center}'
    +'#ag-splash .ag-bism{color:#f4e6b8;font-size:16px;font-weight:800;text-shadow:0 1px 2px rgba(0,0,0,.8),0 3px 10px rgba(0,0,0,.7)}'
    +'#ag-splash .ag-photo{width:min(196px,46vh);height:auto;aspect-ratio:1/1;border-radius:50%;object-fit:cover;display:block;'
    +'border:3px solid rgba(201,162,39,.8);box-shadow:0 12px 30px rgba(0,0,0,.5)}'
    +'#ag-splash .ag-card{width:min(320px,88vw);box-sizing:border-box;margin:0 auto;padding:14px 18px 16px;border-radius:22px;'
    +'background:radial-gradient(120% 100% at 50% 45%,rgba(6,38,26,.58),rgba(6,38,26,.26) 72%,rgba(6,38,26,.08));'
    +'display:flex;flex-direction:column;align-items:center;gap:10px}'
    +'#ag-splash .ag-name{color:#fff;font-weight:900;font-size:25px;line-height:1.25;letter-spacing:0;text-shadow:0 1px 2px rgba(0,0,0,.85),0 3px 12px rgba(0,0,0,.75)}'
    +'#ag-splash .ag-role{color:#f2faf5;font-size:15px;font-weight:800;line-height:1.55;text-shadow:0 1px 2px rgba(0,0,0,.85),0 3px 10px rgba(0,0,0,.7)}'
    +'#ag-splash .ag-lockup{display:flex;justify-content:center;align-items:center;gap:8px}'
    +'#ag-splash .ag-lockup img{width:40px;height:40px;border-radius:9px;background:#fff;object-fit:contain;display:block}'
    +'#ag-splash .ag-lockup span{color:#f4e6b8;font-weight:900;font-size:18px;line-height:1.2;text-shadow:0 2px 8px rgba(0,0,0,.6)}'
    +'#ag-splash .ag-tel{color:#fff;font-weight:900;font-size:16px;letter-spacing:.6px;direction:ltr;text-decoration:none;opacity:.95;text-shadow:0 2px 8px rgba(0,0,0,.6)}'
    +'#ag-splash .ag-corner{position:absolute;top:12px;right:12px;z-index:3;width:min(46px,13vw);height:auto;border-radius:10px;background:#fff;object-fit:contain;display:block;box-shadow:0 4px 12px rgba(0,0,0,.25)}'
    +'@media(max-width:360px){#ag-splash .ag-role{font-size:13.5px}#ag-splash .ag-name{font-size:23px}#ag-splash .ag-tel{font-size:15px}}'
    +'#ag-splash .ag-btn{background:#c9a227;color:#0b2e22;border:none;border-radius:999px;padding:11px 26px;font-family:inherit;font-weight:900;font-size:15px;cursor:pointer;box-shadow:0 8px 20px rgba(0,0,0,.35)}';

  var el=document.createElement('div');
  el.id='ag-splash';
  el.innerHTML='<div class="ag-bg"></div><div class="ag-mango"></div><div class="ag-veil"></div>'
    +'<img class="ag-corner" src="images/brand/logo-2026-group.jpg" alt="اجرو تيك جروب" width="46" height="46">'
    +'<div class="ag-in">'
    +'<div class="ag-row ag-bism">بسم الله الرحمن الرحيم</div>'
    +'<div class="ag-row"><img class="ag-photo" src="images/brand/kareem-portrait-2026b.webp" alt="م. كريم ربيع" width="196" height="196"></div>'
    +'<div class="ag-card">'
    +'<div class="ag-name">م. كريم ربيع</div>'
    +'<div class="ag-role">مهندس مكافحة آفات — إنتاج نباتي</div>'
    +'<div class="ag-lockup"><img src="images/brand/logo-2026-group.jpg" alt="اجرو تيك جروب" width="40" height="40"><span>اجرو تيك جروب</span></div>'
    +'<a class="ag-tel" href="tel:+201101871185">01101871185</a>'
    +'</div>'
    +'<div class="ag-row"><button id="ag-splash-enter" class="ag-btn" type="button">اضغط الدخول</button></div>'
    +'</div>';

  var done=false;
  function hide(){
    if(done) return; done=true;
    el.style.opacity='0';
    setTimeout(function(){ if(el.parentNode) el.parentNode.removeChild(el); },320);
  }
  function mount(){
    var st=document.createElement('style');
    st.id='ag-splash-css';
    st.textContent=CSS;
    document.head.appendChild(st);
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
