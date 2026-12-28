/* Horizontal snap carousel for the .ct-rows card lists.
   Progressive enhancement: without JS the CSS still scrolls by touch. */
(function () {
  'use strict';
  var DRAG_THRESHOLD = 6;

  function init(track) {
    var down = false, startX = 0, startLeft = 0, moved = false;
    var rtl = getComputedStyle(track).direction === 'rtl';

    track.addEventListener('pointerdown', function (e) {
      if (e.pointerType === 'touch') return;      // native touch scrolling
      down = true; moved = false;
      startX = e.clientX; startLeft = track.scrollLeft;
      track.classList.add('is-dragging');
    });

    window.addEventListener('pointermove', function (e) {
      if (!down) return;
      var dx = e.clientX - startX;
      if (Math.abs(dx) > DRAG_THRESHOLD) moved = true;
      track.scrollLeft = rtl ? startLeft + dx : startLeft - dx;
      if (moved) e.preventDefault();
    });

    function end() {
      if (!down) return;
      down = false;
      track.classList.remove('is-dragging');
      var card = track.querySelector('.ct-row');
      if (!card) return;
      var step = card.getBoundingClientRect().width + 10;
      var cur = Math.abs(track.scrollLeft);
      var i = Math.round(cur / step);
      var target = i * step * (rtl ? -1 : 1);
      track.scrollTo({ left: target, behavior: 'smooth' });
    }
    window.addEventListener('pointerup', end);
    window.addEventListener('pointercancel', end);

    track.addEventListener('click', function (e) {
      if (!moved) return;
      e.preventDefault(); e.stopPropagation();
      moved = false;
    }, true);
  }

  function boot() {
    Array.prototype.forEach.call(document.querySelectorAll('.ct-rows'), init);
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot);
  else boot();
})();
