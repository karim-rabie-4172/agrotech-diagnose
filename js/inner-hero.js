/* غرسة | الهيرو الداخلي — يفرض الزجاج والقيم inline عشان تمريرة site-extras متغلبوش */
(function () {
  var TINT = 'rgba(255,255,255,.14)', LINE = 'rgba(255,255,255,.30)', BLUR = 'blur(14px) saturate(1.1)';
  var GLASS = '.ih-badge,.ih-btn-glass,.ih-card,.ih-chip,.ih-feat';
  var SH = '0 1px 3px rgba(0,0,0,.7),0 3px 12px rgba(0,0,0,.55)';
  var TXT = '.ih-h1,.ih-h1 span,.ih-p,.ih-sub,.ih-note,.ih-badge,.ih-trust b,.ih-btn-glass,.ih-chip,.ih-feat h3,.ih-feat p,.ih-diag-top,.ih-diag-name,.ih-meter-row,.ih-meta';
  var WHITE = '.ih-h1,.ih-h1 span,.ih-p,.ih-badge,.ih-trust b,.ih-btn-glass';
  var SOFT = '.ih-note';
  var DARK = '.ih-diag-top,.ih-diag-name,.ih-meter-row,.ih-meta,.ih-up-top,.ih-up-txt b,.ih-feat h3,.ih-quote p,.ih-step,.ih-quote .who';
  var DARKSOFT = '.ih-up-txt span,.ih-feat p';
  function setv(e, p, v) {
    try { if (e.style.getPropertyValue(p) !== v) e.style.setProperty(p, v, 'important'); } catch (x) {}
  }
  function each(sel, fn) {
    var n = document.querySelectorAll(sel);
    for (var i = 0; i < n.length; i++) fn(n[i]);
  }
  function paint() {
    each(GLASS, function (e) {
      setv(e, 'background', TINT);
      setv(e, 'background-image', 'none');
      setv(e, 'border', '1px solid ' + LINE);
      setv(e, 'backdrop-filter', BLUR);
      setv(e, '-webkit-backdrop-filter', BLUR);
      setv(e, 'box-shadow', 'none');
      setv(e, 'text-shadow', SH);
    });
    each(WHITE, function (e) {
      setv(e, 'color', '#fff');
      setv(e, '-webkit-text-fill-color', '#fff');
      setv(e, 'background-image', 'none');
    });
    each(SOFT, function (e) {
      setv(e, 'color', 'rgba(255,255,255,.9)');
      setv(e, '-webkit-text-fill-color', 'rgba(255,255,255,.9)');
    });
    each(DARK, function (e) { setv(e, 'color', '#fff'); setv(e, '-webkit-text-fill-color', '#fff'); });
    each(TXT, function (e) { setv(e, 'text-shadow', SH); });
    each(DARKSOFT, function (e) { setv(e, 'color', 'rgba(255,255,255,.88)'); setv(e, '-webkit-text-fill-color', 'rgba(255,255,255,.88)'); });
    each('.ih-diag-name b,.ih-h1 .ih-leaf,.ih-dot,.ih-h1 .or,.ih-sub', function (e) {
      setv(e, 'color', '#FF8A1F');
      setv(e, '-webkit-text-fill-color', '#FF8A1F');
    });
    var b = document.querySelector('.ih-btn-primary');
    if (b) { setv(b, 'background', '#FF8A1F'); setv(b, 'color', '#fff'); }
    var c = document.querySelector('.ih-diag-cta');
    if (c) { setv(c, 'background', '#1E7D3E'); setv(c, 'color', '#fff'); }
    var bg = document.querySelector('.ih-bg');
    if (bg) {
      setv(bg, 'background', 'none'); setv(bg, 'border', '0');
      var st = document.getElementById('ih-v22-style');
      if (!st) {
        st = document.createElement('style'); st.id = 'ih-v22-style';
        st.textContent = '.ih-bg:after{background:none!important;background-image:none!important;opacity:0!important}';
        document.head.appendChild(st);
      }
    }
  }
  var queued = false;
  function schedule() {
    if (queued) return;
    queued = true;
    setTimeout(function () { queued = false; paint(); }, 60);
  }
  paint();
  [150, 500, 1200, 2400, 4000].forEach(function (t) { setTimeout(paint, t); });
  var __n = 0, __iv = setInterval(function () { paint(); if (++__n > 700) clearInterval(__iv); }, 200);
  window.addEventListener('scroll', schedule, { passive: true });
  window.addEventListener('load', function () { paint(); setTimeout(paint, 700); });
  try {
    var mo = new MutationObserver(schedule);
    mo.observe(document.documentElement, { attributes: true, subtree: true, attributeFilter: ['style'] });
    setTimeout(function () { mo.disconnect(); }, 120000);
  } catch (e) {}
})();

