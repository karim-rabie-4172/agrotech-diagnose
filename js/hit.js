/* عدّاد الزوار — بيبعت زيارة واحدة لكل صفحة في الجلسة (بدون كوكيز) */
(function(){
  try{
    if(location.protocol!=='https:'&&location.hostname!=='localhost') return;
    var KEY='ag-hit';
    var p=location.pathname.split('/').pop()||'index.html';
    var seen={};
    try{ seen=JSON.parse(sessionStorage.getItem(KEY)||'{}'); }catch(e){}
    if(seen[p]) return;
    seen[p]=1;
    try{ sessionStorage.setItem(KEY,JSON.stringify(seen)); }catch(e){}
    var body=JSON.stringify({p:p});
    if(navigator.sendBeacon){
      try{ navigator.sendBeacon('/api/hit', new Blob([body],{type:'application/json'})); return; }catch(e){}
    }
    fetch('/api/hit',{method:'POST',headers:{'content-type':'application/json'},body:body,keepalive:true}).catch(function(){});
  }catch(e){}
})();
