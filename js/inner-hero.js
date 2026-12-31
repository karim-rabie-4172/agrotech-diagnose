/* غرسة | الهيرو الداخلي — يفرض الزجاج والقيم inline عشان تمريرة site-extras متغلبوش */
(function () {
  var TINT = 'rgba(8,30,20,.13)', LINE = 'rgba(255,255,255,.22)', BLUR = 'blur(10px) saturate(1.15)';
  var GLASS = '.ih-badge,.ih-btn-glass,.ih-card,.ih-chip,.ih-feat';
  var WHITE = '.ih-h1,.ih-h1 span,.ih-p,.ih-badge,.ih-trust b,.ih-btn-glass,.ih-diag-name,.ih-up-txt b,.ih-diag-top,.ih-up-top,.ih-feat h3';
  var SOFT = '.ih-note,.ih-up-txt span,.ih-feat p,.ih-meta,.ih-meter-row';
  function paint() {
    var i, e;
    var g = document.querySelectorAll(GLASS);
    for (i = 0; i < g.length; i++) {
      e = g[i];
      e.style.setProperty('background', TINT, 'important');
      e.style.setProperty('border', '1px solid ' + LINE, 'important');
      e.style.setProperty('backdrop-filter', BLUR, 'important');
      e.style.setProperty('-webkit-backdrop-filter', BLUR, 'important');
      e.style.setProperty('box-shadow', 'none', 'important');
    }
    var w = document.querySelectorAll(WHITE);
    for (i = 0; i < w.length; i++) {
      w[i].style.setProperty('color', '#fff', 'important');
      w[i].style.setProperty('-webkit-text-fill-color', '#fff', 'important');
      w[i].style.setProperty('background-image', 'none', 'important');
    }
    var s = document.querySelectorAll(SOFT);
    for (i = 0; i < s.length; i++) {
      s[i].style.setProperty('color', 'rgba(255,255,255,.9)', 'important');
      s[i].style.setProperty('-webkit-text-fill-color', 'rgba(255,255,255,.9)', 'important');
    }
    var o = document.querySelectorAll('.ih-diag-name b,.ih-h1 .ih-leaf,.ih-dot');
    for (i = 0; i < o.length; i++) {
      o[i].style.setProperty('color', '#FF8A1F', 'important');
      o[i].style.setProperty('-webkit-text-fill-color', '#FF8A1F', 'important');
    }
    var b = document.querySelector('.ih-btn-primary');
    if (b) { b.style.setProperty('background', '#FF8A1F', 'important'); b.style.setProperty('color', '#fff', 'important'); }
    var c = document.querySelector('.ih-diag-cta');
    if (c) { c.style.setProperty('background', '#1E7D3E', 'important'); c.style.setProperty('color', '#fff', 'important'); }
    var bg = document.querySelector('.ih-bg');
    if (bg) { bg.style.setProperty('background', 'none', 'important'); bg.style.setProperty('border', '0', 'important'); }
  }
  paint();
  [120, 400, 900, 1800, 3000, 5000].forEach(function (t) { setTimeout(paint, t); });
  var n = 0, iv = setInterval(function () { paint(); if (++n > 22) clearInterval(iv); }, 900);
  window.addEventListener('load', function () { paint(); setTimeout(paint, 500); });
  try { var mo = new MutationObserver(function () { paint(); }); mo.observe(document.documentElement, { attributes: true, subtree: true, attributeFilter: ['style'] }); setTimeout(function () { mo.disconnect(); }, 14000); } catch (e) {}
})();