/* v36 — تعتيم صورة الهيرو قليلاً */
(function () {
  var TINT = 'rgba(255,255,255,.14)', LINE = 'rgba(255,255,255,.30)', BLUR = 'blur(14px) saturate(1.1)';
  var SH = '0 1px 3px rgba(0,0,0,.7),0 3px 12px rgba(0,0,0,.55)';
  function setv(e, p, v) { try { if (e.style.getPropertyValue(p) !== v) e.style.setProperty(p, v, 'important'); } catch (x) {} }
  function each(sel, fn) { var n = document.querySelectorAll(sel); for (var i = 0; i < n.length; i++) fn(n[i]); }
  function veil() {
    if (document.getElementById('ih-v35-style')) return;
    var st = document.createElement('style'); st.id = 'ih-v35-style';
    st.textContent = '.ih-bg:after{content:""!important;position:absolute!important;inset:0!important;background:linear-gradient(270deg,rgba(0,0,0,.50) 0%,rgba(0,0,0,.16) 46%,rgba(0,0,0,.30) 100%)!important;opacity:1!important;pointer-events:none!important}@media(max-width:860px){.ih-bg:after{background:rgba(0,0,0,.30)!important}}';
    document.head.appendChild(st);
  }
  function go() {
    veil();
    each('.ih-bg img', function (e) {
      setv(e, 'filter', 'brightness(.74) saturate(1.06) contrast(1.03)');
    });
    each('.ih-badge,.ih-btn-glass,.ih-card,.ih-chip,.ih-feat,.ih [data-fx-glass]', function (e) {
      setv(e, 'background', TINT); setv(e, 'background-image', 'none');
      setv(e, 'border', '1px solid ' + LINE);
      setv(e, 'backdrop-filter', BLUR); setv(e, '-webkit-backdrop-filter', BLUR);
      setv(e, 'box-shadow', '0 8px 24px rgba(0,0,0,.18)');
      setv(e, 'text-shadow', SH);
    });
    each('.ih-h1,.ih-h1 span,.ih-p,.ih-sub,.ih-note,.ih-trust b,.ih-diag-top,.ih-meter-row,.ih-meta,.ih-feat h3,.ih-feat p', function (e) {
      setv(e, 'text-shadow', SH);
    });
    each('.qd-bar', function (e) {
      setv(e, 'background', 'transparent'); setv(e, 'background-image', 'none');
      setv(e, 'border', '0'); setv(e, 'box-shadow', 'none');
      setv(e, 'backdrop-filter', 'none'); setv(e, '-webkit-backdrop-filter', 'none');
    });
    each('.qd-bar [data-fx-glass]', function (e) {
      setv(e, 'background', TINT); setv(e, 'background-image', 'none');
      setv(e, 'border', '1px solid ' + LINE);
      setv(e, 'backdrop-filter', BLUR); setv(e, '-webkit-backdrop-filter', BLUR);
      setv(e, 'box-shadow', 'none');
    });
    each('.sv-sec', function (e) {
      setv(e, 'background', '#0B2118'); setv(e, 'background-image', 'none');
      setv(e, 'border', '0'); setv(e, 'box-shadow', 'none');
      setv(e, 'backdrop-filter', 'none'); setv(e, '-webkit-backdrop-filter', 'none');
    });
    each('.sv-c', function (e) {
      setv(e, 'background', TINT); setv(e, 'background-image', 'none');
      setv(e, 'border', '1px solid ' + LINE);
      setv(e, 'backdrop-filter', BLUR); setv(e, '-webkit-backdrop-filter', BLUR);
      setv(e, 'box-shadow', 'none');
    });
  }
  var tk = null;
  function soon() { if (tk) return; tk = setTimeout(function () { tk = null; go(); }, 140); }
  go();
  [150, 500, 1200, 2400, 4000].forEach(function (t) { setTimeout(go, t); });
  var n = 0, iv = setInterval(function () { go(); if (++n > 200) clearInterval(iv); }, 400);
  window.addEventListener('scroll', soon, { passive: true });
  window.addEventListener('load', function () { go(); setTimeout(go, 700); });
  try {
    var mo = new MutationObserver(soon);
    mo.observe(document.documentElement, { attributes: true, subtree: true, attributeFilter: ['style'] });
    setTimeout(function () { mo.disconnect(); }, 90000);
  } catch (e) {}
})();

