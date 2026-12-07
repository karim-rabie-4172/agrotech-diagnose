(function(){
  var KEY='ag-visits-v1';
  function load(){ try{ return JSON.parse(localStorage.getItem(KEY)||'{}'); }catch(e){ return {}; } }
  function save(d){ try{ localStorage.setItem(KEY,JSON.stringify(d)); }catch(e){} }
  var d=load();
  d.total=(d.total||0)+1;
  d.pages=d.pages||{};
  var p=location.pathname.split('/').pop()||'index.html';
  d.pages[p]=(d.pages[p]||0)+1;
  d.last=d.last||[];
  d.last.unshift({p:p,t:Date.now()});
  d.last=d.last.slice(0,20);
  save(d);
})();
