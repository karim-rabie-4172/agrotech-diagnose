<script>
(function(){
  var PER=12,grid=document.getElementById('cgrid'),cards=[].slice.call(grid.children),
      pager=document.getElementById('pager'),empty=document.getElementById('empty'),
      q=document.getElementById('cq'),pills=document.getElementById('pills'),
      sec='all',page=1;
  function norm(s){return (s||'').replace(/[أإآ]/g,'ا').replace(/ى/g,'ي').replace(/ة/g,'ه').replace(/\s+/g,' ').trim();}
  function match(){var t=norm(q.value);return cards.filter(function(c){
    return (sec==='all'||c.dataset.sec===sec)&&(!t||norm(c.dataset.name).indexOf(t)>-1);});}
  function render(){
    var list=match(),pages=Math.max(1,Math.ceil(list.length/PER));
    if(page>pages)page=pages;
    cards.forEach(function(c){c.style.display='none';});
    list.slice((page-1)*PER,page*PER).forEach(function(c){c.style.display='';});
    empty.style.display=list.length?'none':'block';
    pager.innerHTML='';
    if(pages>1){
      var mk=function(txt,to,dis,on){var el=document.createElement('button');el.type='button';el.textContent=txt;
        el.disabled=!!dis;if(on)el.className='on';
        el.addEventListener('click',function(){page=to;render();});return el;};
      pager.appendChild(mk('›',page-1,page===1,false));
      for(var i=1;i<=pages;i++)pager.appendChild(mk(String(i),i,false,i===page));
      pager.appendChild(mk('‹',page+1,page===pages,false));
    }
  }
  pills.addEventListener('click',function(e){var t=e.target.closest('[data-f]');if(!t)return;
    [].forEach.call(pills.children,function(x){x.classList.remove('on');});t.classList.add('on');sec=t.dataset.f;page=1;render();});
  q.addEventListener('input',function(){page=1;render();});
  render();
})();
</script>
