# -*- coding: utf-8 -*-
"""home-sample.html — عينة للصفحة الأولى بروح learn.agrogatemasr.com بمحتوى أجروتك الحقيقي."""
import io, os, re, json

ROOT = '/tmp/agro'
os.chdir(ROOT)
s = io.open('index.html', encoding='utf-8').read()

# عدد المحاصيل والمستحضرات من الداتا
crops_n = len(json.load(open('data/crop-content.json', encoding='utf-8')))
book = json.load(open('data/book2026.json', encoding='utf-8'))
prod_n = len(book.get('products', []))
book_years = sorted({str(p.get('yr')) for p in book.get('products', []) if p.get('yr')})
book_year = book_years[-1] if book_years else '2026'

# روابط حقيقية من الصفحة الحالية
hrefs = dict(re.findall(r'<a[^>]+href="([^"]+)"[^>]*>\s*<h3[^>]*>([^<]+)</h3>', s))
def href_for(name, default):
    for k, v in hrefs.items():
        if name in v:
            return k
    return default

# حدود الهيرو ونهاية المحتوى القديم
h = s.index('<section class="hero"')
he = s.index('</section>', h) + len('</section>')
old_start = s.rindex('<section', 0, s.index('id="contact"'))

CSS = '''<style id="hx-css">
.hx{--g:#0b2e22;--g2:#14503a;--gold:#c8a24a;--ink:#16211c;--cream:#fbf9f3;font-family:inherit;color:var(--ink);background:#fffdf8}
.hx *{box-sizing:border-box}
.hx .hx-in{max-width:1180px;margin:0 auto;padding:0 18px}
.hx-tiles{display:grid;grid-template-columns:repeat(5,1fr);gap:0;background:#fff}
.hx-tile{display:flex;flex-direction:column;justify-content:center;align-items:center;gap:8px;padding:18px 10px;min-height:96px;text-decoration:none;color:#123;font-weight:900;font-size:15px;text-align:center;line-height:1.4;border-inline-end:1px solid rgba(0,0,0,.06)}
.hx-tile svg{width:26px;height:26px;stroke:#1c3a2a;fill:none;stroke-width:1.7;stroke-linecap:round;stroke-linejoin:round}
.hx-tile.t1{background:#e6e483}.hx-tile.t2{background:#cfe3f2}.hx-tile.t3{background:#dfeecb}.hx-tile.t4{background:#f6e2c8}.hx-tile.t5{background:#e9dff2}
.hx-tile:hover{filter:brightness(.96)}
.hx-src{background:#fff;padding:14px 0 22px;border-bottom:1px solid #eee}
.hx-src .hx-in{display:flex;flex-wrap:wrap;align-items:center;justify-content:center;gap:14px 26px}
.hx-src b{font-size:13px;color:#6b7a70;font-weight:800}
.hx-src span{font-size:14px;font-weight:900;color:#1c3a2a;background:#f4f1e6;border:1px solid #e6e0cf;border-radius:999px;padding:6px 14px}
.hx-band{background:#efeeea;padding:34px 0}
.hx-band .hx-in{position:relative}
.hx-slider{display:flex;gap:16px;overflow-x:auto;scroll-snap-type:x mandatory;padding:4px 0 8px;scrollbar-width:none}
.hx-slider::-webkit-scrollbar{display:none}
.hx-sld{flex:0 0 340px;scroll-snap-align:start;background:#fff;border-radius:18px;overflow:hidden;box-shadow:0 8px 22px rgba(11,46,34,.08);text-decoration:none;color:inherit}
.hx-sld img{width:100%!important;height:170px!important;object-fit:cover!important;max-width:none!important;display:block}
.hx-sld div{padding:14px 16px}
.hx-sld b{display:block;font-size:17px;font-weight:900;color:var(--g);margin-bottom:4px}
.hx-sld small{font-size:13px;color:#5b6b62;font-weight:700}
.hx-h2{font-size:26px;font-weight:900;color:var(--g);margin:0 0 4px;text-align:center}
.hx-sub{text-align:center;color:#5b6b62;font-weight:700;font-size:14px;margin:0 0 22px}
.hx-about{background:#fff;padding:46px 0}
.hx-about p{max-width:900px;margin:0 auto;text-align:center;font-size:19px;line-height:2;color:#22302a;font-weight:600}
.hx-about p b{color:var(--g);font-weight:900}
.hx-icons{background:#fff;padding:10px 0 40px}
.hx-ic-row{display:flex;gap:8px;justify-content:space-between;align-items:flex-start;flex-wrap:nowrap;overflow-x:auto;scrollbar-width:none}
.hx-ic-row::-webkit-scrollbar{display:none}
.hx-ic{flex:0 0 128px;text-align:center;text-decoration:none;color:inherit}
.hx-ic span.av{display:flex;align-items:center;justify-content:center;width:74px;height:74px;margin:0 auto 10px;border-radius:50%;background:#f4f1e6;border:1px solid #e6e0cf;font-size:26px;font-weight:900;color:var(--g2)}
.hx-ic b{display:block;font-size:14.5px;font-weight:900;color:#1c3a2a}
.hx-ic small{display:block;font-size:12px;color:#7a8a80;font-weight:700;margin-top:2px}
.hx-grid{background:#fff;padding:0 0 46px}
.hx-gg{display:grid;grid-template-columns:1fr 1fr;gap:22px;align-items:stretch}
.hx-cell{background:#fff;border:1px solid #eee9db;border-radius:20px;padding:22px}
.hx-cell.photo{padding:0;overflow:hidden;border:none;min-height:280px}
.hx-cell.photo img{width:100%!important;height:100%!important;min-height:280px;object-fit:cover!important;max-width:none!important;display:block}
.hx-feats{display:grid;grid-template-columns:repeat(3,1fr);gap:16px}
.hx-feat{text-align:center;padding:6px}
.hx-feat i{display:flex;align-items:center;justify-content:center;width:62px;height:62px;margin:0 auto 10px;border-radius:16px;background:#f4f1e6;border:1px solid #e6e0cf}
.hx-feat i svg{width:30px;height:30px;stroke:var(--g2);fill:none;stroke-width:1.6;stroke-linecap:round;stroke-linejoin:round}
.hx-feat b{display:block;font-size:15.5px;font-weight:900;color:#1c3a2a}
.hx-feat small{font-size:12.5px;color:#7a8a80;font-weight:700;line-height:1.6}
.hx-serv{background:#3d6350;padding:26px 0}
.hx-serv .hx-in{display:grid;grid-template-columns:repeat(6,1fr);gap:10px}
.hx-serv a{text-align:center;text-decoration:none;color:#eaf2ec;font-size:13px;font-weight:900;display:flex;flex-direction:column;align-items:center;gap:8px}
.hx-serv svg{width:30px;height:30px;stroke:#cfe3d4;fill:none;stroke-width:1.5;stroke-linecap:round;stroke-linejoin:round}
@media(max-width:900px){
 .hx-tiles{grid-template-columns:1fr}
 .hx-tile{min-height:0;padding:14px 16px;flex-direction:row;justify-content:flex-start;font-size:15px;border-inline-end:none;border-bottom:1px solid rgba(0,0,0,.06);border-radius:999px;margin:8px 14px}
 .hx-tiles{background:#fff;padding:6px 0 12px}
 .hx-gg{grid-template-columns:1fr}
 .hx-serv .hx-in{grid-template-columns:repeat(3,1fr);gap:18px 8px}
 .hx-about p{font-size:16px;line-height:1.95}
 .hx-h2{font-size:21px}
 .hx-sld{flex:0 0 78%}
 .hx-ic{flex:0 0 104px}
 .hx-ic span.av{width:60px;height:60px;font-size:21px}
}
</style>'''

