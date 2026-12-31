/* غرسة | الهيرو الداخلي — يفرض الزجاج والقيم inline عشان تمريرة site-extras متغلبوش */
(function () {
  var TINT = 'rgba(255,255,255,.05)', LINE = 'rgba(255,255,255,.28)', BLUR = 'blur(10px) saturate(1.15)';
  var GLASS = '.ih-badge,.ih-btn-glass,.ih-card,.ih-chip,.ih-feat';
  var SH = '0 2px 0 rgba(0,0,0,.85),0 -2px 0 rgba(0,0,0,.85),2px 0 0 rgba(0,0,0,.85),-2px 0 0 rgba(0,0,0,.85),2px 2px 0 rgba(0,0,0,.85),-2px -2px 0 rgba(0,0,0,.85),2px -2px 0 rgba(0,0,0,.85),-2px 2px 0 rgba(0,0,0,.85),0 4px 16px rgba(0,0,0,.55)';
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

/* v30 — شفافية الشرائح والوسوم: بدون تدرّج أبيض */
(function () {
  var TINT = 'rgba(255,255,255,.05)', LINE = 'rgba(255,255,255,.28)', BLUR = 'blur(10px) saturate(1.15)';
  function setv(e, p, v) { try { if (e.style.getPropertyValue(p) !== v) e.style.setProperty(p, v, 'important'); } catch (x) {} }
  function each(sel, fn) { var n = document.querySelectorAll(sel); for (var i = 0; i < n.length; i++) fn(n[i]); }
  function go() {
    each('.qd-bar', function (e) {
      setv(e, 'background', 'transparent'); setv(e, 'background-image', 'none');
      setv(e, 'border', '0'); setv(e, 'box-shadow', 'none');
      setv(e, 'backdrop-filter', 'none'); setv(e, '-webkit-backdrop-filter', 'none');
    });
    each('.qd-bar [data-fx-glass],.ih [data-fx-glass]', function (e) {
      setv(e, 'background', TINT); setv(e, 'background-image', 'none');
      setv(e, 'border', '1px solid ' + LINE);
      setv(e, 'backdrop-filter', BLUR); setv(e, '-webkit-backdrop-filter', BLUR);
      setv(e, 'box-shadow', 'none');
    });
  }
  go();
  [150, 500, 1200, 2400, 4000].forEach(function (t) { setTimeout(go, t); });
  var n = 0, iv = setInterval(function () { go(); if (++n > 700) clearInterval(iv); }, 200);
  window.addEventListener('scroll', function () { setTimeout(go, 60); }, { passive: true });
  window.addEventListener('load', function () { go(); setTimeout(go, 700); });
})();

/* v31 — أقسام sv + وسوم الزجاج، مع مراقب تغييرات يغلب تمريرة site-extras */
(function () {
  var TINT = 'rgba(255,255,255,.05)', LINE = 'rgba(255,255,255,.28)', BLUR = 'blur(10px) saturate(1.15)';
  function setv(e, p, v) { try { if (e.style.getPropertyValue(p) !== v) e.style.setProperty(p, v, 'important'); } catch (x) {} }
  function each(sel, fn) { var n = document.querySelectorAll(sel); for (var i = 0; i < n.length; i++) fn(n[i]); }
  function go() {
    each('.qd-bar', function (e) {
      setv(e, 'background', 'transparent'); setv(e, 'background-image', 'none');
      setv(e, 'border', '0'); setv(e, 'box-shadow', 'none');
      setv(e, 'backdrop-filter', 'none'); setv(e, '-webkit-backdrop-filter', 'none');
    });
    each('.qd-bar [data-fx-glass],.ih [data-fx-glass]', function (e) {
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
  go();
  [150, 500, 1200, 2400, 4000].forEach(function (t) { setTimeout(go, t); });
  var n = 0, iv = setInterval(function () { go(); if (++n > 900) clearInterval(iv); }, 150);
  window.addEventListener('scroll', function () { setTimeout(go, 40); }, { passive: true });
  window.addEventListener('load', function () { go(); setTimeout(go, 700); });
  try {
    var mo = new MutationObserver(function () { go(); });
    mo.observe(document.documentElement, { attributes: true, subtree: true, attributeFilter: ['style'] });
    setTimeout(function () { mo.disconnect(); }, 120000);
  } catch (e) {}
})();
