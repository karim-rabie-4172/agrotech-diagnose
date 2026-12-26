/* Progressive enhancement for the second and third reference-gallery pages. */
(function () {
  'use strict';
  var grid = document.querySelector('.grid');
  if (!grid) return;
  var source = Array.from(grid.querySelectorAll('article.card'));
  if (!source.length) return;
  var es = function (tag, cls, text) {
    var n = document.createElement(tag); if (cls) n.className = cls;
    if (text) n.textContent = text;
    if (tag === 'button') n.type = 'button';
    return n;
  };
  var car = es('div', 'bigcar dz-carousel');
  var track = es('div', 'bigcar-track ready');
  var pager = es('div', 'bigcar-pager');
  var body = es('section', 'bigcard-panel dz-carousel-detail');
  body.tabIndex = -1;
  var left = es('button', 'bigcar-arrow', '‹'), right = es('button', 'bigcar-arrow', '›');
  left.dataset.dir = 'next'; right.dataset.dir = 'prev';
  left.setAttribute('aria-label', 'التالي'); right.setAttribute('aria-label', 'السابق');
  var empty = es('p', 'dz-carousel-empty', 'مفيش نتائج مطابقة للبحث.'); empty.setAttribute('role', 'status');
  var active = null, shown = [], pending = false;
  var entries = source.map(function (row, idx) {
    var img = row.querySelector('img'), title = img.alt;
    var subtitle = [row.dataset.crop, row.dataset.kind].filter(Boolean).join(' · ');
    var card = es('button', 'bigcard');
    var photo = es('img'); photo.src = img.getAttribute('src'); photo.alt = ''; photo.loading = idx < 2 ? 'eager' : 'lazy';
    var label = es('div', 'bigcard-b');
    label.append(es('h3', '', title), es('i', '', subtitle), es('span', 'bigcard-more', 'عرض المزيد'));
    card.append(photo, label);
    track.append(card);
    var entry = {row:row, img:img, card:card, title:title, subtitle:subtitle};
    card.addEventListener('click', function () {
      select(entry); center(entry, false); body.focus({preventScroll:true});
      body.scrollIntoView({block:'nearest', behavior: motion()});
    });
    return entry;
  });
  function motion() { return matchMedia('(prefers-reduced-motion: reduce)').matches ? 'instant' : 'smooth'; }
  function center(entry, animate) {
    if (!entry) return;
    var r = track.getBoundingClientRect(), c = entry.card.getBoundingClientRect();
    track.scrollBy({left:c.left + c.width/2 - r.left - r.width/2, behavior:animate ? motion() : 'instant'});
  }
  function select(entry) {
    active = entry;
    entries.forEach(function (e) { e.card.classList.toggle('on', e === entry); });
    body.replaceChildren();
    pager.replaceChildren();
    if (!entry) return;
    var head = es('div', 'bigcard-panel-top');
    head.append(es('h3', '', entry.title), es('i', '', entry.subtitle));
    body.append(head);
    var info = es('div', 'dz-carousel-info');
    ['.en', '.src'].forEach(function (sel) {
      var line = entry.row.querySelector(sel); if (line && line.textContent.trim()) info.append(es('p', 'dz-carousel-line', line.textContent));
    });
    var enlarge = es('button', 'dz-carousel-enlarge', 'تكبير الصورة');
    enlarge.addEventListener('click', function () { entry.img.click(); });
    info.append(enlarge); body.append(info);
    var pos = shown.indexOf(entry), start = Math.max(0, Math.min(pos - 3, shown.length - 7));
    shown.slice(start, start + 7).forEach(function (e, i) {
      var num = (start + i + 1).toLocaleString('ar-EG');
      var btn = es('button', e === entry ? 'on' : '', num); btn.setAttribute('aria-label', 'كارت ' + num);
      if (e === entry) btn.setAttribute('aria-current', 'true');
      btn.addEventListener('click', function () { center(e, true); }); pager.append(btn);
    });
    right.disabled = pos <= 0; left.disabled = pos >= shown.length - 1;
  }
  function refresh() {
    var visible = entries.filter(function (e) {return e.row.style.display !== 'none';});
    if (visible.length === shown.length && visible.every(function (e,i) {return shown[i] === e;}) && active) return;
    shown = visible;
    entries.forEach(function (e) {e.card.classList.toggle('hide', !shown.includes(e));});
    car.hidden = body.hidden = !shown.length; empty.hidden = !!shown.length;
    var next = shown.includes(active) ? active : shown[0];
    select(next); center(next, false);
  }
  track.addEventListener('scroll', function () {
    if (pending) return;
    pending = true; requestAnimationFrame(function () {
      pending = false; if (!shown.length) return;
      var r = track.getBoundingClientRect(), mid = r.left+r.width/2;
      var closest, best = Infinity;
      shown.forEach(function(e) {var c = e.card.getBoundingClientRect(), d = Math.abs(mid-c.left-c.width/2); if(d<best) {closest=e; best=d;} });
      if (closest !== active) select(closest);
    });
  }, {passive:true});
  right.addEventListener('click', function () { center(shown[shown.indexOf(active)-1], true); });
  left.addEventListener('click', function () { center(shown[shown.indexOf(active)+1], true); });
  car.append(right, track, left, pager);
  grid.before(car, body, empty); grid.hidden = true;
  new MutationObserver(refresh).observe(grid, {subtree:true, attributes:true, attributeFilter:['style']});
  refresh();
})();
