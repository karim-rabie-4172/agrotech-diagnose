/* ============================================================
   stray-card.js — أي نص محتوى واقع على صورة الخلفية من غير كارت
   بيتلف في كارت زجاج شفاف بنفس ستايل كروت الموقع (calc-card).
   مفيش أي كلمة بتتغير ومفيش محتوى بيتشال — تغليف بصري بس.
   ============================================================ */
(function(){
  if(window.__agroStrayCard) return; window.__agroStrayCard=1;

  var CARD='calc-card card box sec sl-row gal-card lnk cal-prod am-tr faq-item step lib-card ct-row ct-rows calc-out stat svc-card band-in thumb bk hd-dayblk dis-cta stray-card'.split(' ');
  var SKIP='hg ft pro-links ats-wrap ats-box ats-card hg-drawer ph-hero aghero page-hero pw gt-hero hero shell-top hd-drawer tb fbar drw fx-ps fx-bg hd-secbar'.split(' ');
  var TAG={H2:1,H3:1,H4:1,P:1,UL:1,OL:1,DL:1,TABLE:1,BLOCKQUOTE:1};

  function has(el,list){ for(var i=0;i<list.length;i++){ if(el.classList&&el.classList.contains(list[i])) return true; } return false; }
  function alpha(c){ var m=c.match(/rgba?\(([^)]+)\)/); if(!m) return 0; var p=m[1].split(','); return p.length>3?parseFloat(p[3]):1; }
  function lum(c){ var m=c.match(/rgba?\(([^)]+)\)/); if(!m) return 0; var p=m[1].split(','); return parseFloat(p[0])+parseFloat(p[1])+parseFloat(p[2]); }

  function stray(el){
    var txt=(el.textContent||'').trim();
    if(txt.length<8) return false;
    if(!el.offsetHeight) return false;
    var cs=getComputedStyle(el);
    if(cs.display==='none'||cs.visibility==='hidden') return false;
    if(lum(cs.color)<520) return false;
    var n=el;
    while(n&&n!==document.documentElement){
      if(n.nodeType===1){
        if(has(n,CARD)||has(n,SKIP)) return false;
        if(n.tagName==='HEADER'||n.tagName==='FOOTER'||n.tagName==='NAV') return false;
        var s=getComputedStyle(n);
        if(alpha(s.backgroundColor)>0.05) return false;
        if(s.backdropFilter&&s.backdropFilter!=='none') return false;
      }
      n=n.parentElement;
    }
    return true;
  }

  function run(){
    var all=document.querySelectorAll('h2,h3,h4,p,ul,ol,dl,table,blockquote');
    var groups=[], cur=null;
    for(var i=0;i<all.length;i++){
      var el=all[i];
      if(!TAG[el.tagName]) continue;
      if(!stray(el)){ cur=null; continue; }
      if(cur&&cur.parent===el.parentElement&&cur.last===el.previousElementSibling){ cur.items.push(el); cur.last=el; }
      else { cur={parent:el.parentElement,items:[el],last:el}; groups.push(cur); }
    }
    var made=0;
    groups.forEach(function(g){
      var p=g.parent; if(!p) return;
      var pd=getComputedStyle(p).display;
      if(pd==='flex'||pd==='grid'||pd==='inline-flex') return;
      var w=document.createElement('div');
      w.className='calc-card stray-card';
      p.insertBefore(w,g.items[0]);
      g.items.forEach(function(el){ w.appendChild(el); });
      made++;
    });
    return made;
  }

  function boot(){
    var st=document.createElement('style'); st.id='stray-card-css';
    st.textContent='.stray-card{background:rgba(6,26,19,.30)!important;border:1px solid rgba(255,255,255,.26)!important;border-radius:20px!important;padding:20px 18px!important;margin:14px 0!important;'
      +'-webkit-backdrop-filter:blur(26px) saturate(1.3)!important;backdrop-filter:blur(26px) saturate(1.3)!important;box-shadow:0 18px 44px -30px rgba(0,0,0,.75)!important}'
      +'.stray-card *{color:#e8f2ea!important;-webkit-text-fill-color:#e8f2ea!important}'
      +'.stray-card h2,.stray-card h3,.stray-card h4,.stray-card b,.stray-card strong{color:#fff!important;-webkit-text-fill-color:#fff!important}'
      +'.stray-card a{color:#eef7b0!important;-webkit-text-fill-color:#eef7b0!important}'
      +'.stray-card>h2:first-child,.stray-card>h3:first-child,.stray-card>h4:first-child{margin-top:0!important}'
      +'.stray-card>p:last-child,.stray-card>ul:last-child,.stray-card>ol:last-child{margin-bottom:0!important}';
    document.head.appendChild(st);
    var n=run();
    if(n) window.__agroStrayCards=n;
  }
  if(document.readyState==='loading') document.addEventListener('DOMContentLoaded',function(){ setTimeout(boot,600); });
  else setTimeout(boot,600);
  window.addEventListener('load',function(){ setTimeout(function(){ if(!window.__agroStrayCards) boot(); },900); });
})();
