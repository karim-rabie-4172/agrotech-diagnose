# -*- coding: utf-8 -*-
"""Add into OUR design what the templates carry and we lack:
   - the nine pages the 40-page list needs (services, pests, consultation, irrigation, seeds,
     leafy, herbs, organic, smart)
   - four components we do not have: trust strip, founder card, numbered page index, prev/next, tips
Output goes to preview4/ with <base href="../"> so every relative link and asset resolves as if
the page were already at the repo root. Nothing is published."""
import io, json, os, re

ROOT = '/downloads/hv2'
OUT = ROOT + '/preview4'
os.makedirs(OUT, exist_ok=True)
AR = str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩')


def an(n):
    return str(n).translate(AR)


def clean(t):
    return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', t or '')).strip()


def short(txt, n=90):
    t = clean(txt)
    return t if len(t) <= n else t[:n].rsplit(' ', 1)[0].rstrip('،.,؛') + '…'


# ---------- shell: our live faq page = our design, our header, our footer ----------
faq = io.open('/tmp/shell-faq.html', encoding='utf-8').read()
PREFIX = faq[:faq.find('<section class="ph-hero"')]
SUFFIX = faq[faq.find('<footer'):]
PREFIX = PREFIX.replace('<head>', '<head>\n<base href="../">', 1)
live = io.open('/tmp/live-index.html', encoding='utf-8').read()
_bs = live.find('<section class="band"')
BAND = live[_bs:live.find('</section>', _bs) + 10]

COMPCSS = """
.stats{background:#fff;border-top:1px solid #E4EBD9;border-bottom:1px solid #E4EBD9;margin:0 0 6px}
.stats .wrap{display:grid;grid-template-columns:repeat(4,1fr);gap:8px;padding:14px 0}
.stats .st{display:flex;align-items:center;gap:8px}
.stats .st .ic{width:30px;height:30px;border-radius:9px;background:#EAF2E2;display:grid;place-items:center;color:#4B7A33;flex:none}
.stats .st .ic svg{width:16px;height:16px}
.stats .st b{display:block;font-size:17px;color:#16281A;line-height:1.2}
.stats .st span{display:block;font-size:11px;color:#5F6C5C;margin-top:1px}
@media(max-width:760px){.stats .wrap{grid-template-columns:repeat(2,1fr)}}
.svc{padding:26px 0}
.svc .wrap{max-width:1180px;margin:0 auto;padding:0 16px}
.cards{display:grid;grid-template-columns:repeat(4,1fr);gap:14px}
@media(max-width:1000px){.cards{grid-template-columns:repeat(2,1fr)}}
@media(max-width:620px){.cards{grid-template-columns:1fr}}
.card{display:flex;flex-direction:column;background:#fff;border:1px solid #E4EBD9;border-radius:14px;padding:14px 14px 12px;box-shadow:0 8px 18px rgba(30,70,32,.05);transition:transform .16s,box-shadow .16s}
.card:hover{transform:translateY(-3px);box-shadow:0 14px 28px rgba(30,70,32,.11)}
.card .top{display:flex;align-items:flex-start;justify-content:space-between;gap:8px}
.card .thumb{width:64px;height:64px;border-radius:10px;object-fit:cover}
.card .badge{font-size:10.5px;font-weight:800;color:#4B7A33;background:#EAF2E2;border-radius:999px;padding:3px 8px}
.card h3{font-size:14.5px;font-weight:800;color:#16281A;margin-top:10px}
.card p{font-size:12px;line-height:1.85;color:#5F6C5C;margin-top:6px;flex:1}
.card .foot{display:flex;align-items:center;justify-content:space-between;gap:8px;margin-top:12px;border-top:1px solid #EEF3E8;padding-top:9px}
.card .foot span{font-size:11px;font-weight:700;color:#4B7A33}
.card .foot .go{width:26px;height:26px;border-radius:50%;background:#4B7A33;display:flex;align-items:center;justify-content:center}
.card .foot .go svg{width:13px;height:13px;stroke:#fff;fill:none;stroke-width:2.2}
.band{background:#12351F;color:#fff;padding:26px 0}
.band .wrap{max-width:1180px;margin:0 auto;padding:0 16px;display:grid;gap:14px;grid-template-columns:1fr 1fr}
.band .bx h4{font-size:15px;margin-bottom:6px}
.band .bx p{font-size:12.5px;line-height:1.9;opacity:.9}
.band .go2{display:inline-flex;align-items:center;gap:6px;background:#25D366;color:#08301c;font-weight:800;font-size:12.5px;border-radius:10px;padding:9px 14px;margin-top:10px}
.band .go2 svg{width:15px;height:15px;fill:#08301c}
@media(max-width:760px){.band .wrap{grid-template-columns:1fr}}
"""

