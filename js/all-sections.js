/* زرار «الجميع» في آخر كل صفحة — بيفتح صفحة كل أقسام الموقع */
(function () {
  if (window.__agroAllSections) return;
  window.__agroAllSections = 1;
  var HREF = (location.pathname.indexOf('/en/') > -1) ? '../sections.html' : 'sections.html';

  function build() {
    if (document.querySelector('.allsec-wrap')) return;
    var wrap = document.createElement('div');
    wrap.className = 'allsec-wrap';
    wrap.innerHTML = '<a class="allsec-btn" href="' + HREF + '">الجميع</a>'
      + '<span class="allsec-hint">كل أقسام الموقع في صفحة واحدة</span>';
    var st = document.createElement('style');
    st.textContent = '.allsec-wrap{display:block;text-align:center;margin:26px auto 18px;padding:0 16px;max-width:560px}'
      + '.allsec-btn{display:block;background:linear-gradient(180deg,#c8a24a,#a9832f);color:#1d1503;font-family:inherit;'
      + 'font-weight:900;font-size:19px;border-radius:16px;padding:16px 20px;text-decoration:none;'
      + 'box-shadow:0 6px 18px rgba(0,0,0,.22);border:1px solid #e2c374}'
      + '.allsec-btn:active{transform:scale(.985)}'
      + '.allsec-hint{display:block;margin-top:7px;font-size:12.5px;color:#6b7a70;font-weight:700}';
    document.head.appendChild(st);
    var foot = document.querySelector('footer');
    if (foot && foot.parentNode) foot.parentNode.insertBefore(wrap, foot);
    else document.body.appendChild(wrap);
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', build);
  else build();
})();