/* v37 — وضع الزجاج الكامل للصفحة (يشتغل فقط لو فيه #pg-glass) */
(function () {
  if (!document.getElementById('pg-glass')) return;
  var TINT = 'rgba(255,255,255,.08)', LINE = 'rgba(255,255,255,.26)', BLUR = 'blur(14px) saturate(1.1)';
  function setv(e, p, v) { try { if (e.style.getPropertyValue(p) !== v) e.style.setProperty(p, v, 'important'); } catch (x) {} }
  function each(sel, fn) { var n = document.querySelectorAll(sel); for (var i = 0; i < n.length; i++) fn(n[i]); }
  function go() {
    var himg = document.querySelector('.ih-bg img');
    var isrc = himg ? himg.getAttribute('src') : '';
    each('main,main.pg,main.sv-page', function (e) {
      setv(e, 'background-color', '#08170F');
      if (isrc) setv(e, 'background-image', 'linear-gradient(rgba(6,22,15,.80),rgba(6,22,15,.80)),url("' + isrc + '")');
      setv(e, 'background-size', 'cover');
      setv(e, 'background-position', 'center');
      setv(e, 'background-attachment', 'fixed');
      setv(e, 'background-repeat', 'no-repeat');
    });
    each('.fx-ps,#gx-bg,.fx-bg', function (e) {
      setv(e, 'background', 'none'); setv(e, 'background-image', 'none');
    });
    each('main section,main .sv-sec,main .sv-cta,main>div', function (e) {
      setv(e, 'background', 'transparent'); setv(e, 'background-image', 'none');
      setv(e, 'backdrop-filter', 'none'); setv(e, '-webkit-backdrop-filter', 'none');
      setv(e, 'box-shadow', 'none');
    });
    each('main .sv-c,main [class*="-card"],main form,main table,main .box', function (e) {
      setv(e, 'background', TINT); setv(e, 'background-image', 'none');
      setv(e, 'border', '1px solid ' + LINE);
      setv(e, 'backdrop-filter', BLUR); setv(e, '-webkit-backdrop-filter', BLUR);
      setv(e, 'box-shadow', '0 10px 30px rgba(0,0,0,.18)');
    });
    each('main input,main textarea,main select', function (e) {
      setv(e, 'background', 'rgba(255,255,255,.06)');
      setv(e, 'background-image', 'none');
      setv(e, 'border', '1px solid ' + LINE);
      setv(e, 'color', '#fff');
    });
  }
  var tk = null;
  function soon() { if (tk) return; tk = setTimeout(function () { tk = null; go(); }, 150); }
  go();
  [200, 700, 1600, 3000].forEach(function (t) { setTimeout(go, t); });
  var n = 0, iv = setInterval(function () { go(); if (++n > 120) clearInterval(iv); }, 500);
  window.addEventListener('scroll', soon, { passive: true });
  try { var mo = new MutationObserver(soon); mo.observe(document.documentElement, { attributes: true, subtree: true, attributeFilter: ['style'] }); setTimeout(function(){mo.disconnect();},60000);} catch(e){}
})();
