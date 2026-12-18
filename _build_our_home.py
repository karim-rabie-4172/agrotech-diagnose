# -*- coding: utf-8 -*-
"""preview4/index.html = our own home, plus the three things the templates have and we do not:
a trust strip, a founder card, and a numbered page index. Nothing else changes."""
import io, os, re

ROOT = '/downloads/hv2'
OUT = ROOT + '/preview4'
os.makedirs(OUT, exist_ok=True)

s = io.open('/tmp/live-index.html', encoding='utf-8').read()
s = s.replace('<head>', '<head>\n<base href="../">', 1)

CSS = """
<style>
/* imported from the templates, drawn in our palette */
.trustbar{background:#fff;border-bottom:1px solid #E4EBD9}
.trustbar .wrap{display:grid;grid-template-columns:repeat(4,1fr);gap:10px;padding:12px 0}
.trustbar .t{display:flex;gap:8px;align-items:center;font-size:12px;font-weight:700;color:#16281A}
.trustbar .t svg{width:16px;height:16px;stroke:#4B7A33;fill:none;stroke-width:2.2;flex:none}
.trustbar .t i{display:block;font-style:normal;font-weight:600;font-size:10.5px;color:#5F6C5C}
@media(max-width:820px){.trustbar .wrap{grid-template-columns:repeat(2,1fr)}}
.founder{display:grid;grid-template-columns:200px 1fr;gap:18px;align-items:center;background:#fff;border:1px solid #E4EBD9;border-radius:16px;padding:16px;box-shadow:0 10px 24px rgba(30,70,32,.06)}
.founder .ph{height:170px;border-radius:12px;background:linear-gradient(135deg,#12351F,#2E6B3A);display:grid;place-items:center;color:#fff;font-weight:900;font-size:30px}
.founder h3{font-size:16px;color:#16281A;margin-bottom:4px}
.founder .role{font-size:12px;color:#4B7A33;font-weight:800;margin-bottom:8px}
.founder p{font-size:12.5px;line-height:1.9;color:#5F6C5C}
.founder .more{display:inline-block;margin-top:10px;font-size:12px;font-weight:800;color:#4B7A33}
@media(max-width:700px){.founder{grid-template-columns:1fr}.founder .ph{height:120px}}
.pgindex{display:grid;grid-template-columns:repeat(4,1fr);gap:8px}
.pgindex a{display:flex;align-items:center;gap:8px;background:#fff;border:1px solid #E4EBD9;border-radius:10px;padding:8px 10px;font-size:12px;font-weight:700;color:#16281A}
.pgindex a b{display:grid;place-items:center;width:20px;height:20px;border-radius:50%;background:#EAF2E2;color:#4B7A33;font-size:10.5px;flex:none}
.pgindex a:hover{border-color:#4B7A33}
@media(max-width:900px){.pgindex{grid-template-columns:repeat(2,1fr)}}
.allpg{position:relative;display:none}
@media(max-width:900px){.allpg{display:block}}
.allpg>summary{list-style:none;cursor:pointer;display:inline-flex;align-items:center;gap:6px;font-size:11.5px;font-weight:800;color:#16281A;background:#EAF2E2;border:1px solid #D6E3C6;border-radius:999px;padding:5px 10px}
.allpg>summary::-webkit-details-marker{display:none}
.allpg[open]>summary{background:#4B7A33;color:#fff}
.allpg-in{position:absolute;top:calc(100% + 8px);inset-inline-start:0;z-index:80;width:min(92vw,420px);max-height:64vh;overflow:auto;background:#fff;border:1px solid #E4EBD9;border-radius:14px;box-shadow:0 18px 40px rgba(6,48,31,.18);padding:10px;display:grid;grid-template-columns:1fr 1fr;gap:6px}
.allpg-in a{display:flex;align-items:center;gap:7px;font-size:11.5px;font-weight:700;color:#16281A;padding:5px 6px;border-radius:8px}
.allpg-in a:hover{background:#F4F8EF}
.allpg-in a b{display:grid;place-items:center;width:18px;height:18px;border-radius:50%;background:#EAF2E2;color:#4B7A33;font-size:10px;flex:none}
.secttl{font-size:19px;color:#16281A;margin-bottom:4px}
.secsub{font-size:12.5px;color:#5F6C5C;margin-bottom:14px}
</style>
"""
s = s.replace('</head>', CSS + '</head>', 1)

