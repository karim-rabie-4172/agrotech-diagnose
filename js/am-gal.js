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
      + '.am-media{position:relative}'
      + '.am-nav{position:absolute;top:50%;transform:translateY(-50%);width:34px;height:34px;border:0;border-radius:999px;'
      + 'background:rgba(6,26,19,.55);color:#fff;font-size:20px;line-height:1;font-weight:900;cursor:pointer;'
      + 'display:flex;align-items:center;justify-content:center;padding:0;z-index:3;'
      + '-webkit-backdrop-filter:blur(8px);backdrop-filter:blur(8px)}'
      + '.am-nav:hover{background:rgba(6,26,19,.78)}'
      + '.am-nav[disabled]{opacity:0;pointer-events:none}'
      + '.am-prev{right:8px}.am-next{left:8px}'
      + '@media (max-width:640px){.am-nav{display:none}}'
      + '.am-media{touch-action:pan-y}'
      + '.am-galcount{font-size:11px;font-weight:900;color:#7a4a12;background:#fbf3dd;border:1px solid #e8d9b0;'
      + 'border-radius:999px;padding:1px 8px;margin:6px 9px 0;display:inline-block}';
    document.head.appendChild(s);
  }

  function pick(btn) {
    var card = btn.closest('.ct-row, .am-card, .fg-card');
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


  function nav(card, step) {
    var thumbs = card.querySelectorAll('.am-th');
    if (!thumbs.length) return;
    var i = 0;
    for (var k = 0; k < thumbs.length; k++) if (thumbs[k].getAttribute('aria-pressed') === 'true') i = k;
    var n = (i + step + thumbs.length) % thumbs.length;
    pick(thumbs[n]);
  }

  function wire(card) {
    if (!card || card.getAttribute('data-amnav') === '1') return;
    var media = card.querySelector('.am-media');
    var thumbs = card.querySelectorAll('.am-th');
    if (!media || thumbs.length < 2) return;
    card.setAttribute('data-amnav', '1');
    var b1 = document.createElement('button'), b2 = document.createElement('button');
    b1.className = 'am-nav am-prev'; b1.type = 'button'; b1.setAttribute('aria-label', 'الصورة السابقة'); b1.innerHTML = '&#8250;';
    b2.className = 'am-nav am-next'; b2.type = 'button'; b2.setAttribute('aria-label', 'الصورة التالية'); b2.innerHTML = '&#8249;';
    b1.addEventListener('click', function (e) { e.preventDefault(); e.stopPropagation(); nav(card, -1); });
    b2.addEventListener('click', function (e) { e.preventDefault(); e.stopPropagation(); nav(card, 1); });
    media.appendChild(b1); media.appendChild(b2);

    var x0 = null, y0 = null;
    media.addEventListener('touchstart', function (e) {
      if (e.touches.length !== 1) return;
      x0 = e.touches[0].clientX; y0 = e.touches[0].clientY;
    }, { passive: true });
    media.addEventListener('touchend', function (e) {
      if (x0 === null) return;
      var t = e.changedTouches[0];
      var dx = t.clientX - x0, dy = t.clientY - y0;
      x0 = null; y0 = null;
      if (Math.abs(dx) < 40 || Math.abs(dx) < Math.abs(dy) * 1.4) return;
      nav(card, dx > 0 ? -1 : 1);
    }, { passive: true });
  }

  function scan() {
    var medias = document.querySelectorAll('.am-media');
    for (var i = 0; i < medias.length; i++) {
      var card = medias[i].closest('.ct-row, .am-card, .fg-card') || medias[i].parentElement;
      wire(card);
    }
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', function(){ css(); scan(); });
  else { css(); scan(); }
  setTimeout(scan, 1200);
  setTimeout(scan, 3000);
})();
