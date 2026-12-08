/* تصنيف مجموعات المقاومة (FRAC / IRAC / HRAC) لكل مادة فعالة — من القوائم الرسمية */
(function(){
  if(window.AgroGroups) return;
  var data=null, ready=false, p=null, alias={};
  function norm(s){ return String(s||'').replace(/\s+/g,' ').trim().toLowerCase() }
  function load(){
    if(p) return p;
    p=Promise.all([
      fetch('data/active-groups.json').then(function(r){ return r.json() }),
      fetch('data/active-aliases.json').then(function(r){ return r.json() }).catch(function(){ return null })
    ]).then(function(res){
      var d=res[0], al=res[1];
      data=d;
      if(al&&al.aliases) alias=al.aliases;
      ready=true; return d;
    }).catch(function(){ data={by_active:{},canonical:{}}; ready=true; return data });
    return p;
  }
  function splitActives(s){
    return String(s||'').split(/\s*\+\s*/).map(function(x){ return x.replace(/\d+(\.\d+)?\s*%/g,'').trim() }).filter(Boolean);
  }
  function forActive(activeStr){
    if(!data) return [];
    var out=[], seen={};
    splitActives(activeStr).forEach(function(a){
      var k=norm(a), c=(data.canonical||{})[k];
      var g=(data.by_active||{})[alias[k]||c||k]||[];
      g.forEach(function(x){
        var id=x.committee+' '+x.code;
        if(seen[id]) return; seen[id]=1;
        out.push({committee:x.committee, code:x.code, name:x.name, url:x.url, active:a});
      });
    });
    return out;
  }
  function label(activeStr, pestTypes){
    var g=forActive(activeStr);
    if(!g.length) return '—';
    var want={'فطريات':'FRAC','حشرات':'IRAC','أكاروسات':'IRAC','نيماتودا':'IRAC','حشائش':'HRAC'};
    var pref=[];
    (pestTypes||[]).forEach(function(t){ if(want[t]) pref.push(want[t]) });
    if(pref.length){
      var f=g.filter(function(x){ return pref.indexOf(x.committee)>-1 });
      if(f.length) g=f;
    }
    return g.map(function(x){ return x.committee+' '+x.code }).join(' · ');
  }
  function html(activeStr, pestTypes){
    var g=forActive(activeStr);
    if(!g.length) return '—';
    var want={'فطريات':'FRAC','حشرات':'IRAC','أكاروسات':'IRAC','نيماتودا':'IRAC','حشائش':'HRAC'};
    var pref=[]; (pestTypes||[]).forEach(function(t){ if(want[t]) pref.push(want[t]) });
    var sel=g;
    if(pref.length){ var f=g.filter(function(x){ return pref.indexOf(x.committee)>-1 }); if(f.length) sel=f; }
    return sel.map(function(x){
      var t=x.committee+' '+x.code+(x.name?' — '+x.name:'');
      return x.url? '<a href="'+x.url+'" target="_blank" rel="noopener" title="'+t+'">'+x.committee+' '+x.code+'</a>' : x.committee+' '+x.code;
    }).join(' · ');
  }
  window.AgroGroups={load:load, forActive:forActive, label:label, html:html,
    isReady:function(){ return ready }, keys:function(){
      var out=[]; if(!data) return out;
      Object.keys(data.by_active||{}).forEach(function(k){ (data.by_active[k]||[]).forEach(function(x){ out.push(x.committee+' '+x.code) }) });
      return out;
    }};
})();
