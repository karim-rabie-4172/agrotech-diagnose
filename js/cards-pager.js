/* اجرو تيك — عرض الكروت على دفعات (٢٤ كارت) بدل تحميلها كلها مرة واحدة */
(function () {
  'use strict';
  var PAGE = 24;
  function run() {
    var grids = document.querySelectorAll('.am-grid');
    [].forEach.call(grids, function (g) {
      var cards = [].filter.call(g.children, function (el) {
        return el.classList && (el.classList.contains('am-card') || el.classList.contains('fg-card'));
      });
      if (cards.length <= PAGE) return;
      var shown = PAGE;
      var btn = document.createElement('button');
      btn.type = 'button';
      btn.className = 'am-pager';
      function render() {
        cards.forEach(function (c, i) { c.style.display = i < shown ? '' : 'none'; });
        var rest = cards.length - shown;
        btn.hidden = rest <= 0;
        if (rest > 0) btn.textContent = 'شوف المزيد (' + rest + ')';
      }
      btn.addEventListener('click', function () { shown += PAGE; render(); });
      g.parentNode.insertBefore(btn, g.nextSibling);
      render();
    });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', run); else run();
})();
