
const st={crop:'',kind:'',q:''};
function apply(){
 const cards=[...document.querySelectorAll('.card')];
 let n=0;
 cards.forEach(c=>{
  const okC=!st.crop||c.dataset.crop===st.crop;
  const okK=!st.kind||c.dataset.kind===st.kind;
  const okQ=!st.q||c.dataset.name.includes(st.q);
  const show=okC&&okK&&okQ;
  c.style.display=show?'':'none';
  if(show)n++;
 });
 document.getElementById('cnt').textContent=n+' نتيجة في الصفحة دي';
}
document.getElementById('fc').onchange=e=>{st.crop=e.target.value;apply()};
document.getElementById('fk').onchange=e=>{st.kind=e.target.value;apply()};
document.getElementById('fq').oninput=e=>{st.q=e.target.value.trim();apply()};
function openLb(src,cap){const lb=document.getElementById('lb');lb.querySelector('img').src=src;lb.querySelector('.cap').textContent=cap;lb.style.display='flex'}
document.getElementById('lb').onclick=()=>document.getElementById('lb').style.display='none';
apply();

/* فلتر المحصول من الرابط (من صفحات المحاصيل) */
(function(){var q=new URLSearchParams(location.search);var c=q.get('crop');if(c){var fc=document.getElementById('fc');if(fc){fc.value=c;if(typeof apply==='function')apply();}}})();
