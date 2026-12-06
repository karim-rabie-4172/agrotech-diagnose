/* محرك البحث الموحّد: تطبيع عربي/إنجليزي + مطابقة المواد الفعالة والأسماء التجارية
   من data/rates.json، وتوليد نتيجة على مستوى المادة نفسها. */
(function(){
  var cache={rates:null, ar:{}, ready:false, loading:null};

  function norm(s){
    return (s||'').toString()
      .replace(/[\u064B-\u0652\u0670\u0640]/g,'')
      .replace(/[\u0623\u0625\u0622\u0671]/g,'\u0627')
      .replace(/\u0649/g,'\u064A').replace(/\u0629/g,'\u0647')
      .replace(/\u0624/g,'\u0648').replace(/\u0626/g,'\u064A')
      .replace(/\s+/g,' ').toLowerCase().trim();
  }
  function squash(s){ return norm(s).replace(/[\s\-\/\u2013\u2014\.\,\%\u066a\(\)\[\]]+/g,''); }
  function baseKey(part){
    return norm((part||'').replace(/\d+(\.\d+)?\s*%/g,'')).replace(/[\(\)]/g,' ').replace(/\s+/g,' ').trim();
  }
  function arOf(active){
    var parts=[], all=[];
    (active||'').split('+').forEach(function(part){
      var v=cache.ar[baseKey(part)];
      if(v&&v.length){ parts.push(v[0]); v.forEach(function(a){ if(all.indexOf(a)<0) all.push(a); }); }
    });
    return {label:parts.join(' + '), all:all};
  }
  function esc(s){return (s||'').toString().replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}

  function load(){
    if(cache.ready) return Promise.resolve(cache);
    if(cache.loading) return cache.loading;
    cache.loading = Promise.all([
      fetch('data/rates.json').then(function(r){return r.json()}).catch(function(){return []}),
      fetch('data/actives-ar.json?v=1').then(function(r){return r.json()}).catch(function(){return {}})
    ]).then(function(a){
      cache.rates=a[0]||[]; cache.ar=a[1]||{}; cache.ready=true;
      cache.rates.forEach(function(r){
        var ar=arOf(r.active);
        r.__hay=[norm(r.active),squash(r.active),norm(r.trade),squash(r.trade)]
          .concat(ar.all.map(norm)).concat(ar.all.map(squash));
        r.__ar=ar.label;
        r.__weak=[norm(r.crop),norm(r.pest),squash(r.crop),squash(r.pest)];
      });
      return cache;
    });
    return cache.loading;
  }

  function scoreRow(r,t,ts){
    var best=99,i,h,hs;
    if(r.__weak){
      for(i=0;i<r.__weak.length;i++){
        h=r.__weak[i];
        if(h&&h.indexOf(t)>-1){ best=3; break; }
      }
    }
    for(i=0;i<r.__hay.length;i++){
      h=r.__hay[i]; hs=squash(h);
      if(h===t||hs===ts) return 0;
      if(h.indexOf(t)===0||(ts.length>1&&hs.indexOf(ts)===0)){ if(best>1) best=1; }
      else if(h.indexOf(t)>-1||(ts.length>1&&hs.indexOf(ts)>-1)){ if(best>2) best=2; }
    }
    return best;
  }

  /* rows matching a term, best first, deduplicated by trade+rate */
  function rows(term, limit){
    var t=norm(term), ts=squash(term), out=[], seen={};
    if(t.length<2) return out;
    (cache.rates||[]).forEach(function(r){
      var s=scoreRow(r,t,ts);
      if(s<99){
        var k=r.trade+'|'+r.rate.raw+'|'+r.crop;
        if(!seen[k]){ seen[k]=1; out.push({s:s, r:r}); }
      }
    });
    out.sort(function(a,b){ return a.s-b.s || (a.r.active<b.r.active?-1:1); });
    return out.slice(0, limit||40).map(function(x){ return x.r; });
  }

  function pdfHref(r){
    return 'pdf/'+encodeURIComponent(r.file)+(r.pdf_page? '#page='+r.pdf_page : '');
  }

  /* product-level markup: trade name, active, use, rate, PHI, source file */
  function renderRows(list, opts){
    opts=opts||{};
    if(!list.length) return '';
    var html='', cur=null, open=false;
    list.forEach(function(r){
      if(r.active!==cur){
        if(open){ html+='</div>'; open=false; }
        cur=r.active;
        html+='<div class="prod-head"><b>'+esc(r.active)+'</b>'+(r.__ar?'<span> — '+esc(r.__ar)+'</span>':'')+'</div><div class="prod-grid">';
        open=true;
      }
      html+='<div class="prod">'
        + '<div class="prod-top"><b>'+esc(r.trade)+'</b>'
        +   '<span class="prod-use">'+esc(r.crop)+' — '+esc(r.pest)+'</span></div>'
        + '<div class="prod-nums"><span>'+esc(r.rate.raw)+'</span><span>أمان '+r.phi+' يوم</span><span>ص '+esc(r.book_page)+'</span></div>'
        + '<a class="prod-src" href="'+pdfHref(r)+'" target="_blank" rel="noopener">التفصيل في الملف: '+esc(r.file)+' — صفحة '+esc(r.pdf_page)+'</a>'
        + '</div>';
    });
    if(open) html+='</div>';
    return html;
  }

  function pestsList(){
    var m={}, out=[];
    (cache.rates||[]).forEach(function(r){ if(r.pest) m[r.pest]=(m[r.pest]||0)+1; });
    Object.keys(m).forEach(function(k){ out.push({name:k,n:m[k]}); });
    return out;
  }

  window.AgroSearch={ norm:norm, squash:squash, load:load, rows:rows, renderRows:renderRows, pests:pestsList, pdfHref:pdfHref, esc:esc };
})();