TILES = [
    ('t1', 'توصيات المبيدات ' + book_year, href_for('المستحضرات', 'actives.html'),
     '<path d="M4 4h11a3 3 0 0 1 3 3v13H7a3 3 0 0 0-3 3V4Z"/><path d="M8 9h6M8 13h6"/>'),
    ('t2', 'دليل أمراض النبات', href_for('دليل الأمراض', 'amrad.html'),
     '<circle cx="11" cy="11" r="6"/><path d="M20 20l-4.2-4.2"/>'),
    ('t3', 'ملفات المحاصيل', href_for('دليل المحاصيل', 'crops.html'),
     '<path d="M12 21V8"/><path d="M12 9c0-3 2-5.5 5.5-5.5C17.5 6.5 15 9 12 9z"/><path d="M12 9c0-3-2-5.5-5.5-5.5C6.5 6.5 9 9 12 9z"/>'),
    ('t4', 'المستحضرات والمواد الفعالة', 'actives.html',
     '<path d="M9 3h6v4l4 8a4 4 0 0 1-3.6 5.8H8.6A4 4 0 0 1 5 15l4-8V3Z"/><path d="M7.5 14h9"/>'),
    ('t5', 'المكتبة والمقالات', href_for('المكتبة', 'library.html'),
     '<path d="M4 5h6v15H4zM14 5h6v15h-6z"/><path d="M10 8h4v12h-4z"/>'),
]
tiles_html = ''.join(
    f'<a class="hx-tile {c}" href="{u}"><svg viewBox="0 0 24 24">{p}</svg><span>{t}</span></a>'
    for c, t, u, p in TILES)

