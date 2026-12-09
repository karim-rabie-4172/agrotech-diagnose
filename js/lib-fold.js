/* v525: المكتبة — كل مجموعة مقفولة جوّه زرارها، والعدادات مخفية */
(function () {
  function stripCounts() {
    var counts = document.querySelectorAll('.group-count');
    for (var i = 0; i < counts.length; i++) counts[i].style.display = 'none';
    var zips = document.querySelectorAll('.zip-btn span');
    for (var j = 0; j < zips.length; j++) {
      var t = zips[j].textContent || '';
      var n = t.replace(/\s*·\s*[0-9٠-٩]+\s*ملف\s*/g, ' ').replace(/\s+/g, ' ').trim();
      if (n && n !== t.trim()) zips[j].textContent = n;
    }
  }

  function fold() {
    var heads = [].slice.call(document.querySelectorAll('.group-head'));
    heads.forEach(function (h) {
      if (h.dataset.folded) return;
      h.dataset.folded = '1';
      var panel = document.createElement('div');
      panel.className = 'lib-panel';
      panel.hidden = true;
      var n = h.nextElementSibling;
      var moved = 0;
      while (n && !(n.classList && n.classList.contains('group-head'))) {
        var next = n.nextElementSibling;
        panel.appendChild(n);
        n = next;
        moved++;
      }
      if (!moved) return;
      h.parentNode.insertBefore(panel, h.nextSibling);

      h.setAttribute('role', 'button');
      h.setAttribute('tabindex', '0');
      h.setAttribute('aria-expanded', 'false');
      var chev = document.createElement('span');
      chev.className = 'lib-chev';
      chev.textContent = '▾';
      var ico = h.querySelector('.gh-ico');
      var title = h.querySelector('h3');
      if (title) {
        var line = document.createElement('span');
        line.className = 'gh-line';
        if (ico) line.appendChild(ico);
        line.appendChild(title);
        line.appendChild(chev);
        h.insertBefore(line, h.firstChild);
      } else {
        h.appendChild(chev);
      }

      function toggle() {
        var open = panel.hidden;
        panel.hidden = !open;
        h.setAttribute('aria-expanded', open ? 'true' : 'false');
        h.classList.toggle('is-open', open);
      }
      h.addEventListener('click', function (e) {
        if (e.target.closest && e.target.closest('.zip-btn')) return;
        toggle();
      });
      h.addEventListener('keydown', function (e) {
        if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); toggle(); }
      });
    });
  }

  function openHash() {
    var id = (location.hash || '').slice(1);
    if (!id) return;
    var el = document.getElementById(id);
    if (!el) return;
    var panel = el.closest ? el.closest('.lib-panel') : null;
    if (!panel || !panel.hidden) return;
    var head = panel.previousElementSibling;
    if (head && head.classList.contains('group-head')) head.click();
    el.scrollIntoView({ block: 'start' });
  }

  function boot() {
    stripCounts(); fold(); openHash();
    window.addEventListener('hashchange', openHash);
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot);
  else boot();
})();
