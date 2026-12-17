/* اجرو تيك — فلتر «أمراض من غير صورة» لصفحات المحاصيل: يجمّع الكروت اللي ملهاش صورة ويبيّن سبب كل واحد */
(function () {
  'use strict';
  var WHY = null;
  var TOTAL = 0;

  function norm(s) {
    return String(s == null ? '' : s).replace(/[\u064B-\u0652\u0640]/g, '')
      .replace(/[\u0623\u0625\u0622]/g, '\u0627').replace(/\u0649/g, '\u064A')
      .replace(/\u0629/g, '\u0647').replace(/\s+/g, ' ').trim();
  }

  function style() {
    if (document.getElementById('noimg-css')) return;
    var css = ''
      + '.am-noimg-btn{display:inline-flex;align-items:center;gap:8px;margin:0 0 10px 8px;padding:9px 16px;'
      + 'border-radius:999px;border:1px solid #cfd8d1;background:#fff;color:#0b2e22;font:inherit;font-weight:900;'
      + 'font-size:14px;cursor:pointer;vertical-align:middle}'
      + '.am-noimg-btn b{background:#0b2e22;color:#fff;border-radius:999px;padding:2px 9px;font-size:12px}'
      + '.am-noimg-btn[aria-pressed="true"]{background:#0b2e22;color:#fff;border-color:#0b2e22}'
      + '.am-noimg-btn[aria-pressed="true"] b{background:#c8a34a;color:#0b2e22}'
      + '.am-noimg-why{display:inline-block;margin:6px 0 2px;padding:3px 10px;border-radius:999px;'
      + 'font-size:12px;font-weight:900;border:1px solid transparent}'
      + '.am-noimg-why.searching{background:#fff4d6;color:#7a5a00;border-color:#e8cf8a}'
      + '.am-noimg-why.notfound{background:#f6e3e3;color:#8a2020;border-color:#e3b9b9}'
      + 'body.noimg-only .am-card:not(.noimg-card){display:none!important}'
      + '.noimg-note{display:none;margin:0 0 10px;font-size:13px;color:#4a5b52;font-weight:700}'
      + 'body.noimg-only .noimg-note{display:block}';
    var s = document.createElement('style');
    s.id = 'noimg-css'; s.textContent = css;
    document.head.appendChild(s);
  }

  function label(card) {
    var why = (WHY && WHY[norm(card.getAttribute('data-name'))]) || 'searching';
    var sp = document.createElement('span');
    sp.className = 'am-noimg-why ' + (why === 'notfound' ? 'notfound' : 'searching');
    sp.textContent = why === 'notfound' ? 'مفيش صورة مطابقة' : 'صورة قيد التوثيق';
    return sp;
  }

  function scan() {
    var cards = [].slice.call(document.querySelectorAll('article.am-card'));
    TOTAL = 0;
    cards.forEach(function (card) {
      var hasImg = !!card.querySelector('.am-media img');
      card.classList.toggle('noimg-card', !hasImg);
      if (hasImg) return;
      TOTAL++;
      var body = card.querySelector('.am-body') || card;
      var old = body.querySelector('.am-noimg-why');
      if (old) old.parentNode.removeChild(old);
      var h = body.querySelector('h3');
      var chip = label(card);
      if (h && h.parentNode === body) h.parentNode.insertBefore(chip, h.nextSibling);
      else body.insertBefore(chip, body.firstChild);
    });
    return TOTAL;
  }

  function applyFilter(on) {
    document.body.classList.toggle('noimg-only', on);
    [].slice.call(document.querySelectorAll('h3.am-sec-h')).forEach(function (h) {
      var g = h.nextElementSibling;
      var any = g && g.classList && g.classList.contains('am-grid') &&
        [].slice.call(g.querySelectorAll('article.am-card.noimg-card')).length > 0;
      h.hidden = on && !any;
      if (g && g.classList && g.classList.contains('am-grid')) g.hidden = on && !any;
    });
  }

  function boot() {
    var cards = document.querySelectorAll('article.am-card');
    if (!cards.length) return;
    style();
    var btn = document.createElement('button');
    btn.type = 'button';
    btn.className = 'am-noimg-btn';
    btn.setAttribute('aria-pressed', 'false');
    btn.innerHTML = '<span>أمراض من غير صورة</span> <b>0</b>';

    var anchor = document.querySelector('input.am-search') ||
      document.querySelector('h3.am-sec-h') || cards[0];
    if (anchor && anchor.parentNode) {
      if (anchor.tagName === 'INPUT') anchor.parentNode.insertBefore(btn, anchor.nextSibling);
      else anchor.parentNode.insertBefore(btn, anchor);
    }

    var note = document.createElement('p');
    note.className = 'noimg-note';
    note.textContent = 'بتبيّن دلوقتي الكروت اللي لسه من غير صورة بس — السبب مكتوب على كل كارت.';
    btn.parentNode.insertBefore(note, btn.nextSibling);

    function paint() {
      var n = scan();
      btn.querySelector('b').textContent = n;
      btn.style.display = n ? '' : 'none';
      note.hidden = !n;
    }
    paint();
    btn.addEventListener('click', function () {
      var on = btn.getAttribute('aria-pressed') !== 'true';
      btn.setAttribute('aria-pressed', on ? 'true' : 'false');
      btn.querySelector('span').textContent = on ? 'عرض كل الأمراض' : 'أمراض من غير صورة';
      applyFilter(on);
      if (on) btn.scrollIntoView({ block: 'start', behavior: 'smooth' });
    });
    if (/[?&]noimg=1/.test(location.search)) btn.click();

  }

  function start() {
    fetch('data/amrad-noimg-status.json', { cache: 'force-cache' })
      .then(function (r) { return r.json(); })
      .then(function (d) {
        WHY = {};
        (d.notfound || []).forEach(function (n) { WHY[norm(n)] = 'notfound'; });
      })
      .catch(function () { WHY = {}; })
      .then(function () { boot(); });
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start);
  else start();
})();
