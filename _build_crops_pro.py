"""Build the standalone crop directory. The standard crops page is read-only."""
import json
import re
from html import escape
from pathlib import Path

AR = str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩')

def ar(n):
    return str(n).translate(AR)


def data(name):
    return json.loads(Path(f'data/{name}.json').read_text(encoding='utf-8'))


crops = data('crops')
nav = {c['key']: c for g in data('amrad-nav')['groups'] for c in g['crops']}
disease_types = {'fungal', 'bacterial', 'viral', 'nematode', 'other'}
assert {c['key'] for c in crops} == nav.keys()
stats = (
    (len(crops), 'محصول'),
    (sum(len(s['cards']) for s in data('amrad')['sections']), 'بطاقة تشخيص'),
    (len(data('actives-ar')), 'مادة فعالة'),
    (len(data('book2026')['products']), 'مستحضر · دليل ٢٠٢٦'),
    (len(list(Path().glob('article-*.html'))), 'مقالة'),
)
stat_markup = '\n'.join(f'<li><strong>{ar(n)}</strong><span>{label}</span></li>' for n, label in stats)
arrow = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M19 12H5m6-6-6 6 6 6"/></svg>'
card_markup = []
for i, c in enumerate(crops):
    key, name, sec = c['key'], escape(c['name']), c['section']
    href, img = f'crop-{key}.html', f'images/heroes/{key}.jpg'
    assert Path(href).is_file() and Path(img).is_file(), key
    n = sum(len(t['items']) for t in nav[key]['types'] if t['sec'] in disease_types)
    if n == 0:
        label = 'لا أمراض مدرجة'
    elif n == 1:
        label = 'مرض واحد'
    elif n == 2:
        label = 'مرضان'
    else:
        label = f'{ar(n)} {"أمراض" if n <= 10 else "مرضًا"}'
    lazy = ' loading="lazy" decoding="async"' if i >= 8 else ''
    card_markup.append(f'''<li data-category="{sec}"><a class="cp-card" href="{href}">
        <img src="{img}" alt="" width="320" height="200"{lazy}>
        <div class="cp-card-info"><h3>{name}</h3><span class="cp-count">{label}</span><span class="cp-arrow">{arrow}</span></div>
      </a></li>''')

shell = Path('crops.html').read_text(encoding='utf-8')
head, rest = shell.split('</head>', 1)
header = re.search(r'<header\b[^>]*>.*?</header>', rest, re.S).group()
footer = re.search(r'<div class="tb tb-bot">.*?(?=<div class="drw")', rest, re.S).group().strip()
drawer = re.search(r'<div class="drw".*?</script>', rest, re.S).group()
back = next(s for s in re.findall(r'<script>.*?</script>', rest, re.S) if "closest('.agback')" in s)
head = re.sub(r'<title>.*?</title>', '<title>دليل المحاصيل | اجرو تيك جروب</title>', head)
head += '\n<link rel="stylesheet" href="crops-pro.css">\n'
page = f'''{head}</head>
<body>
{header}
<main class="cp-page">
  <section class="cp-hero" aria-labelledby="cp-title">
    <div class="cp-inner">
      <span class="cp-eyebrow"><i aria-hidden="true"></i> مكتبة أجرو تيك الزراعية</span>
      <h1 id="cp-title">دليل المحاصيل</h1>
      <p>اتعرّف على محاصيل مصر وأمراضها وآفاتها، واقرأ دليل الزراعة لكل محصول.</p>
      <form class="cp-search" action="search.html" role="search" aria-label="البحث في دليل المحاصيل">
        <input type="search" name="q" placeholder="دور على محصول أو مرض أو مستحضر" aria-label="دور على محصول أو مرض أو مستحضر" required>
        <button type="submit"><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="10.5" cy="10.5" r="5.5"/><path d="m15 15 4 4"/></svg>بحث</button>
      </form>
    </div>
  </section>
  <div class="cp-inner cp-content">
    <ul class="cp-stats" aria-label="أرقام دليل أجرو تيك">
      {stat_markup}
    </ul>
    <section class="cp-directory" aria-labelledby="cp-directory-title">
      <div class="cp-directory-head">
        <h2 id="cp-directory-title">تصفّح المحاصيل</h2>
        <div class="cp-filters" aria-label="تصفية المحاصيل" hidden>
          <button type="button" data-filter="all" aria-pressed="true">الكل</button>
          <button type="button" data-filter="veg" aria-pressed="false">خضروات</button>
          <button type="button" data-filter="fruit" aria-pressed="false">فواكه</button>
          <button type="button" data-filter="field" aria-pressed="false">محاصيل حقلية</button>
        </div>
      </div>
      <p class="cp-announce" aria-live="polite"></p>
      <ul class="cp-grid">
      {chr(10).join(card_markup)}
      </ul>
    </section>
  </div>
</main>
{footer}
{drawer}
{back}
<script>
(() => {{
  const filters = document.querySelector('.cp-filters');
  const cards = [...document.querySelectorAll('.cp-grid > li')];
  filters.hidden = false;
  filters.addEventListener('click', event => {{
    const chosen = event.target.closest('button[data-filter]');
    if (!chosen) return;
    const filter = chosen.dataset.filter;
    [...filters.children].forEach(button => button.setAttribute('aria-pressed', button === chosen));
    cards.forEach(card => {{ card.hidden = filter !== 'all' && card.dataset.category !== filter; }});
    const count = cards.filter(card => !card.hidden).length;
    document.querySelector('.cp-announce').textContent = 'عدد المحاصيل المعروضة: ' + count.toLocaleString('ar-EG');
  }});
}})();
</script>
</body>
</html>
'''
Path('crops-pro.html').write_text(page, encoding='utf-8')
print('crops-pro.html', stats)