SLIDES = [
    ('images/heroes/tomato.jpg', 'الطماطم', 'أمراض وأفات وبرنامج رش', 'crop-tomato.html'),
    ('images/heroes/pepper.jpg', 'الفلفل', '٢١ مدخل وأهم المستحضرات', 'crop-pepper.html'),
    ('images/heroes/chili.jpg', 'الشطة', 'زراعة ومكافحة زراعية', 'crop-chili.html'),
]
slides_html = ''.join(
    f'<a class="hx-sld" href="{u}"><img src="{i}" alt="{t}" loading="lazy"><div><b>{t}</b><small>{d}</small></div></a>'
    for i, t, d, u in SLIDES)

ICONS = [
    ('طماطم', '٧١ مدخل', 'crop-tomato.html'),
    ('فلفل', '٢١ مدخل', 'crop-pepper.html'),
    ('شطة', 'ملف جديد', 'crop-chili.html'),
    ('خيار', 'ملف المحصول', 'crop-cucumber.html'),
    ('بطيخ', 'ملف المحصول', 'crop-watermelon.html'),
    ('عنب', 'ملف المحصول', 'crop-grape.html'),
]
icons_html = ''.join(
    f'<a class="hx-ic" href="{u}"><span class="av">{t[:1]}</span><b>{t}</b><small>{d}</small></a>'
    for t, d, u in ICONS)

FEATS = [
    ('ملفات المحاصيل', f'{crops_n} محصول', '<path d="M12 21V8"/><path d="M12 9c0-3 2-5.5 5.5-5.5C17.5 6.5 15 9 12 9z"/><path d="M12 9c0-3-2-5.5-5.5-5.5C6.5 6.5 9 9 12 9z"/>'),
    ('دليل الأمراض', 'أعراض بالصور', '<circle cx="11" cy="11" r="6"/><path d="M20 20l-4.2-4.2"/>'),
    ('المستحضرات', f'{prod_n} مستحضر', '<path d="M9 3h6v4l4 8a4 4 0 0 1-3.6 5.8H8.6A4 4 0 0 1 5 15l4-8V3Z"/>'),
]
feats_html = ''.join(
    f'<a class="hx-feat" href="#" style="text-decoration:none"><i><svg viewBox="0 0 24 24">{p}</svg></i><b>{t}</b><small>{d}</small></a>'
    for t, d, p in FEATS)

