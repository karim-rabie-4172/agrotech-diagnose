/* اجرو تيك جروب — طبقة التعريفات: قاموس المصطلحات + شيت الكروت */
(function(){
  var V='394';
  var S={terms:[],byId:{},cards:{},used:{},loaded:false};
  var popEl=null,curAnchor=null;

  function esc(s){return String(s==null?'':s).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}
  function reFor(t){
    var map={'ا':'[اأإآ]','أ':'[اأإآ]','إ':'[اأإآ]','آ':'[اأإآ]','ى':'[ىي]','ي':'[ىي]','ة':'[ةه]','ه':'[ةه]'};
    var src=String(t).replace(/[.*+?^${}()|[\]\\]/g,'\\$&').split('').map(function(ch){return map[ch]||ch}).join('');
    return new RegExp('(^|[^\\p{L}\\p{N}])('+src+')(?![\\p{L}\\p{N}])','u');
  }

  function load(cb){
    if(S.loaded){cb();return;}
    fetch('data/glossary.json?v='+V).then(function(r){return r.json()}).then(function(d){
      (d.terms||[]).forEach(function(t){
        S.byId[t.id]=t;
        var keys=[t.term_ar].concat(t.aliases||[]).filter(Boolean);
        keys.forEach(function(k){ S.terms.push({id:t.id,raw:k,re:reFor(k)}); });
      });
      S.terms.sort(function(a,b){return b.raw.length-a.raw.length});
      (d.cards||[]).forEach(function(c){S.cards[c.id]=c});
      S.loaded=true; cb();
    }).catch(function(){});
  }

  /* ---------- popover ---------- */
  function closePop(){ if(popEl){popEl.style.display='none';} curAnchor=null; }
  function pop(id,anchor){
    var t=S.byId[id]; if(!t||!anchor) return;
    if(!popEl){ popEl=document.createElement('div'); popEl.id='gl-pop'; popEl.setAttribute('role','dialog'); popEl.setAttribute('aria-label','تعريف المصطلح'); document.body.appendChild(popEl); }
    popEl.innerHTML='<button class="gl-x" type="button" aria-label="إغلاق">×</button>'
      +'<h4>'+esc(t.term_ar)+(t.abbr?' <span class="gl-abbr">'+esc(t.abbr)+'</span>':'')+'</h4>'
      +(t.en?'<span class="gl-en">'+esc(t.en)+'</span>':'')
      +'<div>'+esc(t.def_ar)+'</div>'
      +(t.see?'<a class="gl-more" href="'+esc(t.see)+'">'+esc(t.see_label||'اقرأ المزيد')+' ←</a>':'');
    popEl.style.display='block'; popEl.style.visibility='hidden'; popEl.style.left='8px'; popEl.style.top='8px';
    var w=popEl.offsetWidth,h=popEl.offsetHeight,r=anchor.getBoundingClientRect();
    var left=Math.min(Math.max(8,r.left+r.width/2-w/2),window.innerWidth-w-8);
    var top=r.top-h-10; if(top<8) top=Math.min(r.bottom+10,window.innerHeight-h-8);
    popEl.style.left=left+'px'; popEl.style.top=top+'px'; popEl.style.visibility='visible';
    curAnchor=anchor;
  }

  /* ---------- bottom sheet ---------- */
  var bd=null,sh=null;
  function ensureSheet(){
    if(sh) return;
    bd=document.createElement('div'); bd.id='gl-sheet-bd'; document.body.appendChild(bd);
    sh=document.createElement('div'); sh.id='gl-sheet'; sh.setAttribute('role','dialog'); sh.setAttribute('aria-modal','true'); sh.setAttribute('aria-labelledby','gl-sheet-h'); document.body.appendChild(sh);
    bd.addEventListener('click',closeSheet);
  }
  function closeSheet(){ if(!sh) return; sh.classList.remove('on'); bd.classList.remove('on'); document.body.style.overflow=''; }
  function sheet(o){
    ensureSheet();
    var links=(o.links||[]).map(function(l,i){return '<a href="'+esc(l.href)+'"'+(i?' class="alt"':'')+'>'+esc(l.label)+'</a>'}).join('');
    var body=String(o.body||'').split('\n').filter(function(x){return x.trim()}).map(function(p){return '<p>'+esc(p)+'</p>'}).join('');
    sh.innerHTML='<div class="gl-grab"></div><h3 id="gl-sheet-h">'+esc(o.title)+'</h3>'+body+(links?'<div class="gl-links">'+links+'</div>':'');
    sh.scrollTop=0;
    requestAnimationFrame(function(){sh.classList.add('on'); bd.classList.add('on')});
    document.body.style.overflow='hidden';
  }
  function openCard(id){
    load(function(){
      var c=S.cards[id];
      if(c) sheet({title:c.title_ar,body:c.body_ar,links:c.links||[]});
      else sheet({title:'تعريف',body:'التعريف مش متاح دلوقتي.',links:[]});
    });
  }

  /* ---------- term chips ---------- */
  var SKIP='script,style,noscript,textarea,input,select,option,button,a,code,pre,svg,#gl-pop,#gl-sheet,.gl-term,[data-nogloss]';
  var MAXCHIPS=40;
  function inject(root){
    var nodes=[],n,count=0;
    var w=document.createTreeWalker(root,NodeFilter.SHOW_TEXT,null);
    while((n=w.nextNode())) nodes.push(n);
    for(var i=0;i<nodes.length && count<MAXCHIPS;i++){
      var node=nodes[i], val=node.nodeValue;
      if(!val||val.trim().length<3) continue;
      var p=node.parentElement; if(!p||p.closest(SKIP)) continue;
      var best=null;
      for(var j=0;j<S.terms.length;j++){
        var t=S.terms[j]; if(S.used[t.id]) continue;
        var m=t.re.exec(val);
        if(m&&(!best||m.index<best.m.index)) best={t:t,m:m};
        if(best&&best.m.index===0&&best.m[1]==='') break;
      }
      if(!best) continue;
      var m2=best.m, start=m2.index+m2[1].length, end=start+m2[2].length;
      var frag=document.createDocumentFragment();
      if(m2.index>0) frag.appendChild(document.createTextNode(val.slice(0,m2.index)));
      if(m2[1]) frag.appendChild(document.createTextNode(m2[1]));
      var span=document.createElement('span'); span.className='gl-term'; span.appendChild(document.createTextNode(m2[2]));
      var b=document.createElement('button'); b.type='button'; b.className='gl-q'; b.setAttribute('data-gl',best.t.id);
      b.setAttribute('aria-label','تعريف مصطلح: '+(best.t.term_ar||best.t.term||best.t.term_en||m2[2])); b.setAttribute('aria-expanded','false'); b.textContent='؟';
      span.appendChild(b); frag.appendChild(span);
      if(val.length>end) frag.appendChild(document.createTextNode(val.slice(end)));
      node.parentNode.replaceChild(frag,node);
      S.used[best.t.id]=1; count++;
    }
  }
  var mo=null,timer=null;
  function pass(){
    if(mo) mo.disconnect();
    try{ inject(document.body); }catch(e){}
    if(mo) mo.observe(document.body,{childList:true,subtree:true});
  }
  function schedule(){ clearTimeout(timer); timer=setTimeout(pass,350); }

  /* ---------- events ---------- */
  document.addEventListener('click',function(e){
    var q=e.target.closest?e.target.closest('.gl-q'):null;
    if(q){ e.preventDefault(); e.stopPropagation();
      var id=q.getAttribute('data-gl');
      if(popEl&&popEl.style.display==='block'&&curAnchor===q){ closePop(); return; }
      pop(id,q); return; }
    var d=e.target.closest?e.target.closest('[data-def]'):null;
    if(d){ e.preventDefault(); e.stopPropagation(); openCard(d.getAttribute('data-def')); return; }
    if(e.target.id==='gl-sheet-bd'){ closeSheet(); return; }
    if(popEl&&popEl.style.display==='block'&&!e.target.closest('#gl-pop')) closePop();
  },true);
  document.addEventListener('keydown',function(e){
    if(e.key==='Escape'){ closePop(); closeSheet(); return; }
    if((e.key==='Enter'||e.key===' ')&&e.target.closest&&e.target.closest('[data-def]')){ e.preventDefault(); openCard(e.target.getAttribute('data-def')); }
  });
  window.addEventListener('scroll',function(){ if(popEl&&popEl.style.display==='block') closePop(); },{passive:true});

  window.AgroDefs={sheet:sheet,openCard:openCard,pop:pop,close:function(){closePop();closeSheet();}};

  function boot(){
    load(function(){
      mo=new MutationObserver(function(muts){
        for(var i=0;i<muts.length;i++){ if(muts[i].addedNodes&&muts[i].addedNodes.length){ schedule(); return; } }
      });
      pass();
    });
  }
  if(document.readyState==='loading') document.addEventListener('DOMContentLoaded',boot); else boot();
})();

