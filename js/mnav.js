/* mnav: منيو الموبايل — الهيدر القديم (nv3) كان ٣ صفوف ناف بار = ٣٦٠px على الموبايل.
   الزرار بيفتح قائمة كاملة بنفس ألوان الموقع، وكل الأقسام تفضل متاحة. 2026-12-20 */
(function(){
  if(window.__agroMnav) return; window.__agroMnav=1;
  var MQ='(max-width:860px)';
  var nav=document.querySelector('.nv3');
  if(!nav) return;
  var host=document.querySelector('.shell-top')||nav.closest('header')||nav.parentElement;
  var top=host.querySelector('.hd-top')||host.querySelector('.hd')||null;

  var css=''
  +'@media (max-width:860px){'
  +'body.mn-ready .nv3{display:none !important}'
  +'body.mn-ready .hd-cta{display:none !important}'
  +'body.mn-ready .hd-under{display:none !important}'
  +'body.mn-open{overflow:hidden !important}'
  +'body.mn-open .nv3{display:block !important;position:fixed;inset:0;top:0;z-index:9998;'
  +'background:#0b2e22;color:#EAF2E1;overflow-y:auto;direction:rtl;text-align:right;'
  +'padding:18px 14px 130px;box-sizing:border-box;font-family:inherit}'
  +'body.mn-open .nv3-r{display:block !important}'
  +'body.mn-open .nv3 a{display:block !important;padding:13px 12px !important;margin:0 !important;'
  +'color:#EAF2E1 !important;font-size:15px !important;font-weight:800 !important;line-height:1.5 !important;'
  +'border:0 !important;border-bottom:1px solid rgba(255,255,255,.12) !important;border-radius:0 !important;'
  +'background:transparent !important;text-decoration:none !important;white-space:normal !important}'
  +'body.mn-open .nv3 a.on{color:#f4e4b6 !important;box-shadow:inset -3px 0 0 #c8a24a}'
  +'body.mn-open .hd-cta{display:inline-flex !important;position:fixed;z-index:9999;'
  +'inset-inline:16px;bottom:18px;justify-content:center;margin:0 !important}'
  +'body.mn-open .hd-under{display:flex !important;position:fixed;z-index:9999;'
  +'inset-inline:16px;bottom:74px;gap:6px;justify-content:center;flex-wrap:wrap;margin:0 !important}'
  +'body.mn-ready .hd-brand img{width:32px !important;height:32px !important}'  +'body.mn-ready .hd-brand b{font-size:15px !important;line-height:1.15 !important}'  +'body.mn-ready .hd-brand i{font-size:8px !important}'  +'body.mn-ready .hd-wx{padding:3px 7px !important;min-width:0 !important;gap:3px !important}'  +'body.mn-ready .hd-wx .c{display:none !important}'  +'body.mn-ready .hd-wx b{font-size:13px !important}'  +'body.mn-ready .agback{padding:0 6px !important;font-size:12px !important}'  +'#mn-btn{display:none;flex:0 0 38px;width:38px;height:38px;border-radius:50%;'
  +'border:1px solid #E3E7DA;background:#fff;color:#0b2e22;align-items:center;justify-content:center;'
  +'cursor:pointer;padding:0;margin-inline-end:6px}'
  +'body.mn-ready #mn-btn{display:inline-flex}'
  +'#mn-x{display:none}'
  +'body.mn-open #mn-x{display:grid;place-items:center;position:fixed;top:10px;left:10px;z-index:9999;'
  +'width:38px;height:38px;border-radius:12px;border:0;background:rgba(255,255,255,.16);color:#fff;'
  +'font-size:22px;line-height:1;cursor:pointer;padding:0}'
  +'}';
  var st=document.createElement('style'); st.id='mn-css'; st.textContent=css;
  (document.head||document.documentElement).appendChild(st);

  var btn=document.createElement('button');
  btn.id='mn-btn'; btn.type='button'; btn.setAttribute('aria-label','القائمة'); btn.setAttribute('aria-expanded','false');
  btn.innerHTML='<svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"><path d="M4 7h16M4 12h16M4 17h16"/></svg>';
  var x=document.createElement('button');
  x.id='mn-x'; x.type='button'; x.setAttribute('aria-label','إغلاق القائمة'); x.innerHTML='&times;';

  function close(){ document.body.classList.remove('mn-open'); btn.setAttribute('aria-expanded','false'); }
  function open(){ document.body.classList.add('mn-open'); btn.setAttribute('aria-expanded','true'); }

  function setup(){
    if(!window.matchMedia(MQ).matches){
      document.body.classList.remove('mn-ready'); document.body.classList.remove('mn-open');
      if(btn.parentNode) btn.parentNode.removeChild(btn);
      if(x.parentNode) x.parentNode.removeChild(x);
      return;
    }
    document.body.classList.add('mn-ready');
    if(!btn.parentNode){ if(top) top.insertBefore(btn, top.firstChild); else nav.parentNode.insertBefore(btn, nav); }
    if(!x.parentNode) nav.appendChild(x);
  }

  btn.addEventListener('click', function(){ if(document.body.classList.contains('mn-open')) close(); else open(); });
  x.addEventListener('click', close);
  nav.addEventListener('click', function(e){ if(e.target && e.target.closest && e.target.closest('a')) close(); });
  document.addEventListener('keydown', function(e){ if(e.key==='Escape') close(); });
  window.addEventListener('resize', function(){ setup(); });

  if(document.readyState==='loading') document.addEventListener('DOMContentLoaded', setup); else setup();
})();

/* نشر تلقائي: التغييرات بتتنشر على Cloudflare Pages من الـworkflow (deploy-pages.yml) — 2026-12-20 */

/* CI check: النشر على Cloudflare Pages فقط — 2026-12-20 */
