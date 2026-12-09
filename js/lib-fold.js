/* v532: المكتبة — كل مجموعة زرار حقيقي، والقائمة بتاعتها جوّه الزرار */
(function () {
  function stripCounts() {
    var zips = document.querySelectorAll('.zip-btn span');
    for (var j = 0; j < zips.length; j++) {
      var t = zips[j].textContent || '';
      var n = t.replace(/\s*·\s*[0-9٠-٩]+\s*(ملف|ميجا|ميج)\s*/g, ' ').replace(/\s+/g, ' ').trim();
      if (n && n !== t.trim()) zips[j].textContent = n;
    }
    var counts = document.querySelectorAll('.group-count');
    for (var i = 0; i < counts.length; i++) counts[i].style.display = 'none';
  }

  function build(head) {
    if (head.dataset.folded) return;
    head.dataset.folded = '1';

    var ico = head.querySelector('.gh-ico');
    var title = head.querySelector('h3');
    var zips = [].slice.call(head.querySelectorAll('.zip-btn'));
    var label = title ? title.textContent.trim() : head.textContent.trim();

    var btn = document.createElement('button');
    btn.type = 'button';
    btn.className = 'lib-btn';
    btn.setAttribute('aria-expanded', 'false');
    if (ico) btn.appendChild(ico.cloneNode(true));
    var lbl = document.createElement('span');
    lbl.className = 'lib-btn-lbl';
    lbl.textContent = label;
    btn.appendChild(lbl);
    var chev = document.createElement('span');
    chev.className = 'lib-chev';
    chev.setAttribute('aria-hidden', 'true');
    chev.textContent = '▾';
    btn.appendChild(chev);

    var panel = document.createElement('div');
    panel.className = 'lib-panel';
    panel.hidden = true;

    var n = head.nextElementSibling, moved = 0;
    while (n && !(n.classList && n.classList.contains('group-head'))) {
      var next = n.nextElementSibling;
      panel.appendChild(n);
      n = next;
      moved++;
    }

    if (zips.length) {
      var dl = document.createElement('div');
      dl.className = 'lib-dl';
      zips.forEach(function (a) { dl.appendChild(a); });
      panel.insertBefore(dl, panel.firstChild);
    }

    head.style.display = 'none';
    head.parentNode.insertBefore(btn, head);
    head.parentNode.insertBefore(panel, btn.nextSibling);

    btn.addEventListener('click', function () {
      var open = panel.hidden;
      panel.hidden = !open;
      btn.setAttribute('aria-expanded', open ? 'true' : 'false');
      btn.classList.toggle('is-open', open);
    });

    if (!moved) { panel.hidden = true; }
  }

  function openHash() {
    var id = (location.hash || '').slice(1);
    if (!id) return;
    var el = document.getElementById(id);
    if (!el) return;
    var panel = el.closest ? el.closest('.lib-panel') : null;
    if (!panel || !panel.hidden) return;
    var btn = panel.previousElementSibling;
    if (btn && btn.classList.contains('lib-btn')) btn.click();
    el.scrollIntoView({ block: 'start' });
  }

  function boot() {
    stripCounts();
    var heads = [].slice.call(document.querySelectorAll('.group-head'));
    for (var i = 0; i < heads.length; i++) build(heads[i]);
    openHash();
    window.addEventListener('hashchange', openHash);
  }

  boot();
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot);
})();