NEWCSS = "<style>" + COMPCSS + "</style>\n" + """
<style>
/* components imported from the templates, drawn in our own palette */
.trustbar{background:#fff;border-bottom:1px solid #E4EBD9}
.trustbar .wrap{display:grid;grid-template-columns:repeat(4,1fr);gap:10px;padding:12px 0}
.trustbar .t{display:flex;gap:8px;align-items:center;font-size:12px;font-weight:700;color:#16281A}
.trustbar .t svg{width:16px;height:16px;stroke:#4B7A33;fill:none;stroke-width:2.2;flex:none}
.trustbar .t i{display:block;font-style:normal;font-weight:600;font-size:10.5px;color:#5F6C5C}
@media(max-width:820px){.trustbar .wrap{grid-template-columns:repeat(2,1fr)}}
.founder{display:grid;grid-template-columns:200px 1fr;gap:18px;align-items:center;background:#fff;border:1px solid #E4EBD9;border-radius:16px;padding:16px;box-shadow:0 10px 24px rgba(30,70,32,.06)}
.founder .ph{height:170px;border-radius:12px;background:linear-gradient(135deg,#12351F,#2E6B3A);display:grid;place-items:center;color:#fff;font-weight:900;font-size:30px;letter-spacing:.05em}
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
.prevnext{display:flex;gap:10px;flex-wrap:wrap;margin:22px 0 0}
.prevnext a{flex:1 1 220px;background:#fff;border:1px solid #E4EBD9;border-radius:12px;padding:12px 14px;font-size:12.5px;font-weight:800;color:#16281A}
.prevnext a:hover{border-color:#4B7A33}
.prevnext a span{display:block;font-size:10.5px;font-weight:700;color:#5F6C5C;margin-bottom:2px}
.tipsbox{background:#F4F8EF;border:1px solid #E4EBD9;border-radius:14px;padding:14px 16px;margin-top:18px}
.tipsbox h3{font-size:13.5px;color:#16281A;margin-bottom:8px}
.tipsbox ul{list-style:none;display:grid;gap:7px}
.tipsbox li{font-size:12.5px;line-height:1.85;color:#3B4A38;padding-inline-start:16px;position:relative}
.tipsbox li::before{content:"";position:absolute;inset-inline-start:0;top:8px;width:6px;height:6px;border-radius:50%;background:#4B7A33}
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
PREFIX = PREFIX.replace('</head>', NEWCSS + '</head>', 1)

ICON = {
    'leaf': '<path d="M12 21c0-6 3-10 9-11 0 7-4 11-9 11Z"/><path d="M12 21C12 15 9 11 3 10c0 7 4 11 9 11Z"/>',
    'card': '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3 9h18"/>',
    'flask': '<path d="M9 3h6"/><path d="M10 3v6l-4 8a2 2 0 0 0 1.8 3h8.4A2 2 0 0 0 18 17l-4-8V3"/>',
    'calc': '<rect x="4" y="3" width="16" height="18" rx="2"/><path d="M8 7h8M8 11h3M13 11h3M8 15h3M13 15h3"/>',
    'bug': '<circle cx="12" cy="12" r="4"/><path d="M12 8V5M12 19v-3M8 12H4M20 12h-4M6.5 6.5 9 9M17.5 6.5 15 9M6.5 17.5 9 15M17.5 17.5 15 15"/>',
    'drop': '<path d="M12 3s6 6.5 6 10a6 6 0 0 1-12 0c0-3.5 6-10 6-10Z"/>',
    'seed': '<path d="M12 21V9"/><path d="M12 12c0-4 3-7 8-7 0 5-3 8-8 8Z"/><path d="M12 15c0-3-2-6-7-6 0 4 3 6 7 6Z"/>',
    'sun': '<circle cx="12" cy="12" r="4"/><path d="M12 2v3M12 19v3M2 12h3M19 12h3M4.9 4.9l2.1 2.1M17 17l2.1 2.1M19.1 4.9 17 7M7 17l-2.1 2.1"/>',
    'shield': '<path d="M12 3 5 6v6c0 4.5 3 7.5 7 9 4-1.5 7-4.5 7-9V6l-7-3Z"/>',
    'chat': '<path d="M4 5h16v11H9l-5 4V5Z"/>',
    'book': '<path d="M4 5h7a3 3 0 0 1 3 3v11a2 2 0 0 0-2-2H4Z"/><path d="M20 5h-4a3 3 0 0 0-3 3v11a2 2 0 0 1 2-2h5Z"/>',
    'qr': '<rect x="4" y="4" width="6" height="6"/><rect x="14" y="4" width="6" height="6"/><rect x="4" y="14" width="6" height="6"/><path d="M14 14h2v2h-2zM18 18h2v2h-2z"/>',
    'mic': '<rect x="9" y="3" width="6" height="11" rx="3"/><path d="M5 11a7 7 0 0 0 14 0M12 18v3"/>',
    'cloud': '<path d="M6 18a4 4 0 0 1 0-8 6 6 0 0 1 11.5 1.5A3.5 3.5 0 0 1 17.5 18Z"/>',
    'bell': '<path d="M6 9a6 6 0 0 1 12 0c0 5 2 6 2 6H4s2-1 2-6Z"/><path d="M10 20a2 2 0 0 0 4 0"/>',
    'tractor': '<path d="M4 16V9h7l2 4h5v3"/><circle cx="7" cy="17" r="2.5"/><circle cx="17" cy="17" r="2.5"/>',
    'list': '<path d="M8 6h12M8 12h12M8 18h12M4 6h.01M4 12h.01M4 18h.01"/>',
}



PAGES40 = [("index.html","الرئيسية"),("about.html","من نحن"),("services.html","خدماتنا"),("diseases.html","أمراض النبات"),("pests.html","مكافحة الآفات"),("crops.html","دليل المحاصيل"),("formulations.html","المستحضرات"),("irac.html","إدارة المقاومة IRAC"),("articles.html","المقالات"),("consultation.html","اطلب استشارة"),("shop-contact.html","اتصل بنا"),("tomato-diseases.html","أمراض الطماطم"),("potato-diseases.html","أمراض البطاطس"),("wheat-diseases.html","أمراض القمح"),("citrus-diseases.html","أمراض الموالح"),("crop-maize.html","الذرة"),("crop-cotton.html","القطن"),("cucumber-diseases.html","الخيار"),("crop-eggplant.html","الباذنجان"),("crop-faba.html","الفول البلدي"),("grape-diseases.html","العنب"),("mango-diseases.html","المانجو"),("crop-onion.html","البصل"),("crop-pepper.html","الفلفل"),("crop-rice.html","الأرز"),("crop-strawberry.html","الفراولة"),("crop-olive.html","الزيتون"),("fert.html","التسميد"),("irrigation.html","أنظمة الري"),("seeds.html","البذور والتقاوي"),("crop-banana.html","أمراض الموز"),("crop-sugarbeet.html","بنجر السكر"),("crop-guava.html","أمراض الجوافة"),("crop-datepalm.html","النخيل والتمور"),("crop-pomegranate.html","أمراض الرمان"),("crop-sugarcane.html","قصب السكر"),("leafy.html","الورقيات"),("herbs.html","الأعشاب"),("organic.html","الزراعة العضوية"),("smart.html","الزراعة الذكية")]
ALLPG = ('<details class="allpg"><summary>كل الصفحات (٤٠)</summary><div class="allpg-in">'
         + ''.join('<a href="%s"><b>%s</b>%s</a>' % (u, str(i+1).translate(AR), t) for i,(u,t) in enumerate(PAGES40))
         + '</div></details>')
PREFIX = PREFIX.replace('</header>', ALLPG + '</header>', 1)


def ic(name, cls='ic'):
    return '<span class="%s"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">%s</svg></span>' % (cls, ICON.get(name, ICON['leaf']))


def hero(kick, h1, lead, img):
    return ('<section class="ph-hero" style="--ph-h:330px;background-position:center;'
            'background-image:linear-gradient(180deg,rgba(4,22,13,.72),rgba(4,22,13,.88)),url(images/heroes/%s.jpg)">'
            '<div class="pw"><p class="ph-kick">%s</p><h1>%s</h1><p class="ph-lead">%s</p></div></section>'
            % (img, kick, h1, lead))


def stats(items):
    out = ''
    for icon, num, label in items:
        out += ('<div class="st">%s<div><b><bdi class="n">%s</bdi></b><span>%s</span></div></div>'
                % (ic(icon), num, label))
    return '<section class="stats"><div class="wrap">%s</div></section>' % out


def cards(items, title='', sub=''):
    out = ''
    for img, badge, h3, p, href, foot in items:
        top = '<div class="top">'
        if img:
            top += '<img class="thumb" src="%s" alt="%s">' % (img, h3)
        if badge:
            top += '<span class="badge g">%s</span>' % badge
        top += '</div>'
        out += ('<a class="card" href="%s">%s<h3>%s</h3><p>%s</p>'
                '<div class="foot"><span>%s</span><span class="go">'
                '<svg viewBox="0 0 24 24"><path d="M19 12H5"/><path d="m11 6-6 6 6 6"/></svg></span></div></a>'
                % (href, top, h3, p, foot))
    head = ('<div class="head"><span class="lbl">%s</span><h2 class="secttl">%s</h2></div>' % ('', title)) if title else ''
    return ('<section class="svc"><div class="wrap">%s%s<div class="cards">%s</div></div></section>'
            % (head, ('<p class="secsub">%s</p>' % sub) if sub else '', out))


def tips(lines, title='نصائح عملية'):
    if not lines:
        return ''
    return ('<div class="wrap"><div class="tipsbox"><h3>%s</h3><ul>%s</ul></div></div>'
            % (title, ''.join('<li>%s</li>' % t for t in lines)))


def prevnext(prev, nxt):
    out = '<div class="wrap"><div class="prevnext">'
    if prev:
        out += '<a href="%s"><span>الصفحة السابقة</span>%s</a>' % (prev[0], prev[1])
    if nxt:
        out += '<a href="%s"><span>الصفحة التالية</span>%s</a>' % (nxt[0], nxt[1])
    return out + '</div></div>'


def doc(name, title, desc, body):
    head = re.sub(r'<title>.*?</title>', '<title>%s</title>' % title, PREFIX, count=1, flags=re.S)
    head = re.sub(r'<meta name="description" content="[^"]*"',
                  '<meta name="description" content="%s"' % desc, head, count=1)
    html = head + body + CTA % (an(TOTAL), an(len(idx)), an(len(pest_rows))) + SUFFIX
    io.open(OUT + '/' + name, 'w', encoding='utf-8').write(html)
    return os.path.getsize(OUT + '/' + name)


# ---------- data ----------
idx = json.load(io.open(ROOT + '/data/amrad/index.json', encoding='utf-8'))['crops']
N = {c['key']: c['n'] for c in idx}
AN = {c['key']: c['ar'] for c in idx}
CNT = {c['key']: c['counts'] for c in idx}
TOTAL = sum(N.values())
pest_rows = json.load(io.open(ROOT + '/data/pesticides.json', encoding='utf-8'))['rows']
weeds = json.load(io.open(ROOT + '/data/weeds.json', encoding='utf-8'))
enemies = json.load(io.open(ROOT + '/data/enemies.json', encoding='utf-8'))
agro = json.load(io.open(ROOT + '/data/crop-agro.json', encoding='utf-8'))
season = json.load(io.open(ROOT + '/data/crop-season.json', encoding='utf-8'))
planting = json.load(io.open(ROOT + '/data/planting.json', encoding='utf-8'))
ACT = len({r[1].strip() for r in pest_rows if isinstance(r, list) and len(r) > 1 and r[1]})
INS = sum(c.get('insects', 0) for c in CNT.values())
NEM = sum(c.get('nematode', 0) for c in CNT.values())
OTH = sum(c.get('other', 0) for c in CNT.values())
PESTS = INS + NEM + OTH

CTA = ('<section class="band"><div class="wrap"><div class="bx">'
       '<h4>عندك عَرَض في المحصول؟</h4>'
       '<p>ابعت صورة العَرَض على واتساب، ونرد عليك بالتشخيص والمادة الفعالة والجرعة.</p>'
       '<a class="go2" href="https://wa.me/201101871185">افتح واتساب</a></div>'
       '<div class="bx"><h4>ابدأ من التشخيص</h4>'
       '<p>%s كارت مرض وآفة على %s محصول، و%s توصية مبيد مسجّلة.</p>'
       '<a class="go2" href="moshakhis.html">افتح مشخّص الأعراض</a></div></div></section>')

built = []

# ---------- 1. services ----------
body = hero('خدماتنا', 'خدماتنا', 'أدوات تشخيص وحساب وبرامج رش ومكتبة، كلها شغالة على الموقع ومجانية للاستخدام.', 'tomato')
body += stats([('card', an(TOTAL), 'كارت مرض وآفة'), ('flask', an(len(pest_rows)), 'توصية مبيد'),
               ('leaf', an(ACT), 'مادة فعالة'), ('tractor', an(len(idx)), 'محصول')])
body += cards([
    ('', '', 'التشخيص', 'مشخّص الأعراض بيوصلّك للمرض من اللي شايفه، والصورة بتتقرأ من الكاميرا.', 'moshakhis.html', 'افتح المشخّص'),
    ('', '', 'التشخيص بالخطوات', 'أسئلة متسلسلة من المحصول لنوع الإصابة.', 'diagnose.html', 'ابدأ التشخيص'),
    ('', '', 'دليل الأعراض', 'بتختار العَرَض بالمقلوب وتوصل للمرض.', 'symptoms.html', 'افتح الدليل'),
    ('', '', 'حاسبة محلول الرش', 'كمية المبيد والمية وعدد التانكات على المساحة.', 'spray-calculator.html', 'افتح الحاسبة'),
    ('', '', 'حاسبة التانك والتحويل', 'من لكل فدان لكل ١٠٠ لتر، وكثافة الزراعة.', 'tank.html', 'افتح الحاسبة'),
    ('', '', 'فترة الأمان', 'باقي كام يوم قبل الحصاد على المستحضر اللي هترشه.', 'phi.html', 'افتح العدّاد'),
    ('', '', 'برنامج الرش الموسمي', 'برنامج لكل محصول بالتوقيت والمستحضر.', 'program.html', 'افتح البرنامج'),
    ('', '', 'تقويم الرش الشهري', 'إيه اللي بيتزرع الشهر ده والأمراض المتوقعة.', 'calendar.html', 'افتح التقويم'),
    ('', '', 'المكتبة', '%s كارت مرض وآفة و%s توصية مبيد مسجّلة.' % (an(TOTAL), an(len(pest_rows))), 'library.html', 'افتح المكتبة'),
    ('', '', 'بطاقات الرش', 'بطاقة PDF لكل محصول تطبعها وتاخدها الحقل.', 'cards.html', 'افتح البطاقات'),
    ('', '', 'مجلة غرسة', 'مقالات حقلية مصرية بأرقام ومصادر.', 'ghersa.html', 'افتح غرسة'),
    ('', '', 'زيارة وتواصل', 'اطلب زيارة أو ابعت سؤالك.', 'visit.html', 'اطلب زيارة'),
], 'الخدمات المتاحة', 'كل أداة هنا بتحوّلك على صفحتها الحقيقية على الموقع. مفيش أسعار ولا مواعيد رد مكتوبة من غير مصدر.')
body += tips(['مفيش خدمة بتحتاج تسجيل أو حساب — كل الأدوات مفتوحة.',
              'البيانات كلها من توصيات لجنة المبيدات وأدلة المحاصيل المنشورة في المكتبة.',
              'لو محتاج معاينة في الأرض، اطلب زيارة من صفحة الزيارة.'])
body += prevnext(('index.html', 'الرئيسية'), ('pests.html', 'مكافحة الآفات'))
built.append(('services.html', doc('services.html', 'خدماتنا — تشخيص وحاسبات وبرامج رش | اجرو تيك جروب',
                                   'خدمات الموقع: مشخّص الأعراض، حاسبات الرش، برامج الرش، المكتبة، بطاقات الرش.', body)))

# ---------- 2. pests ----------
top_pest = sorted(((k, CNT[k].get('insects', 0) + CNT[k].get('nematode', 0) + CNT[k].get('other', 0)) for k in N),
                  key=lambda x: -x[1])[:8]
body = hero('مكافحة الآفات', 'مكافحة الآفات',
            '%s كارت آفة على %s محصول، ومعاها الحشائش والقوارض والأعداء الطبيعية.' % (an(PESTS), an(len(idx))), 'cotton')
body += stats([('bug', an(PESTS), 'كارت آفة'), ('leaf', an(INS), 'حشرة'), ('drop', an(NEM), 'نيماتودا'),
               ('seed', an(weeds['meta']['count_rows']), 'توصية حشائش')])
body += cards([('images/heroes/cotton.jpg', '', 'آفات القطن', 'دودة ورق القطن والديدان وغيرها على القطن.', 'cotton-pests.html', 'افتح الصفحة'),
               ('', '', 'الحشائش', 'الحشائش الحولية والنجيلية وتوصيات المكافحة لكل محصول.', 'weeds.html', 'افتح الحشائش'),
               ('', '', 'القوارض', 'الفئران والجرذان في الحقل والمخزن.', 'rodents.html', 'افتح الصفحة'),
               ('', '', 'المكافحة الحيوية', 'الأعداء الطبيعية والمستحضرات الحيوية.', 'biocontrol.html', 'افتح الصفحة'),
               ('', '', 'دليل الأعداء الطبيعية', '%s أعداء طبيعية معروفة بالاسم والصورة.' % an(enemies['count']), 'enemies.html', 'افتح الدليل'),
               ('', '', 'دليل الأمراض والآفات', 'كل الكروت بالمحصول والنوع في صفحة واحدة.', 'amrad-list.html', 'افتح الدليل')],
              'أقسام المكافحة', 'الحشائش ليها %s محصول و%s توصية مسجّلة.' % (an(weeds['meta']['count_crops']), an(weeds['meta']['count_rows'])))
rows = ''.join('<tr><td>%s</td><td>%s</td><td><a href="crop-%s.html">افتح</a></td></tr>' % (AN[k], an(v), k)
               for k, v in top_pest if v)
body += ('<section class="svc"><div class="wrap"><h2 class="secttl">أكتر المحاصيل في كروت الآفات</h2>'
         '<p class="secsub">محسوبة من كروت الآفات في بيانات الموقع: حشرات %s + نيماتودا %s + %s متنوعة.</p>'
         '<div style="overflow:auto"><table style="width:100%%;border-collapse:collapse;background:#fff;border:1px solid #E4EBD9;border-radius:12px;font-size:12.5px">'
         '<thead><tr style="background:#F4F8EF;color:#16281A"><th style="padding:9px 11px;text-align:right">المحصول</th>'
         '<th style="padding:9px 11px;text-align:right">كروت الآفات</th><th style="padding:9px 11px;text-align:right">الصفحة</th></tr></thead>'
         '<tbody>%s</tbody></table></div></div></section>' % (an(INS), an(NEM), an(OTH), rows))
body += tips(['الآفة بتتعرف من الأعراض على الورقة والثمرة، مش من اسم المستحضر.',
              'دوّر المجموعة (IRAC) قبل ما تعيد نفس المادة الفعالة.'])
body += prevnext(('services.html', 'خدماتنا'), ('crops.html', 'دليل المحاصيل'))
built.append(('pests.html', doc('pests.html', 'مكافحة الآفات — %s كارت آفة بالصور | اجرو تيك جروب' % an(PESTS),
                                'آفات المحاصيل بالصور والمستحضرات المسجّلة، ومعاها الحشائش والقوارض والأعداء الطبيعية.', body)))

# ---------- 3. consultation ----------
body = hero('اطلب استشارة', 'اطلب استشارة', 'صورة واضحة ووصف قصير، والمشخّص بيوصلّك للمرض المرشح قبل أي رش.', 'wheat')
body += cards([('', '١', 'صوّر الأعراض', 'صورة قريبة للورقة أو الثمرة المصابة، وصورة بعيدة للنبات كله.', 'camera.html', 'شخّص من صورة'),
               ('', '٢', 'اختار العَرَض', 'لو مش عارف المرض، اختار اللي شايفه والمشخّص يرشح لك.', 'moshakhis.html', 'افتح المشخّص'),
               ('', '٣', 'راجع البرنامج', 'بعد ما تعرف المرض، شوف المستحضر المسجّل والمعدل وفترة الأمان.', 'program.html', 'افتح البرنامج'),
               ('', '٤', 'اطلب زيارة', 'لو المحصول في الأرض ومحتاج معاينة، اطلب زيارة من صفحة الزيارة.', 'visit.html', 'اطلب زيارة'),
               ('', '', 'أسئلة متكررة', 'أسئلة المزارعين اللي بتتكرر وإجاباتها.', 'faq.html', 'افتح الأسئلة'),
               ('', '', 'تواصل مباشر', 'تليفون وواتساب وبريد من صفحة التواصل.', 'shop-contact.html', 'افتح التواصل')],
              'خطوات طلب الاستشارة', 'مفيش فورم هنا لأننا مش بنوعد برد في وقت معين. الطريق الأسرع يبدأ بالتشخيص.')
body += tips(['مفيش رسوم ولا مدة رد مكتوبة، لأن مفيش مصدر موثّق ليها.',
              'الصورة الواضحة بتوفر جولة أسئلة كاملة.',
              'لو الإصابة في الجذور، صوّر النبات بعد ما تقلعه بالتربة حواليه.'])
body += prevnext(('articles.html', 'المقالات'), ('shop-contact.html', 'اتصل بنا'))
built.append(('consultation.html', doc('consultation.html', 'اطلب استشارة — خطوات التشخيص والزيارة | اجرو تيك جروب',
                                       'خطوات طلب الاستشارة: صورة، مشخّص الأعراض، برنامج الرش، وطلب زيارة.', body)))

# ---------- 4. irrigation ----------
water = [(v.get('name'), v.get('water')) for k, v in season.items() if (v.get('water') or '').strip()]
body = hero('أنظمة الري', 'أنظمة الري', 'الري كما ورد في أدلة المحاصيل: البرنامج والكميات، ومتى تتجنب التعطيش.', 'berseem')
body += stats([('drop', an(len(water)), 'محصول فيه بيانات ري'), ('sun', '١', 'محصول فيه رقم م³/فدان'),
               ('leaf', an(len(idx)), 'محصول في الدليل')])
wrows = ''.join('<tr><th style="padding:9px 11px;text-align:right;width:150px;vertical-align:top">%s</th>'
                '<td style="padding:9px 11px;line-height:1.9">%s</td></tr>' % (n, clean(t)) for n, t in water[:12])
body += ('<section class="svc"><div class="wrap"><h2 class="secttl">الري محصول بمحصول</h2>'
         '<p class="secsub">النص منقول من أدلة المحاصيل زي ما هو. الرقم الوحيد بالمتر المكعب موجود للطماطم (٤٠٠٠–٦٠٠٠ م³/فدان في الموسم).</p>'
         '<div style="overflow:auto"><table style="width:100%%;border-collapse:collapse;background:#fff;border:1px solid #E4EBD9;border-radius:12px;font-size:12.5px">'
         '<tbody>%s</tbody></table></div>'
         '<p class="secsub" style="margin-top:10px">الباقي (%s محصول) على صفحات المحاصيل في قسم الري.</p>'
         '<p><a class="b2" href="water-hardness.html" style="display:inline-block;padding:10px 16px;border:1px solid #4B7A33;border-radius:10px;font-weight:800;font-size:12.5px">عسر الماء وأثره على الرش</a></p>'
         '</div></section>' % (wrows, an(max(0, len(water) - 12))))
body += tips(['الري في الصباح الباكر أو المساء يقلل البخر ويقلل رطوبة الورق.',
              'التعطيش ثم الإشباع وقت تكوين الثمار من أهم أسباب تشقق الثمار.',
              'ري على فترات متقاربة مع وجود ملوحة، وعلى الحامي.'])
body += prevnext(('fert.html', 'التسميد'), ('seeds.html', 'البذور والتقاوي'))
built.append(('irrigation.html', doc('irrigation.html', 'أنظمة الري — برنامج الري لكل محصول | اجرو تيك جروب',
                                     'الري كما ورد في أدلة المحاصيل: البرنامج والكميات ومتى تتجنب التعطيش.', body)))

# ---------- 5. seeds ----------
seasons = [(v.get('name'), v.get('season')) for k, v in season.items() if (v.get('season') or '').strip()]
body = hero('البذور والتقاوي', 'البذور والتقاوي', 'مواعيد العروات من أدلة المحاصيل، ومسافات الزراعة، واللي الدليل مذكرهوش.', 'barley')
body += stats([('seed', an(len(seasons)), 'محصول بمواعيد عروات'), ('list', an(len(planting['crops'])), 'محصول بجدول عروات كامل'),
               ('leaf', an(len(idx)), 'محصول في الدليل')])
srows = ''.join('<tr><th style="padding:9px 11px;text-align:right;width:150px;vertical-align:top">%s</th>'
                '<td style="padding:9px 11px;line-height:1.9">%s</td></tr>' % (n, clean(t)) for n, t in seasons[:12])
body += ('<section class="svc"><div class="wrap"><h2 class="secttl">مواعيد الزراعة</h2>'
         '<p class="secsub">منقولة من أدلة المحاصيل. اللي الدليل مذكرهوش مش مكتوب.</p>'
         '<div style="overflow:auto"><table style="width:100%%;border-collapse:collapse;background:#fff;border:1px solid #E4EBD9;border-radius:12px;font-size:12.5px">'
         '<tbody>%s</tbody></table></div>'
         '<p><a class="b2" href="planting.html" style="display:inline-block;margin-top:12px;padding:10px 16px;border:1px solid #4B7A33;border-radius:10px;font-weight:800;font-size:12.5px">مسافات الزراعة لكل محصول</a></p>'
         '</div></section>' % srows)
body += tips(['تقاوي أو شتلات من مصدر موثوق أهم سطر ضد الفيروسات والبكتيريا اللي بتدخل مع الشتلة.',
              'جداول العروات الكاملة (زراعة وحصاد) موجودة لـ%s محصول بس.' % an(len(planting['crops']))])
body += prevnext(('irrigation.html', 'أنظمة الري'), ('crop-banana.html', 'أمراض الموز'))
built.append(('seeds.html', doc('seeds.html', 'البذور والتقاوي — مواعيد العروات ومسافات الزراعة | اجرو تيك جروب',
                                'مواعيد العروات ومسافات الزراعة من أدلة المحاصيل، واللي الدليل مذكرهوش.', body)))

# ---------- 6/7. leafy + herbs ----------
FRAG = {'corn': 'maize', 'grapes': 'grape', 'beet': 'sugarbeet', 'palm': 'datepalm'}


def frag_cards(key):
    p = ROOT + '/amrad-crop-%s.html' % FRAG.get(key, key)
    if not os.path.exists(p):
        return []
    f = io.open(p, encoding='utf-8').read()
    out = []
    for m in re.finditer(r'<article class="am-card"[^>]*data-name="([^"]*)"(.*?)</article>', f, re.S):
        name, body = m.group(1), m.group(2)
        im = re.search(r'class="am-main"[^>]*src="([^"]+)"', body) or re.search(r'<img[^>]+src="([^"]+)"', body)
        desc = ''
        for pm in re.finditer(r'<p[^>]*>(.*?)</p>', body, re.S):
            t = clean(pm.group(1))
            if len(t) > 25 and not t.startswith('المصدر') and 'المصدر:' not in t[:30]:
                desc = t
                break
        out.append((name, im.group(1) if im else '', desc))
    return out


def aggregate(name, keys, title, kick, lead, img, prev, nxt, ttl, sub):
    items = []
    for k in keys:
        for (nm, im, ds) in frag_cards(k):
            items.append((im, AN[k], nm, short(ds), 'crop-%s.html' % FRAG.get(k, k), AN[k]))
    per = sorted(((k, len(frag_cards(k))) for k in keys), key=lambda x: -x[1])
    b = hero(kick, title, lead, img)
    b += stats([('leaf', an(len(items)), 'كارت مرض وآفة'), ('tractor', an(len(keys)), 'محصول في القسم')])
    b += cards(items[:12], ttl, sub)
    if len(items) > 12:
        b += ('<div class="wrap"><p class="secsub">باقي %s كارت على صفحات المحاصيل نفسها.</p></div>' % an(len(items) - 12))
    b += ('<section class="svc"><div class="wrap"><h2 class="secttl">%s بالمحصول</h2><div class="pgindex">%s</div></div></section>'
          % (title, ''.join('<a href="crop-%s.html"><b>%s</b>%s</a>' % (FRAG.get(k, k), an(n), AN[k]) for k, n in per)))
    b += prevnext(prev, nxt)
    return doc(name, '%s — %s كارت بالصور | اجرو تيك جروب' % (title, an(len(items))),
               '%s: أمراض وآفات بالصور والأعراض لكل محصول.' % title, b)


built.append(('leafy.html', aggregate('leafy.html',
                                      ['cabbage', 'lettuce', 'spinach', 'molokhia', 'radish', 'chard', 'celery', 'leek', 'arugula', 'mallow'],
                                      'الورقيات', 'الورقيات',
                                      'كل كروت أمراض وآفات الورقيات في مكان واحد: كرنب وخس وسبانخ وملوخية وغيرها.',
                                      'lettuce', ('crop-sugarcane.html', 'قصب السكر'), ('herbs.html', 'الأعشاب'),
                                      'أول ١٢ كارت', 'كل كارت باسم محصوله ونوعه، والتفاصيل على صفحة المحصول.')))
built.append(('herbs.html', aggregate('herbs.html',
                                      ['hibiscus', 'coriander', 'parsley', 'dill', 'fenugreek'],
                                      'الأعشاب', 'الأعشاب',
                                      'أمراض وآفات الأعشاب اللي عندنا كروت ليها فعلاً: كركديه، كسبرة، بقدونس، شبت، وحلبة.',
                                      'coriander', ('leafy.html', 'الورقيات'), ('organic.html', 'الزراعة العضوية'),
                                      'كروت الأعشاب', 'خمس محاصيل بس — مفيش نعناع ولا زعتر ولا روزماري في بياناتنا.')))

# ---------- 8. organic ----------
org = []
for ck, v in agro.items():
    rs = [r for r in v.get('rows', []) if ('عضوي' in r.get('label', '') or 'بلدي' in r.get('label', '')
                                           or any(('بلدي' in it or 'كمبوست' in it or 'عضوي' in it) for it in r.get('items', [])))]
    if rs:
        org.append((v.get('name') or AN.get(ck, ck), rs))
org.sort(key=lambda x: -len(x[1]))
body = hero('الزراعة العضوية', 'الزراعة العضوية', 'خدمة الأرض والتسميد العضوي المتحلل وتدوير مجموعة المادة الفعالة، من أدلة الزراعة.', 'berseem')
body += stats([('seed', an(len(org)), 'محصول فيه بيانات تسميد عضوي'), ('flask', an(ACT), 'مادة فعالة'),
               ('card', an(TOTAL), 'كارت مرض وآفة')])
body += cards([('', '', 'المكافحة الحيوية', 'الأعداء الطبيعية والمستحضرات الحيوية.', 'biocontrol.html', 'افتح الصفحة'),
               ('', '', 'دليل الأعداء الطبيعية', '%s أعداء طبيعية بالاسم والصورة.' % an(enemies['count']), 'enemies.html', 'افتح الدليل'),
               ('', '', 'خريطة المبيدات الحيوية', 'مقال عن المبيدات الحيوية ومجاميعها.', 'article-biopesticides-map.html', 'اقرا المقال'),
               ('', '', 'الترايكودرما', 'الفطر اللي بيشتغل على أعفان الجذور والتربة.', 'article-trichoderma.html', 'اقرا المقال'),
               ('', '', 'باسيلس ثورينجينسيس', 'البكتيريا اللي بتشتغل على يرقات الحشرات.', 'article-bacillus-thuringiensis.html', 'اقرا المقال'),
               ('', '', 'الأحماض العضوية', 'دور الأحماض العضوية في برامج الرش.', 'article-organic-acids.html', 'اقرا المقال')],
              'المكافحة الحيوية والمستحضرات', 'اللي عندنا فعلاً في الداتا، من غير أي ادعاء شهادات.')
orows = ''.join('<tr><th style="padding:9px 11px;text-align:right;width:150px;vertical-align:top">%s</th><td style="padding:9px 11px;line-height:1.9">%s</td></tr>'
                % (nm, '<br>'.join('%s: %s' % (r['label'], ' '.join(r.get('items', [])[:2])) for r in rs[:2])) for nm, rs in org[:10])
body += ('<section class="svc"><div class="wrap"><h2 class="secttl">التسميد العضوي محصول بمحصول</h2>'
         '<p class="secsub">كميات الكمر والمعدلات منقولة من أدلة المحاصيل.</p>'
         '<div style="overflow:auto"><table style="width:100%%;border-collapse:collapse;background:#fff;border:1px solid #E4EBD9;border-radius:12px;font-size:12.5px">'
         '<tbody>%s</tbody></table></div></div></section>' % orows)
body += tips(['مفيش عندنا شهادة عضوية ولا جهة تصديق ولا قواعد تحويل — الصفحة مش بتدّعي حاجة زي كده.',
              'السماد البلدي لازم يتكمر ٣–٤ شهور قبل الإضافة.',
              'تدوير مجموعة المادة الفعالة أهم من نوع المستحضر.'])
body += prevnext(('herbs.html', 'الأعشاب'), ('smart.html', 'الزراعة الذكية'))
built.append(('organic.html', doc('organic.html', 'الزراعة العضوية — تسميد عضوي ومكافحة حيوية | اجرو تيك جروب',
                                  'التسميد العضوي وخدمة الأرض والمكافحة الحيوية من أدلة الزراعة.', body)))

# ---------- 9. smart ----------
body = hero('الزراعة الذكية', 'الزراعة الذكية', 'أدوات رقمية بتوفر وقت وتقلل الرش العشوائي: تشخيص بالصورة، طقس، تنبيهات، وسجل مزرعة.', 'citrus')
body += stats([('card', an(TOTAL), 'كارت في قاعدة البيانات'), ('flask', an(len(pest_rows)), 'توصية مبيد'),
               ('leaf', an(ACT), 'مادة فعالة'), ('sun', an(len(season)), 'محصول بتقويم موسمي')])
body += cards([('', '', 'شخّص نباتك من صورة', 'تصوّر العَرَض والمشخّص يرشّح الأمراض.', 'camera.html', 'افتح الكاميرا'),
               ('', '', 'مشخّص الأعراض', 'تختار المحصول والعَرَض وتوصل للمرض.', 'moshakhis.html', 'افتح المشخّص'),
               ('', '', 'النشرة الجوية ٧ أيام', 'قرار الرش على الطقس والريح والمطر.', 'forecast.html', 'افتح النشرة'),
               ('', '', 'تنبيهات الموسم', 'الأمراض المتوقعة الشهر ده.', 'alerts.html', 'افتح التنبيهات'),
               ('', '', 'حالة مزرعتي النهاردة', 'طقس ومواعيد رش وبلاغات في صفحة واحدة.', 'today.html', 'افتح الصفحة'),
               ('', '', 'سجل المزرعة', 'سجّل كل رشة وارجع شوفها.', 'farm.html', 'افتح السجل'),
               ('', '', 'QR لكل محصول', 'كود تطبعه وتوزعه يفتح صفحة المحصول.', 'qr.html', 'افتح الأكواد'),
               ('', '', 'الشرح الصوتي', 'المقالات والملاحظات بالصوت.', 'audio.html', 'افتح الصوت'),
               ('', '', 'وضع مفيش نت', 'الصفحات اللي بتشتغل من غير إنترنت.', 'offline.html', 'افتح الصفحة')],
              'الأدوات', 'كلها من غير تسجيل ولا حساب، وبتشتغل على التليفون.')
body += tips(['مفيش حساسات ولا أجهزة ولا ذكاء اصطناعي في الموقع — اللي مكتوب هو أدوات شغالة فعلاً.',
              'قرار الرش يبدأ من التشخيص وينتهي من الطقس وفترة الأمان.'])
body += prevnext(('organic.html', 'الزراعة العضوية'), ('index.html', 'الرئيسية'))
built.append(('smart.html', doc('smart.html', 'الزراعة الذكية — أدوات الموقع الرقمية | اجرو تيك جروب',
                                'أدوات رقمية: تشخيص بالصورة، طقس، تنبيهات، سجل مزرعة، QR، شرح صوتي.', body)))

print('nine pages built in preview4/:')
for f, n in built:
    print('  %-20s %6d bytes' % (f, n))
print('pests', PESTS, 'insects', INS, 'nematode', NEM, 'other', OTH)