SERV = [
    ('تشخيص بالصور', '<circle cx="11" cy="11" r="6"/><path d="M20 20l-4.2-4.2"/>'),
    ('برنامج رش', '<path d="M5 8h9l3 4H5z"/><path d="M8 8V5h6v3"/>'),
    ('حاسبة المبيد', '<rect x="5" y="3" width="14" height="18" rx="2"/><path d="M8 7h8M8 11h3M13 11h3M8 15h3M13 15h3"/>'),
    ('ملفات المحاصيل', '<path d="M12 21V8"/><path d="M12 9c0-3 2-5.5 5.5-5.5C17.5 6.5 15 9 12 9z"/>'),
    ('توصيات ' + book_year, '<path d="M4 4h11a3 3 0 0 1 3 3v13H7a3 3 0 0 0-3 3V4Z"/>'),
    ('المكتبة', '<path d="M4 5h6v15H4zM14 5h6v15h-6z"/>'),
]
serv_html = ''.join(
    f'<a href="#"><svg viewBox="0 0 24 24">{p}</svg><span>{t}</span></a>' for t, p in SERV)

NEW = f'''{CSS}
<div class="hx">

  <nav class="hx-tiles" aria-label="أقسام الموقع">{tiles_html}</nav>

  <section class="hx-src"><div class="hx-in">
    <b>مصادر نبني عليها:</b>
    <span>لجنة المبيدات — وزارة الزراعة</span>
    <span>مركز البحوث الزراعية — VERCON</span>
    <span>كتاب التوصيات {book_year}</span>
  </div></section>

  <section class="hx-band">
    <div class="hx-in">
      <h2 class="hx-h2">استكشف محصولك</h2>
      <p class="hx-sub">ملف كامل لكل محصول: الأعراض، المكافحة، والمستحضر المسجّل بمعدله وفترة أمانه</p>
      <div class="hx-slider">{slides_html}</div>
    </div>
  </section>

  <section class="hx-about"><div class="hx-in">
    <p><b>أجرو تيك</b> دليل مصري عملي لأمراض النبات والآفات ونقص العناصر: صورة العَرَض، وصف اللي بتشوفه في الحقل، والمكافحة الزراعية، والمستحضر المسجّل بمعدله وفترة أمانه ورقم صفحة التوصية. المحتوى مبني على مصادر رسمية — توصيات لجنة المبيدات ومركز البحوث الزراعية — وكل رقم في الموقع مربوط بمصدره.</p>
  </div></section>

  <section class="hx-icons"><div class="hx-in">
    <h2 class="hx-h2">محاصيل عليها شغل جاهز</h2>
    <p class="hx-sub">افتح المحصول تلاقي الأمراض والآفات وبرنامج الرش في صفحة واحدة</p>
    <div class="hx-ic-row">{icons_html}</div>
  </div></section>

  <section class="hx-grid"><div class="hx-in">
    <div class="hx-gg">
      <div class="hx-cell"><div class="hx-feats">{feats_html}</div>
        <p style="margin:18px 0 0;font-size:14px;line-height:1.9;color:#5b6b62;font-weight:700">كل قسم مبني على مصدر: أعراض موثّقة، مستحضرات مسجّلة، وأرقام من كتاب التوصيات.</p>
      </div>
      <div class="hx-cell photo"><img src="images/heroes/tomato.jpg" alt="نبات طماطم في الحقل" loading="lazy"></div>
    </div>
  </div></section>

  <section class="hx-serv"><div class="hx-in">{serv_html}</div></section>
</div>
'''

out = s[:he] + '\n' + NEW + '\n' + s[old_start:]
# تعديل الهيد فقط
out = out.replace('<title>أمراض النبات والآفات — تشخيص بالصور وبرنامج رش | اجرو تيك</title>',
                  '<title>أجرو تيك — عينة الصفحة الأولى (home-sample)</title>')

# ٥) شيل وردمارك AGROTECH الكبير من الهيرو (طلب: مفيش وردمارك كبير تحت الهيدر)
out = re.sub(r'\s*<div class="kmark" role="img" aria-label="AGROTECH">.*?</div>\s*', '\n', out, count=1, flags=re.S)
print('kmark removed:', 'kmark' not in out)

io.open('home-sample.html', 'w', encoding='utf-8').write(out)
print('written', len(out), 'crops', crops_n, 'prod', prod_n, 'book_year', book_year)
print('links', {t: u for c, t, u, p in TILES})
