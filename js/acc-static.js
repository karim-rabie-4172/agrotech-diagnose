/* أجرو تيك — تشغيل أكورديون المحاصيل في الصفحات الثابتة (crops-veg / crops-fruit / crops-field)
   صفحات فهرس المحاصيل فيها صفوف .acc-row جاهزة في الـHTML، لكن js/crop-tiles.js بيشتغل على crops.html بس.
   الملف ده بيوصّل نفس السلوك: تدوس على اسم المحصول يفتح/يقفل اللوحة اللي تحته. */
(function () {
  'use strict';
  if (document.getElementById('ct-secs')) return; /* crops.html بيبنيها crop-tiles.js بنفسه */

  function wire() {
    var rows = document.querySelectorAll('.acc-row');
    if (!rows.length) return;
    Array.prototype.forEach.call(rows, function (r) {
      if (r.getAttribute('data-acc-wired')) return;
      var b = r.querySelector('.acc-btn');
      var p = r.querySelector('.acc-panel');
      if (!b || !p) return;
      r.setAttribute('data-acc-wired', '1');
      b.addEventListener('click', function () {
        var open = r.classList.toggle('open');
        b.setAttribute('aria-expanded', open ? 'true' : 'false');
        p.hidden = !open;
      });
    });
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', wire);
  } else {
    wire();
  }
})();
