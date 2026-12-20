/* fx-text: force readable text on glass — white on dark, dark on light */
(function(){
  function ap(sel,st){try{document.querySelectorAll(sel).forEach(function(el){for(var k in st)el.style.setProperty(k,st[k],'important')})}catch(e){}}
  function p(c){var m=c&&c.match(/rgba?\(([^)]+)\)/);if(!m)return null;var a=m[1].split(',').map(Number);return{r:a[0],g:a[1],b:a[2],a:a.length>3?a[3]:1}}
  function L(c){var f=function(v){v/=255;return v<=0.03928?v/12.92:Math.pow((v+0.055)/1.055,2.4)};return 0.2126*f(c.r)+0.7152*f(c.g)+0.0722*f(c.b)}
  function over(f,b){var a=f.a;return{r:f.r*a+b.r*(1-a),g:f.g*a+b.g*(1-a),b:f.b*a+b.b*(1-a),a:1}}
  function target(sel,bg,fg,bd){ap(sel,{'background':bg,'color':fg,'border-color':bd})}
  function named(){
    var dark='rgba(0,0,0,.32)', lite='rgba(255,255,255,.94)', bd='rgba(255,255,255,.30)';
    target('.pl',dark,'#fff',bd); target('.pl.on',lite,'#0b2e22','#fff');
    target('.gal-chip',dark,'#fff',bd); target('.gal-chip.on',lite,'#0b2e22','#fff');
    target('.gal-card',dark,'#fff','rgba(255,255,255,.22)');
    ap('.gal-card b,.gal-card span,.gal-card .t,.gal-card .t b,.gal-card .t span',{'color':'#fff'});
    ap('.gal-chip i',{'color':'rgba(255,255,255,.88)'});
    ap('.gal-chip.on i',{'color':'#20463a'});
    ap('#g-count,.ct-t i,.ct-sum i,.ct-t span i,.ct-sub,.ct-meta,.sl-meta',{'color':'#fff','opacity':'1','-webkit-text-fill-color':'#fff'});
    ap('#g-q',{'background':dark,'color':'#fff','border-color':bd});
    target('select',dark,'#fff',bd); ap('option',{'background':'#0b2e22','color':'#fff'});
    target('.allsec-btn,.secbtn,.tab,.tabs a,.tabs button',dark,'#fff',bd);
    ap('.g5nav-a,.g5nav a,.g5nav-a *',{'color':'#fff'});
    target('.chip.g,.chip.o,.chip.d,.chip.h,.chip.n',dark,'#fff',bd);
    ap('.btn-gold,.btn.btn-gold',{'background':'rgba(255,255,255,.94)','color':'#3a2c00','border-color':'#fff'});
    ap('a[style*="F4E4B6"],a[style*="f4e4b6"]',{'color':'#0B2E22'});
    ap('span[style*="C8A24A"],span[style*="c8a24a"],a[style*="C8A24A"],a[style*="c8a24a"],b[style*="C8A24A"]',{'color':'#0b2e22'});
  }
  function sweep(){
    var D={r:34,g:58,b:46,a:1};
    Array.prototype.forEach.call(document.querySelectorAll('body *'),function(el){
      if(el.closest('.hd,#hdr,header,.fx-skip'))return;
      var t=Array.prototype.filter.call(el.childNodes,function(n){return n.nodeType===3&&n.textContent.trim()}).map(function(n){return n.textContent.trim()}).join(' ');
      if(!t)return;
      var r=el.getBoundingClientRect(); if(r.width<4||r.height<4)return;
      var cs=getComputedStyle(el); if(cs.visibility==='hidden'||parseFloat(cs.opacity)<0.15)return;
      var col=p(cs.color); if(!col)return;
      var bg=D,n=el;
      while(n&&n!==document.documentElement){var b=p(getComputedStyle(n).backgroundColor); if(b&&b.a>0.06){bg=over(b,bg);break} n=n.parentElement}
      var fg=over(col,bg),l1=L(fg),l2=L(bg);
      var ratio=(Math.max(l1,l2)+0.05)/(Math.min(l1,l2)+0.05);
      if(ratio<3.0||parseFloat(cs.opacity)<0.85){var lightbg=l2>0.32;var c=lightbg?'#0b2e22':'#fff';el.style.setProperty('color',c,'important');el.style.setProperty('-webkit-text-fill-color',c,'important');if(parseFloat(cs.opacity)<0.85)el.style.setProperty('opacity','1','important')}
    });
  }
  function all(){named();sweep()}
  all();
  if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',all);
  setTimeout(all,500); setTimeout(all,1500); setTimeout(all,3000);
})();