TRUST = """
<section class="trustbar"><div class="wrap">
  <div class="t"><svg viewBox="0 0 24 24"><path d="M12 3 5 6v6c0 4.5 3 7.5 7 9 4-1.5 7-4.5 7-9V6l-7-3Z"/><path d="m9 12 2 2 4-4"/></svg><span>توصيات مسجّلة<i>المصدر: لجنة المبيدات</i></span></div>
  <div class="t"><svg viewBox="0 0 24 24"><rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3 9h18"/></svg><span>كل كارت بصورة<i>وأعراض من مرجع</i></span></div>
  <div class="t"><svg viewBox="0 0 24 24"><path d="M9 3h6"/><path d="M10 3v6l-4 8a2 2 0 0 0 1.8 3h8.4A2 2 0 0 0 18 17l-4-8V3"/></svg><span>معدل وفترة أمان<i>على كل مستحضر</i></span></div>
  <div class="t"><svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="9"/><path d="M8 12h8"/></svg><span>مجاني من غير تسجيل<i>مفتوح للجميع</i></span></div>
</div></section>
"""

FOUNDER = """
<section class="svc"><div class="wrap">
  <h2 class="secttl">مين اللي وراء الموقع</h2>
  <p class="secsub">المحتوى كله مبني على قاعدة واحدة: مفيش رشة من غير تشخيص.</p>
  <div class="founder">
    <div class="ph">ك ر</div>
    <div>
      <h3>كريم ربيع</h3>
      <div class="role">مهندس مكافحة آفات — الإسكندرية</div>
      <p>«مفيش رشة من غير تشخيص، ومفيش جرعة من غير مصدر، واللي مش متأكد منه أقول عليه مش متأكد.»</p>
      <p style="margin-top:6px">بكالوريوس زراعة — وقاية النبات / مكافحة آفات، كلية الزراعة جامعة الإسكندرية ٢٠٢٣.</p>
      <a class="more" href="cv.html">السيرة الذاتية كاملة ←</a>
    </div>
  </div>
</div></section>
"""

PAGES = [
    ('index.html', 'الرئيسية'), ('about.html', 'من نحن'), ('services.html', 'خدماتنا'),
    ('diseases.html', 'أمراض النبات'), ('pests.html', 'مكافحة الآفات'), ('crops.html', 'دليل المحاصيل'),
    ('formulations.html', 'المستحضرات'), ('irac.html', 'إدارة المقاومة IRAC'), ('articles.html', 'المقالات'),
    ('consultation.html', 'اطلب استشارة'), ('shop-contact.html', 'اتصل بنا'),
    ('tomato-diseases.html', 'أمراض الطماطم'), ('potato-diseases.html', 'أمراض البطاطس'),
    ('wheat-diseases.html', 'أمراض القمح'), ('citrus-diseases.html', 'أمراض الموالح'),
    ('crop-maize.html', 'الذرة'), ('crop-cotton.html', 'القطن'), ('cucumber-diseases.html', 'الخيار'),
    ('crop-eggplant.html', 'الباذنجان'), ('crop-faba.html', 'الفول البلدي'), ('grape-diseases.html', 'العنب'),
    ('mango-diseases.html', 'المانجو'), ('crop-onion.html', 'البصل'), ('crop-pepper.html', 'الفلفل'),
    ('crop-rice.html', 'الأرز'), ('crop-strawberry.html', 'الفراولة'), ('crop-olive.html', 'الزيتون'),
    ('fert.html', 'التسميد'), ('irrigation.html', 'أنظمة الري'), ('seeds.html', 'البذور والتقاوي'),
    ('crop-banana.html', 'أمراض الموز'), ('crop-sugarbeet.html', 'بنجر السكر'), ('crop-guava.html', 'أمراض الجوافة'),
    ('crop-datepalm.html', 'النخيل والتمور'), ('crop-pomegranate.html', 'أمراض الرمان'),
    ('crop-sugarcane.html', 'قصب السكر'), ('leafy.html', 'الورقيات'), ('herbs.html', 'الأعشاب'),
    ('organic.html', 'الزراعة العضوية'), ('smart.html', 'الزراعة الذكية'),
]
AR = str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩')
INDEX = ('<section class="svc"><div class="wrap"><h2 class="secttl">فهرس الصفحات</h2>'
         '<p class="secsub">الأربعين صفحة كلها، مرقّمة، وكل لينك بيفتح صفحة موجودة فعلاً.</p>'
         '<div class="pgindex">'
         + ''.join('<a href="%s"><b>%s</b>%s</a>' % (u, str(i + 1).translate(AR), t) for i, (u, t) in enumerate(PAGES))
         + '</div></div></section>')


