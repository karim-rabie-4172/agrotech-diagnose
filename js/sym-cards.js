/* كروت الأعراض: كارت كبير لكل عَرَض، صورة المرض اللي بيعمل العرض ده من بيانات الموقع.
   اللي مفيش له صورة مؤكدة بيظهر «تحت الإعداد» من غير صورة. */
(function () {
  var AR = '٠١٢٣٤٥٦٧٨٩';
  function ar(n) { return String(n).replace(/[0-9]/g, function (d) { return AR[+d]; }); }
  var data = window.SYMCARDS || [];
  var host = document.getElementById('symcards');
  if (!host || !data.length) return;

  var car = document.createElement('div'); car.className = 'bigcar';
  var prev = document.createElement('button'); prev.type = 'button'; prev.className = 'bigcar-arrow'; prev.setAttribute('data-dir', 'prev'); prev.textContent = '›';
  var next = document.createElement('button'); next.type = 'button'; next.className = 'bigcar-arrow'; next.setAttribute('data-dir', 'next'); next.textContent = '‹';
  var track = document.createElement('div'); track.className = 'bigcar-track';
  var pager = document.createElement('div'); pager.className = 'bigcar-pager';
  var body = document.createElement('div'); body.className = 'bigcar-body';

  var cards = [], panels = [], btns = [], current = -1;

  data.forEach(function (it, i) {
    var card = document.createElement('button');
    card.type = 'button';
    card.className = 'bigcard' + (it.img ? '' : ' noimg');
    card.setAttribute('data-i', i);
    if (it.img) {
      var im = document.createElement('img');
      im.src = it.img; im.alt = it.l; im.loading = i > 2 ? 'lazy' : 'eager';
      card.appendChild(im);
    } else {
      var bd = document.createElement('span'); bd.className = 'bigcard-soon'; bd.textContent = 'تحت الإعداد';
      card.appendChild(bd);
    }
    var b = document.createElement('div'); b.className = 'bigcard-b';
    var h = document.createElement('h3'); h.textContent = it.l; b.appendChild(h);
    var si = document.createElement('i'); si.textContent = it.img ? ('صورة: ' + it.d) : 'لسه مفيش صورة مؤكدة للعرض ده'; b.appendChild(si);
    var more = document.createElement('span'); more.className = 'bigcard-more'; more.textContent = 'عرض المزيد'; b.appendChild(more);
    card.appendChild(b);
    card.addEventListener('click', function () { activate(i, true); });
    track.appendChild(card); cards.push(card);

    var panel = document.createElement('section'); panel.className = 'bigcard-panel'; panel.hidden = true;
    var top = document.createElement('div'); top.className = 'bigcard-panel-top';
    var ph = document.createElement('h3'); ph.textContent = it.l; top.appendChild(ph);
    var pi = document.createElement('i'); pi.textContent = it.img ? ('الصورة: ' + it.d) : 'تحت الإعداد — لسه مفيش صورة مؤكدة للعرض ده في بيانات الموقع'; top.appendChild(pi);
    panel.appendChild(top);
    if (it.n && it.n.length) {
      var lead = document.createElement('p'); lead.className = 'bigcard-lead'; lead.textContent = 'أمراض وآفات مسجّلة في البيانات وبتعمل العرض ده:';
      panel.appendChild(lead);
      var ul = document.createElement('div'); ul.className = 'bigcard-chips';
      it.n.forEach(function (nm) { var s = document.createElement('span'); s.textContent = nm; ul.appendChild(s); });
      panel.appendChild(ul);
    }
    body.appendChild(panel); panels.push(panel);
  });

  car.appendChild(prev); car.appendChild(track); car.appendChild(next); car.appendChild(pager);
  host.appendChild(car); host.appendChild(body);

  var WIN = 7;
  function drawPager(active) {
    pager.innerHTML = ''; btns = [];
    var n = cards.length, start = 0, end = n;
    if (n > WIN) { start = Math.max(0, Math.min(active - 3, n - WIN)); end = start + WIN; }
    for (var i = start; i < end; i++) {
      (function (i) {
        var b = document.createElement('button'); b.type = 'button'; b.textContent = ar(i + 1);
        b.setAttribute('aria-label', 'كارت ' + ar(i + 1));
        if (i === active) b.classList.add('on');
        b.addEventListener('click', function () { goTo(i); });
        pager.appendChild(b); btns.push(b);
      })(i);
    }
  }
  function goTo(i) {
    var t = cards[i]; if (!t) return;
    track.scrollTo({ left: t.offsetLeft - track.offsetLeft - (track.clientWidth - t.offsetWidth) / 2, behavior: 'smooth' });
  }
  function activate(i, scroll) {
    current = i;
    cards.forEach(function (c, j) { c.classList.toggle('on', j === i); });
    panels.forEach(function (p, j) { p.hidden = j !== i; });
    drawPager(i);
    prev.disabled = i <= 0; next.disabled = i >= cards.length - 1;
    if (scroll) { var y = body.getBoundingClientRect().top + window.pageYOffset - 70; window.scrollTo({ top: y, behavior: 'smooth' }); }
  }
  function sync() {
    var c = track.scrollLeft + track.clientWidth / 2, best = 0, bd = 1e9;
    cards.forEach(function (it, i) {
      var ctr = it.offsetLeft - track.offsetLeft + it.offsetWidth / 2, d = Math.abs(ctr - c);
      if (d < bd) { bd = d; best = i; }
    });
    if (best !== current) activate(best, false);
  }
  track.classList.add('ready');
  track.addEventListener('scroll', function () { requestAnimationFrame(sync); }, { passive: true });
  prev.addEventListener('click', function () { goTo(Math.max(0, current - 1)); });
  next.addEventListener('click', function () { goTo(Math.min(cards.length - 1, current + 1)); });
  window.addEventListener('resize', function () { goTo(current); });
  activate(0, false);
})();
