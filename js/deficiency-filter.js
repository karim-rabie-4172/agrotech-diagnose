/* اجرو تيك — أزرار تصنيف كروت نقص العناصر في deficiency.html.
   التصنيف بيتحسب من أسماء المحاصيل اللي في كابشن كل صورة (figcaption b)،
   والخريطة اسم المحصول → القسم جاية من js/deficiency-crops.js
   (مولّدة من data/crops.json + deficiency.html — مفيش تصنيف مكتوب باليد). */
(function () {
  'use strict';

  var cards = [].slice.call(document.querySelectorAll('.nut-card'));
  if (!cards.length || document.querySelector('.def-filter')) return;

  var MAP = window.AG_DEF_CAT || {};
  var CATS = [
    ['all', 'الكل'],
    ['crops', 'المحاصيل'],
    ['fruit', 'الفاكهة'],
    ['veg', 'الخضر'],
    ['field', 'المحاصيل الحقلية']
  ];
  var HINT = {
    all: 'كل العناصر — دوس على أي صورة تكبّرها.',
    crops: 'العناصر اللي ليها صور موثقة على محاصيل.',
    fruit: 'العناصر اللي ليها صور موثقة على الفاكهة.',
    veg: 'العناصر اللي ليها صور موثقة على الخضر.',
    field: 'العناصر اللي ليها صور موثقة على المحاصيل الحقلية.'
  };

  function norm(s) {
    return String(s || '').replace(/[\u064B-\u0652\u0640]/g, '').replace(/\s+/g, ' ').trim();
  }
  function bare(s) { return norm(s).replace(/(^|\s)ال/g, '$1'); }
  function catOf(name) { return MAP[norm(name)] || MAP[bare(name)] || ''; }
  function ar(n) { return String(n).replace(/[0-9]/g, function (d) { return '٠١٢٣٤٥٦٧٨٩'[+d]; }); }

  var CSS = [
    '.def-filter{display:flex;flex-wrap:wrap;gap:7px;margin:2px 0 10px}',
    '.def-f{border:1.5px solid #dbe6dd;background:#fff;color:#0b2e22;font-family:inherit;font-size:12.5px;font-weight:800;border-radius:999px;padding:8px 13px;cursor:pointer;line-height:1}',
    '.def-f.on{background:#0b2e22;color:#f4e4b6;border-color:#0b2e22}',
    '.def-f b{font-weight:900;opacity:.72;font-size:11px;margin-inline-start:3px}',
    '.def-fhint{margin:0 0 12px;font-size:12.5px;font-weight:700;color:#4b6b57}',
    '.nut-card[hidden]{display:none!important}'
  ].join('\n');
  var st = document.createElement('style');
  st.textContent = CSS;
  document.head.appendChild(st);

  cards.forEach(function (card) {
    var cats = {}, names = [];
    [].forEach.call(card.querySelectorAll('figure figcaption b'), function (b) {
      var nm = norm(b.textContent);
      if (!nm) return;
      if (names.indexOf(nm) < 0) names.push(nm);
      var sec = catOf(nm);
      if (sec) cats[sec] = 1;
    });
    if (names.length) cats.crops = 1;
    card.setAttribute('data-cats', Object.keys(cats).join(' '));
  });

  function has(card, cat) {
    return (' ' + (card.getAttribute('data-cats') || '') + ' ').indexOf(' ' + cat + ' ') > -1;
  }

  var counts = { all: cards.length };
  CATS.forEach(function (c) {
    if (c[0] === 'all') return;
    counts[c[0]] = cards.filter(function (x) { return has(x, c[0]); }).length;
  });

  var bar = document.createElement('div');
  bar.className = 'def-filter';
  bar.setAttribute('role', 'group');
  bar.setAttribute('aria-label', 'تصنيف كروت نقص العناصر حسب نوع المحصول');
  CATS.forEach(function (c) {
    var b = document.createElement('button');
    b.type = 'button';
    b.className = 'def-f' + (c[0] === 'all' ? ' on' : '');
    b.setAttribute('data-cat', c[0]);
    b.setAttribute('aria-pressed', c[0] === 'all' ? 'true' : 'false');
    b.innerHTML = c[1] + ' <b>' + ar(counts[c[0]]) + '</b>';
    bar.appendChild(b);
  });

  var hint = document.createElement('p');
  hint.className = 'def-fhint';
  hint.setAttribute('aria-live', 'polite');

  cards[0].parentNode.insertBefore(hint, cards[0]);
  cards[0].parentNode.insertBefore(bar, hint);

  var current = 'all';

  function apply(cat) {
    current = cat;
    var shown = 0;
    cards.forEach(function (card) {
      var ok = cat === 'all' || has(card, cat);
      card.hidden = !ok;
      if (ok) shown++;
    });
    [].forEach.call(bar.querySelectorAll('.def-f'), function (b) {
      var on = b.getAttribute('data-cat') === cat;
      b.classList.toggle('on', on);
      b.setAttribute('aria-pressed', on ? 'true' : 'false');
    });
    hint.textContent = HINT[cat] + ' (' + ar(shown) + ' من ' + ar(cards.length) + ')';
  }

  bar.addEventListener('click', function (e) {
    var b = e.target.closest('.def-f');
    if (!b) return;
    apply(b.getAttribute('data-cat'));
  });

  apply('all');
})();