/* ---- كروت سكشن قابلة للفتح والقفل (accordion) ---- */
(function(){
  if(window.__agroAcc) return; window.__agroAcc=1;
  function close(c){ c.classList.remove('open'); c.setAttribute('aria-expanded','false'); var p=c.querySelector('.acc-panel'); if(p) p.hidden=true; var k=c.querySelector('.acc-caret'); if(k) k.textContent='+'; }
  function open(c){ c.classList.add('open'); c.setAttribute('aria-expanded','true'); var p=c.querySelector('.acc-panel'); if(p) p.hidden=false; var k=c.querySelector('.acc-caret'); if(k) k.textContent='−'; }
  document.addEventListener('click',function(e){
    if(e.target.closest('.acc-open')||e.target.closest('.prod-def')) return;
    var card=e.target.closest('.acc'); if(!card) return;
    /* متلمسش لينكات ولا أكورديونات <details>: كان بيقتل الضغط على الرئيسية */
    if(e.target.closest('a[href],button,summary,details,label,input,select,textarea')) return;
    if(!card.querySelector(':scope > .acc-head')) return;
    e.preventDefault();
    var was=card.classList.contains('open');
    var grid=card.parentNode;
    if(grid) [].forEach.call(grid.children,function(c){ if(c.classList&&c.classList.contains('acc')) close(c) });
    if(!was) open(card);
  },true);
  document.addEventListener('keydown',function(e){
    if(e.key!=='Enter'&&e.key!==' ') return;
    var card=e.target.closest&&e.target.closest('.acc'); if(!card) return;
    e.preventDefault(); card.click();
  });
})();
