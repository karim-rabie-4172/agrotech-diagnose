/* الهيدر الزجاجي:
   - الشرائط التلاتة (دليل المحاصيل / الأمراض والآفات / النسخة الاحترافية) جوه الهيدر
     في مكان درجة الحرارة، في سطر واحد وحجم صغير.
   - درجة الحرارة تنزل تحت الهيدر في مكان الشرائط، جوه سطر البحث الرفيع.
   - زرار الرجوع يبقى جنب زرار البحث بالظبط.
*/
(function(){
  if(window.__hgSwap2) return; window.__hgSwap2=1;

  var CHIPS='<a href="crops-pro.html">دليل المحاصيل</a>'
           +'<a href="amrad-pro.html">الأمراض والآفات</a>'
           +'<a class="gold" href="library-pro.html">النسخة الاحترافية</a>';


  var CSS=''
  +'.ats-wrap{padding:4px 12px 6px!important;margin:0!important;display:flex!important;align-items:center!important;gap:8px!important;background:transparent!important;border:0!important;box-shadow:none!important}'
  +'.ats-card{display:flex!important;align-items:center!important;gap:6px!important;min-height:36px!important;height:38px!important;max-width:980px!important;margin:0 auto!important;padding:2px 6px!important;border-radius:11px!important;background:rgba(6,26,19,.46)!important;border:1px solid rgba(255,255,255,.24)!important;-webkit-backdrop-filter:blur(16px) saturate(120%)!important;backdrop-filter:blur(16px) saturate(120%)!important;box-shadow:0 12px 30px -24px rgba(0,0,0,.8),inset 0 1px 0 rgba(255,255,255,.18)!important}'
  +'.ats-lbl{display:none!important}'
  +'.ats-f{flex:1 1 auto!important;min-width:0!important;display:flex!important;align-items:center!important;gap:5px!important;background:transparent!important;border:0!important;padding:0!important;box-shadow:none!important;border-radius:0!important}'
  +'.ats-f input{padding:5px 3px!important;font-size:13.5px!important;line-height:1.2!important;color:#fff!important;background:transparent!important;border:0!important}'
  +'.ats-f input::placeholder{color:rgba(255,255,255,.82)!important}'
  +'.ats-ic{color:#F3DCA4!important;font-size:14px!important}'
  +'.ats-go{padding:6px 13px!important;font-size:12px!important;border-radius:8px!important;text-shadow:none!important}'
  +'.ats-card .hg-temp{display:inline-flex!important;align-items:center!important;justify-content:center!important;min-width:46px!important;height:28px!important;padding:0 8px!important;border-radius:9px!important;font-family:inherit!important;font-size:11.5px!important;font-weight:900!important;line-height:1!important;text-decoration:none!important;color:#fff!important;text-shadow:none!important;flex:0 0 auto!important;background:rgba(6,26,19,.55)!important;border:1px solid rgba(255,255,255,.26)!important;overflow:visible!important;margin-inline-end:2px!important}'
  +'@media(max-width:560px){.ats-wrap{padding:2px 8px 4px!important;gap:6px!important}.ats-card{height:34px!important;min-height:34px!important;border-radius:10px!important}.ats-f input{font-size:13px!important}.ats-go{padding:5px 10px!important;font-size:11.5px!important}.ats-card .hg-temp{min-width:40px!important;height:26px!important;font-size:11px!important;padding:0 6px!important}}';
  function ensureCSS(){ var old=document.getElementById('gx-ats-css');
    if(old){ document.head.appendChild(old); return; }
    var st=document.createElement('style'); st.id='gx-ats-css'; st.textContent=CSS; document.head.appendChild(st); }


  /* الشرائط تتزق على الشمال وتتحاذى مع حد شريط البحث */
  function alignDirs(dirs){
    var card=document.querySelector('.ats-card');
    if(!card){ return; }
    if(window.innerWidth>=700){
      var cr=card.getBoundingClientRect(), dr=dirs.getBoundingClientRect();
      var off=Math.max(0,Math.round(cr.left-dr.left));
      dirs.style.paddingLeft=off+'px'; dirs.style.paddingRight='0';
    } else {
      dirs.style.paddingLeft=''; dirs.style.paddingRight='';
    }
  }
  var rt=null;
  window.addEventListener('resize',function(){ clearTimeout(rt); rt=setTimeout(function(){ var d=document.querySelector('.hg-dirs'); if(d) alignDirs(d); },150); });
  function go(){
    ensureCSS();
    var hg=document.querySelector('header.hg');
    if(!hg) return;
    var bar=hg.querySelector('.hg-bar')||hg;
    var tools=bar.querySelector('.hg-tools');

    /* 1) الشرائط جوه الهيدر */
    var dirs=document.querySelector('.hg-dirs')||bar.querySelector('.hg-dirs');
    if(!dirs){
      dirs=document.createElement('div');
      dirs.className='hg-dirs';
      dirs.setAttribute('aria-label','الأقسام الرئيسية');
      dirs.innerHTML=CHIPS;
    }
    /* الشرائط تحت شريط البحث بالظبط، مش جوه الهيدر */
    var anchor=document.querySelector('.ats-wrap')||document.querySelector('.hg-sub')||hg;
    if(dirs.previousElementSibling!==anchor){
      anchor.parentNode.insertBefore(dirs,anchor.nextSibling);
    }
    alignDirs(dirs);
    var pc=document.querySelector('.pro-chips');
    if(pc&&pc.parentNode) pc.parentNode.removeChild(pc);

    /* 2) درجة الحرارة تحت الهيدر مكان الشرائط */
    var temp=document.querySelector('header.hg .hg-temp')||document.querySelector('.hg-temp');
    if(temp){
      var target=document.querySelector('.ats-card')
              || document.querySelector('.cp-search,.hp-searchwrap,.cc-topwrap')
              || document.querySelector('[data-ats="1"]');
      if(target&&target.parentNode){
        target.insertBefore(temp,target.firstChild);
      }else{
        var host=hg.parentNode.querySelector('.hg-sub');
        if(!host){ host=document.createElement('div'); host.className='hg-sub'; hg.parentNode.insertBefore(host,hg.nextSibling); }
        host.insertBefore(temp,host.firstChild);
      }
    }

    /* 3) الرجوع جنب البحث */
    var search=tools?tools.querySelector('.hg-ic[href*="search"]'):null;
    var back=document.querySelector('.hg-mini.hg-back');
    if(back&&search&&back.parentNode===tools&&back.nextElementSibling!==search){
      tools.insertBefore(back,search);
    }

    document.documentElement.style.setProperty('--ats-top',Math.round(hg.getBoundingClientRect().bottom)+'px');
  }

  function boot(){ go(); setTimeout(go,200); setTimeout(go,700); setTimeout(go,1500); }
  if(document.readyState==='loading') document.addEventListener('DOMContentLoaded',boot);
  else boot();
  window.addEventListener('load',boot);
})();