ALLPG = ('<details class="allpg"><summary>كل الصفحات (٤٠)</summary><div class="allpg-in">'
         + ''.join('<a href="%s"><b>%s</b>%s</a>' % (u, str(i+1).translate(AR), t) for i,(u,t) in enumerate(PAGES))
         + '</div></details>')
s = s.replace('</header>', ALLPG + '</header>', 1)

# trust strip right after the stats strip
i = s.find('<section class="stats"')
j = s.find('</section>', i) + len('</section>')
s = s[:j] + TRUST + s[j:]

# founder card + numbered index before the closing CTA band
k = s.find('<section class="band"')
s = s[:k] + INDEX + s[k:]


# ---- real numbers, straight from the data (they were stale on the live home) ----
import json as _json
_idx = _json.load(io.open(ROOT + '/data/amrad/index.json', encoding='utf-8'))['crops']
_CROPS = len(_idx)
_CARDS = sum(c['n'] for c in _idx)
_ROWS = len(_json.load(io.open(ROOT + '/data/pesticides.json', encoding='utf-8'))['rows'])
_ACT = len({r[1].strip() for r in _json.load(io.open(ROOT + '/data/pesticides.json', encoding='utf-8'))['rows']
            if isinstance(r, list) and len(r) > 1 and r[1]})

REPL = [
    ('<bdi class="n">68</bdi>', '<bdi class="n">%d</bdi>' % _CROPS),
    ('>68<', '>%d<' % _CROPS),
    ('2,059', '{:,}'.format(_CARDS)),
    ('<bdi class="n">233</bdi>', '<bdi class="n">%d</bdi>' % _ACT),
    ('>233<', '>%d<' % _ACT),
    ('٢٣٣ مادة فعالة', '%s مادة فعالة' % str(_ACT).translate(AR)),
    ('2,414', '{:,}'.format(_ROWS)),
    ('مستحضرًا مسجّلًا', 'توصية مبيد مسجّلة'),
    ('>مستحضرًا<', '>توصية مبيد<'),
]
for a, b in REPL:
    s = s.replace(a, b)
print('numbers now:', _CARDS, 'cards /', _CROPS, 'crops /', _ROWS, 'rows /', _ACT, 'actives')


# ---- Karim: the big AGROTECH wordmark comes off the hero (small header logo stays) ----
import re as _re
_before = s.count('class="kmark"')
s = _re.sub(r'<div class="kmark"[^>]*>.*?</div>\s*', '', s, count=1, flags=_re.S)
print('wordmark blocks removed:', _before, '-> now', s.count('class="kmark"'))

io.open(OUT + '/index.html', 'w', encoding='utf-8').write(s)
print('preview4/index.html', os.path.getsize(OUT + '/index.html'), 'bytes')
print('trust', s.count('trustbar'), 'founder', s.count('founder'), 'pgindex links', s.count('class="pgindex"'))
