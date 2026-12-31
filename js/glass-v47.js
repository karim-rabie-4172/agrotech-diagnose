/* غرسة | نظام الزجاج الشفاف v47 — يفرض القيم inline عشان تمريرة site-extras العامة متغلبوش */
(function () {
  var TINT = 'rgba(8,30,20,.13)';
  var LINE = 'rgba(255,255,255,.22)';
  var BLUR = 'blur(10px) saturate(1.15)';
  var GLASS = '.vd-feat,.vd-card,.vd-head,.vd-q,.vd-help,.vd-search,.vd-chip:not(.on),.aghero-badge';
  var NOPANEL = '.aghero-copy';

  function paint() {
    var g = document.querySelectorAll(GLASS);
    for (var i = 0; i < g.length; i++) {
      var e = g[i];
      e.style.setProperty('background', TINT, 'important');
      e.style.setProperty('border', '1px solid ' + LINE, 'important');
      e.style.setProperty('backdrop-filter', BLUR, 'important');
      e.style.setProperty('-webkit-backdrop-filter', BLUR, 'important');
      e.style.setProperty('box-shadow', 'none', 'important');
    }
    var em = document.querySelectorAll('.aghero-t em');
    for (var k = 0; k < em.length; k++) {
      em[k].style.setProperty('color', '#FF8A1F', 'important');
      em[k].style.setProperty('-webkit-text-fill-color', '#FF8A1F', 'important');
      em[k].style.setProperty('background', 'none', 'important');
    }
    var n = document.querySelectorAll(NOPANEL);
    for (var j = 0; j < n.length; j++) {
      var x = n[j];
      x.style.setProperty('background', 'none', 'important');
      x.style.setProperty('border', '0', 'important');
      x.style.setProperty('backdrop-filter', 'none', 'important');
      x.style.setProperty('-webkit-backdrop-filter', 'none', 'important');
      x.style.setProperty('box-shadow', 'none', 'important');
    }
  }

  paint();
  [120, 400, 900, 1800, 3000, 5000].forEach(function (t) { setTimeout(paint, t); });
  var n = 0, iv = setInterval(function () { paint(); if (++n > 22) clearInterval(iv); }, 900);
  window.addEventListener('load', function () { paint(); setTimeout(paint, 500); });
  try { var mo = new MutationObserver(function () { paint(); }); mo.observe(document.documentElement, { attributes: true, subtree: true, attributeFilter: ['style'] }); setTimeout(function () { mo.disconnect(); }, 12000); } catch (e) {}
})();
