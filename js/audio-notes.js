/* ملاحظات صوتية في الحقل — تسجيل من المتصفح وتخزين على الجهاز (IndexedDB).
   مفيش رفع لأي سيرفر، ومفيش أي بيانات بتطلع من الموبايل. */
(function(){
  var DB='agro-notes', STORE='notes', db=null;
  var rec=null, chunks=[], t0=0, timer=null, curUrl=null;

  function open(){
    return new Promise(function(res,rej){
      if(db) return res(db);
      var r=indexedDB.open(DB,1);
      r.onupgradeneeded=function(){ var d=r.result; if(!d.objectStoreNames.contains(STORE)) d.createObjectStore(STORE,{keyPath:'id'}); };
      r.onsuccess=function(){ db=r.result; res(db); };
      r.onerror=function(){ rej(r.error); };
    });
  }
  function tx(mode){ return open().then(function(d){ return d.transaction(STORE,mode).objectStore(STORE); }); }
  function put(o){ return tx('readwrite').then(function(s){ return new Promise(function(res,rej){ var q=s.put(o); q.onsuccess=function(){res(o)}; q.onerror=function(){rej(q.error)}; }); }); }
  function all(){ return tx('readonly').then(function(s){ return new Promise(function(res,rej){ var q=s.getAll(); q.onsuccess=function(){res(q.result||[])}; q.onerror=function(){rej(q.error)}; }); }); }
  function del(id){ return tx('readwrite').then(function(s){ return new Promise(function(res,rej){ var q=s.delete(id); q.onsuccess=function(){res()}; q.onerror=function(){rej(q.error)}; }); }); }

  var el=function(id){ return document.getElementById(id); };
  var pad=function(n){ return (n<10?'0':'')+n; };
  function fmt(sec){ sec=Math.max(0,Math.round(sec||0)); return pad(Math.floor(sec/60))+':'+pad(sec%60); }
  function fmtDate(ts){ try{ return new Date(ts).toLocaleString('ar-EG',{day:'numeric',month:'long',hour:'2-digit',minute:'2-digit'}); }catch(e){ return ''; } }
  function status(t){ var s=el('an-status'); if(s) s.textContent=t; }

  function fillCrops(){
    var sel=el('an-crop'); if(!sel) return;
    fetch('data/crops.json?v=346').then(function(r){return r.json()}).then(function(list){
      var seen={}, opts=['<option value="">— من غير محصول —</option>'];
      (list||[]).forEach(function(c){
        var n=(c&&c.name)||''; if(!n||seen[n]) return; seen[n]=1;
        opts.push('<option value="'+n.replace(/"/g,'&quot;')+'">'+n+'</option>');
      });
      sel.innerHTML=opts.join('');
    }).catch(function(){});
  }

  function render(){
    var box=el('an-list'); if(!box) return;
    all().then(function(list){
      list.sort(function(a,b){ return b.ts-a.ts; });
      if(!list.length){ box.innerHTML='<p class="an-empty">لسه مفيش ملاحظات.</p>'; return; }
      box.innerHTML=list.map(function(n){
        return '<div class="an-item" data-id="'+n.id+'">'
          +'<button class="an-play" type="button" data-play="'+n.id+'" aria-label="تشغيل">▶</button>'
          +'<div style="flex:1 1 auto;min-width:0"><b>'+(n.crop||'من غير محصول')+'</b>'
          +'<small>'+fmtDate(n.ts)+' · '+fmt(n.dur)+'</small>'
          +(n.note?'<small>'+n.note+'</small>':'')+'</div>'
          +'<button class="an-del" type="button" data-del="'+n.id+'">مسح</button>'
          +'<audio id="a-'+n.id+'" preload="none"></audio>'
          +'</div>';
      }).join('');
      list.forEach(function(n){ var a=document.getElementById('a-'+n.id); if(a&&n.blob) a.src=URL.createObjectURL(n.blob); });
    }).catch(function(e){ status('مش قادر أقرا الملاحظات المحفوظة: '+e); });
  }

  function stopRec(){
    if(rec && rec.state!=='inactive') rec.stop();
    if(timer){ clearInterval(timer); timer=null; }
  }

  function startRec(){
    if(!navigator.mediaDevices || !window.MediaRecorder){ status('المتصفح ده مش بيدعم التسجيل. جرّب من سفاري على آيفون أو كروم.'); return; }
    navigator.mediaDevices.getUserMedia({audio:true}).then(function(stream){
      chunks=[];
      var mime='';
      ['audio/mp4','audio/webm;codecs=opus','audio/webm'].forEach(function(m){ if(!mime && window.MediaRecorder.isTypeSupported && MediaRecorder.isTypeSupported(m)) mime=m; });
      try{ rec = mime ? new MediaRecorder(stream,{mimeType:mime}) : new MediaRecorder(stream); }catch(e){ rec=new MediaRecorder(stream); }
      t0=Date.now();
      rec.ondataavailable=function(e){ if(e.data && e.data.size) chunks.push(e.data); };
      rec.onstop=function(){
        stream.getTracks().forEach(function(t){ t.stop(); });
        var dur=(Date.now()-t0)/1000;
        var blob=new Blob(chunks,{type:(rec&&rec.mimeType)||'audio/webm'});
        var crop=el('an-crop').value, note=(el('an-note').value||'').trim();
        put({id:'n'+Date.now(), ts:Date.now(), crop:crop, note:note, dur:dur, mime:blob.type, blob:blob}).then(function(){
          el('an-note').value='';
          status('اتحفظت على جهازك ('+fmt(dur)+').');
          render();
        }).catch(function(e){ status('مش قادر أحفظ: '+e); });
        var b=el('an-rec'); if(b) b.classList.remove('on');
        el('an-rec-txt').textContent='ابدأ التسجيل';
        el('an-timer').hidden=true;
      };
      rec.start();
      var b=el('an-rec'); b.classList.add('on');
      el('an-rec-txt').textContent='اقفل التسجيل';
      var tm=el('an-timer'); tm.hidden=false; tm.textContent='00:00';
      timer=setInterval(function(){ tm.textContent=fmt((Date.now()-t0)/1000); },500);
      status('بيسجّل… اتكلم عادي، واقفل لما تخلص.');
    }).catch(function(err){
      status('محتاج إذن المايك: من إعدادات المتصفح اسمح بالميكروفون للموقع ده.'+(err&&err.name?' ('+err.name+')':''));
    });
  }

  document.addEventListener('DOMContentLoaded',function(){
    fillCrops(); render();
    var b=el('an-rec');
    if(b) b.addEventListener('click',function(){ if(rec && rec.state==='recording'){ stopRec(); } else { startRec(); } });
    var list=el('an-list');
    if(list) list.addEventListener('click',function(e){
      var p=e.target.getAttribute && e.target.getAttribute('data-play');
      var d=e.target.getAttribute && e.target.getAttribute('data-del');
      if(p){
        var a=document.getElementById('a-'+p);
        if(a){ if(curUrl){ URL.revokeObjectURL(curUrl); curUrl=null; } if(a.paused){ a.play(); e.target.textContent='❚❚'; a.onended=function(){ e.target.textContent='▶'; }; } else { a.pause(); e.target.textContent='▶'; } }
      }
      if(d){
        if(!confirm('تمسح الملاحظة دي من جهازك؟')) return;
        del(d).then(render);
      }
    });
  });
})();
