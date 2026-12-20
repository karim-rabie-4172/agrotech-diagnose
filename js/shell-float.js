/* floating shell: add the «كل الصفحات» pill + keep the menu button working */
(function(){
  function build(){
    var bar=document.querySelector('header.hg .hg-bar');
    if(!bar||bar.querySelector('.sf-pill'))return;
    var hdr=document.querySelector('header.hg');
    var label=hdr.getAttribute('data-pill')||'كل الصفحات';
    var href=hdr.getAttribute('data-pill-href')||'index.html';
    var a=document.createElement('a');
    a.className='sf-pill';a.href=href;a.setAttribute('aria-label',label);
    a.innerHTML='<svg viewBox="0 0 24 24"><path d="M4 6h16M4 12h16M4 18h16"/></svg><span>'+label+'</span>';
    var menu=bar.querySelector('.hg-menu');
    if(menu&&menu.parentNode){menu.parentNode.insertBefore(a,menu.nextSibling);}
    else{bar.insertBefore(a,bar.firstChild);}
  }
  if(document.readyState!=='loading')build();else document.addEventListener('DOMContentLoaded',build);
})();
