/* أجروتك — جاليري صور الكارت: الصورة الرئيسية + صور مصغّرة، وكريدت كل صورة يظهر معاها */
(function () {
  'use strict';
  function css() {
    if (document.getElementById('amgal-css')) return;
    var s = document.createElement('style');
    s.id = 'amgal-css';
    s.textContent = ''
      + '.am-thumbs{display:flex;gap:5px;flex-wrap:wrap;padding:7px 9px 0}'
      + '.am-th{width:52px;height:40px;padding:0;border:2px solid #dcd7c6;border-radius:8px;overflow:hidden;'
      + 'background:#f2efe4;cursor:pointer;flex:0 0 auto}'
      + '.am-th[aria-pressed="true"]{border-color:#c8a34a;box-shadow:0 0 0 1px #c8a34a inset}'
      + '.am-th img{display:block;width:100%;height:100%;object-fit:cover}'
      + '.am-src{transition:opacity .15s}'
      + '.am-galcount{font-size:11px;font-weight:900;color:#7a4a12;background:#fbf3dd;border:1px solid #e8d9b0;'
      + 'border-radius:999px;padding:1px 8px;margin:6px 9px 0;display:inline-block}';
    document.head.appendChild(s);
  }

  function pick(btn) {
    var card = btn.closest('.am-card, .fg-card');
    if (!card) return;
    var mainBtn = card.querySelector('.am-media .am-z') || card.querySelector('.fg-media button');
    var main = card.querySelector('.am-main');
    if (!main) return;
    var src = btn.getAttribute('data-src') || '';
    var full = btn.getAttribute('data-full') || src;
    var credit = btn.getAttribute('data-credit') || '';
    main.src = src;
    if (mainBtn) mainBtn.setAttribute('data-full', full);
    var line = card.querySelector('.am-src');
    if (line && credit) line.textContent = credit;
    var thumbs = card.querySelectorAll('.am-th');
    for (var i = 0; i < thumbs.length; i++) thumbs[i].setAttribute('aria-pressed', thumbs[i] === btn ? 'true' : 'false');
  }

  document.addEventListener('click', function (e) {
    var b = e.target.closest ? e.target.closest('.am-th') : null;
    if (!b) return;
    e.preventDefault();
    pick(b);
  });

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', css);
  else css();
})();
