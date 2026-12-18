# -*- coding: utf-8 -*-
"""The nine pages the 40-page menu needs, on the template2 markup, from the repo's own data.
Replaces the thin drafts; irrigation.html and seeds.html already carry real data and are left alone."""
import io, json, os, re

ROOT = '/downloads/hv2'
OUT = ROOT + '/preview2/b'
AR = str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩')


def an(n):
    return str(n).translate(AR)


def clean(t):
    return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', t or '')).strip()


def short(txt, n=90):
    t = clean(txt)
    return t if len(t) <= n else t[:n].rsplit(' ', 1)[0].rstrip('،.,؛') + '…'


def opt_path(src):
    if not src:
        return ''
    stem = os.path.splitext(os.path.basename(src.split('?')[0]))[0]
    return 'images/opt/%s.webp' % stem if os.path.exists(OUT + '/images/opt/%s.webp' % stem) else ''


_shell = io.open('/tmp/crop-banana.before.html', encoding='utf-8').read()
_i, _j = _shell.find('<section'), _shell.rfind('</section>')
PREFIX, SUFFIX = _shell[:_i], _shell[_j:]


def doc(path, title, desc, section):
    head = re.sub(r'<title>.*?</title>', '<title>%s</title>' % title, PREFIX, count=1, flags=re.S)
    head = re.sub(r'<meta name="description" content="[^"]*"',
                  '<meta name="description" content="%s"' % desc, head, count=1)
    io.open(OUT + '/' + path, 'w', encoding='utf-8').write(head + section + SUFFIX)
    return os.path.getsize(OUT + '/' + path)


def phero(badge, crumb, h1, sub, img='', alt=''):
    im = ('<div class="phero-img"><img src="%s" alt="%s"></div>' % (img, alt or h1)) if img else ''
    return ('<div class="phero"><div class="wrap phero-grid"><div><span class="badge">%s</span>'
            '<nav class="crumb" aria-label="مسار التنقل"><a href="index.html">الرئيسية</a> ‹ %s</nav>'
            '<h1>%s</h1><p>%s</p></div>%s</div></div>' % (badge, crumb, h1, sub, im))


def stats(items):
    return '<div class="stats">' + ''.join('<div class="stat"><b>%s</b><span>%s</span></div>' % (a, b)
                                           for a, b in items) + '</div>'


def tools(items):
    return '<div class="tools">' + ''.join(
        '<div class="tool"><h3>%s</h3><p>%s</p><a href="%s">%s</a></div>' % (h, p, u, b)
        for h, p, u, b in items) + '</div>'


def note(t):
    return '<div class="note">%s</div>' % t


def prevnext(links):
    return '<div class="prevnext">' + ''.join('<a class="pn" href="%s">%s</a>' % (u, t) for u, t in links) + '</div>'


# ---------------- data ----------------
idx = json.load(io.open(ROOT + '/data/amrad/index.json', encoding='utf-8'))['crops']
N = {c['key']: c['n'] for c in idx}
ARNAME = {c['key']: c['ar'] for c in idx}
CNT = {c['key']: c['counts'] for c in idx}
TOTAL = sum(N.values())
pest_rows = json.load(io.open(ROOT + '/data/pesticides.json', encoding='utf-8'))['rows']
weeds = json.load(io.open(ROOT + '/data/weeds.json', encoding='utf-8'))
enemies = json.load(io.open(ROOT + '/data/enemies.json', encoding='utf-8'))
agro = json.load(io.open(ROOT + '/data/crop-agro.json', encoding='utf-8'))
season = json.load(io.open(ROOT + '/data/crop-season.json', encoding='utf-8'))
planting = json.load(io.open(ROOT + '/data/planting.json', encoding='utf-8'))
actives = set()
for r in pest_rows:
    if isinstance(r, list) and len(r) > 1 and r[1]:
        actives.add(r[1].strip())
N_ACT = len(actives)

INS = sum(c.get('insects', 0) for c in CNT.values())
NEM = sum(c.get('nematode', 0) for c in CNT.values())
OTH = sum(c.get('other', 0) for c in CNT.values())
PEST_TOTAL = INS + NEM + OTH

FRAG = {'corn': 'maize', 'grapes': 'grape', 'beet': 'sugarbeet', 'palm': 'datepalm'}


def cards_from_fragment(key):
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
        out.append({'name': name, 'img': im.group(1) if im else '', 'desc': desc})
    return out


def agg_card(c, crop_ar):
    thumb = opt_path(c.get('img'))
    th = ('<div class="thumb"><img src="%s" alt="%s" loading="lazy"></div>' % (thumb, c['name'])) if thumb else ''
    return ('<article class="card">%s<div class="body"><span class="ktag">%s</span>'
            '<h3 class="ed">%s</h3><p class="ed">%s</p></div></article>'
            % (th, crop_ar, c['name'], short(c.get('desc'))))


def aggregate(keys, page_title, lead, filename, badge, crumb, h1):
    allc, per = [], []
    for k in keys:
        cs = cards_from_fragment(k)
        per.append((k, len(cs)))
        for c in cs:
            allc.append((c, ARNAME.get(k, k)))
    per.sort(key=lambda x: -x[1])
    grid = '<div class="cards">' + ''.join(agg_card(c, ca) for c, ca in allc[:12]) + '</div>'
    if len(allc) > 12:
        grid += ('<details class="more"><summary>اعرض باقي الكروت (%s)</summary><div class="cards">'
                 % an(len(allc) - 12) + ''.join(agg_card(c, ca) for c, ca in allc[12:]) + '</div></details>')
    table = ('<table class="tb"><thead><tr><th>المحصول</th><th>عدد الكروت</th><th>الصفحة</th></tr></thead><tbody>'
             + ''.join('<tr><td>%s</td><td>%s</td><td><a href="%s">%s</a></td></tr>'
                       % (ARNAME[k], an(n), 'crop-%s.html' % FRAG.get(k, k), 'افتح') for k, n in per)
             + '</tbody></table>')
    section = ('<section class="page active">'
               + phero(badge, crumb, h1, lead,
                       opt_path(allc[0][0]['img']) if allc else '', h1)
               + '<div class="wrap page-body">'
               + stats([(an(len(allc)), 'كارت مرض وآفة'), (an(len(keys)), 'محصول في القسم')])
               + grid
               + '<h2 style="margin:22px 0 8px">%s بالمحصول</h2>' % h1 + table
               + prevnext([('index.html', '→ كل الصفحات')]) + '</div></section>')
    return doc(filename, page_title, lead, section)


built = []

# ---------------- 1. services ----------------
section = ('<section class="page active">'
           + phero('صفحة ٣ من ٤٠', '<span>خدماتنا</span>', 'خدماتنا',
                   'أدوات تشخيص وحساب وبرامج رش ومكتبة، كلها شغالة على الموقع ومجانية للاستخدام.',
                   opt_path('images/amrad/amrad-banana-p244.webp'), 'خدماتنا')
           + '<div class="wrap page-body">'
           + stats([(an(TOTAL), 'كارت مرض وآفة'), (an(len(pest_rows)), 'توصية مبيد'),
                    (an(N_ACT), 'مادة فعالة'), (an(len(idx)), 'محصول')])
           + '<p class="lead">الخدمات هنا هي الأدوات اللي بنستخدمها في الشغل نفسه: تشخيص، حساب، برنامج، ومكتبة. '
             'مفيش أسعار ولا مواعيد رد مكتوبة، لأن مفيش مصدر ليها.</p>'
           + tools([
               ('التشخيص', 'مشخّص الأعراض بيوصلّك للمرض من اللي شايفه، والصورة بتتقرأ من الكاميرا.', 'moshakhis.html', 'افتح المشخّص'),
               ('التشخيص بالخطوات', 'أسئلة متسلسلة من المحصول لنوع الإصابة.', 'diagnose.html', 'ابدأ التشخيص'),
               ('دليل الأعراض', 'بتختار العَرَض بالمقلوب وتوصل للمرض.', 'symptoms.html', 'افتح الدليل'),
               ('حاسبة محلول الرش', 'كمية المبيد والمية وعدد التانكات على المساحة.', 'spray-calculator.html', 'افتح الحاسبة'),
               ('حاسبة التانك والتحويل', 'من لكل فدان لكل ١٠٠ لتر، وكثافة الزراعة.', 'tank.html', 'افتح الحاسبة'),
               ('فترة الأمان', 'باقي كام يوم قبل الحصاد على المستحضر اللي هترشه.', 'phi.html', 'افتح العدّاد'),
               ('برنامج الرش الموسمي', 'برنامج لكل محصول بالتوقيت والمستحضر.', 'program.html', 'افتح البرنامج'),
               ('تقويم الرش الشهري', 'إيه اللي بيتزرع الشهر ده والأمراض المتوقعة.', 'calendar.html', 'افتح التقويم'),
               ('المكتبة', '%s كارت مرض وآفة و%s توصية مبيد مسجّلة.' % (an(TOTAL), an(len(pest_rows))), 'library.html', 'افتح المكتبة'),
               ('بطاقات الرش', 'بطاقة PDF لكل محصول تطبعها وتاخدها الحقل.', 'cards.html', 'افتح البطاقات'),
               ('مجلة غرسة', 'مقالات حقلية مصرية بأرقام ومصادر.', 'ghersa.html', 'افتح غرسة'),
               ('زيارة وتواصل', 'اطلب زيارة أو ابعت سؤالك.', 'visit.html', 'اطلب زيارة'),
           ])
           + note('كل أداة هنا بتحوّلك على صفحتها الحقيقية على الموقع. مفيش أرقام أو وعود مكتوبة من غير مصدر.')
           + prevnext([('index.html', '→ الرئيسية'), ('pests.html', 'مكافحة الآفات ←')])
           + '</div></section>')
built.append(('services.html', doc('services.html', 'خدماتنا — تشخيص وحاسبات وبرامج رش | اجروتيك جروب',
                                   'خدمات الموقع: مشخّص الأعراض، حاسبات الرش، برامج الرش، المكتبة، بطاقات الرش.', section)))

# ---------------- 2. pests ----------------
top_pest = sorted([(k, CNT[k].get('insects', 0) + CNT[k].get('nematode', 0) + CNT[k].get('other', 0)) for k in N],
                  key=lambda x: -x[1])[:12]
rows = ''.join('<tr><td>%s</td><td>%s</td><td><a href="crop-%s.html">افتح صفحة المحصول</a></td></tr>'
               % (ARNAME[k], an(v), FRAG.get(k, k)) for k, v in top_pest if v)
section = ('<section class="page active">'
           + phero('صفحة ٥ من ٤٠', '<span>مكافحة الآفات</span>', 'مكافحة الآفات',
                   '%s كارت آفة على %s محصول، ومعاها الحشائش والقوارض والأعداء الطبيعية — كلها بأسمائها ومستحضراتها المسجّلة.'
                   % (an(PEST_TOTAL), an(len(idx))), opt_path('images/amrad/amrad-banana-p244.webp'), 'مكافحة الآفات')
           + '<div class="wrap page-body">'
           + stats([(an(PEST_TOTAL), 'كارت آفة'), (an(INS), 'حشرة'), (an(NEM), 'نيماتودا'),
                    (an(weeds['meta']['count_rows']), 'توصية حشائش')])
           + '<p class="lead">الآفات عندنا مقسومة على المحاصيل: كل كارت فيه الأعراض والصورة والمستحضر المسجّل والمعدل. '
             'والحشائش ليها %s محصول و%s توصية، والقوارض والأعداء الطبيعية صفحات مستقلة.' %
             (an(weeds['meta']['count_crops']), an(weeds['meta']['count_rows']))
           + tools([
               ('آفات القطن', 'دودة ورق القطن والديدان وغيرها على القطن.', 'cotton-pests.html', 'افتح الصفحة'),
               ('الحشائش', 'الحشائش الحولية والنجيلية وتوصيات المكافحة لكل محصول.', 'weeds.html', 'افتح الحشائش'),
               ('القوارض', 'الفئران والجرذان في الحقل والمخزن.', 'rodents.html', 'افتح الصفحة'),
               ('المكافحة الحيوية', 'الأعداء الطبيعية والمستحضرات الحيوية.', 'biocontrol.html', 'افتح الصفحة'),
               ('دليل الأعداء الطبيعية', '%s أعداء طبيعية معروفة بالاسم والصورة.' % an(enemies['count']), 'enemies.html', 'افتح الدليل'),
               ('دليل الأمراض والآفات', 'كل الكروت بالمحصول والنوع في صفحة واحدة.', 'amrad-list.html', 'افتح الدليل'),
           ])
           + '<h2 style="margin:22px 0 8px">أكتر المحاصيل في كروت الآفات</h2>'
           + '<table class="tb"><thead><tr><th>المحصول</th><th>كروت الآفات</th><th>الصفحة</th></tr></thead><tbody>'
           + rows + '</tbody></table>'
           + note('الترتيب محسوب من كروت الآفات في بيانات الموقع نفسها: حشرات %s + نيماتودا %s + %s كارت متنوع.' % (an(INS), an(NEM), an(OTH)))
           + prevnext([('services.html', '→ خدماتنا'), ('crops.html', 'دليل المحاصيل ←')])
           + '</div></section>')
built.append(('pests.html', doc('pests.html', 'مكافحة الآفات — %s كارت آفة بالصور | اجروتيك جروب' % an(PEST_TOTAL),
                                'آفات المحاصيل بالصور والمستحضرات المسجّلة، ومعاها الحشائش والقوارض والأعداء الطبيعية.', section)))

# ---------------- 3. consultation ----------------
section = ('<section class="page active">'
           + phero('صفحة ١٠ من ٤٠', '<span>اطلب استشارة</span>', 'اطلب استشارة',
                   'ابعت صورة واضحة ووصف قصير، والمشخّص بيوصلّك للمرض المرشح قبل أي رش.')
           + '<div class="wrap page-body">'
           + '<p class="lead">مفيش فورم هنا لأننا مش بنوعد برد في وقت معين. الطريق الأسرع: تبدأ بالتشخيص، '
             'ولو محتاج حد يشوف الحقل تطلب زيارة.</p>'
           + tools([
               ('١. صوّر الأعراض', 'صورة قريبة للورقة أو الثمرة المصابة، وصورة بعيدة للنبات كله.', 'camera.html', 'شخّص من صورة'),
               ('٢. اختار العَرَض', 'لو مش عارف المرض، اختار اللي شايفه والمشخّص يرشح لك.', 'moshakhis.html', 'افتح المشخّص'),
               ('٣. راجع البرنامج', 'بعد ما تعرف المرض، شوف المستحضر المسجّل والمعدل وفترة الأمان.', 'program.html', 'افتح البرنامج'),
               ('٤. اطلب زيارة', 'لو المحصول في الأرض ومحتاج معاينة، اطلب زيارة من صفحة الزيارة.', 'visit.html', 'اطلب زيارة'),
               ('أسئلة متكررة', 'أسئلة المزارعين اللي بتتكرر وإجاباتها.', 'faq.html', 'افتح الأسئلة'),
               ('تواصل مباشر', 'تليفون وواتساب وبريد من صفحة التواصل.', 'shop-contact.html', 'افتح التواصل'),
           ])
           + note('مفيش رسوم ولا مدة رد مكتوبة هنا، لأن مفيش مصدر موثّق ليها. اللي مكتوب هو الخطوات وبس.')
           + prevnext([('articles.html', '→ المقالات'), ('shop-contact.html', 'اتصل بنا ←')])
           + '</div></section>')
built.append(('consultation.html', doc('consultation.html', 'اطلب استشارة — خطوات التشخيص والزيارة | اجروتيك جروب',
                                       'خطوات طلب الاستشارة: صورة، مشخّص الأعراض، برنامج الرش، وطلب زيارة.', section)))

# ---------------- 4. leafy ----------------
LEAFY = ['cabbage', 'lettuce', 'spinach', 'molokhia', 'radish', 'chard', 'celery', 'leek', 'arugula', 'mallow']
built.append(('leafy.html', aggregate(
    LEAFY, None,
    'كل كروت أمراض وآفات الورقيات في مكان واحد: كرنب وخس وسبانخ وملوخية وغيرها، كل كارت باسم محصوله.',
    'leafy.html', 'صفحة ٣٧ من ٤٠', '<span>الورقيات</span>', 'الورقيات')))

# ---------------- 5. herbs ----------------
HERBS = ['hibiscus', 'coriander', 'parsley', 'dill', 'fenugreek']
built.append(('herbs.html', aggregate(
    HERBS, None,
    'أمراض وآفات الأعشاب اللي عندنا كروت ليها فعلاً: كركديه، كسبرة، بقدونس، شبت، وحلبة.',
    'herbs.html', 'صفحة ٣٨ من ٤٠', '<span>الأعشاب</span>', 'الأعشاب')))

# ---------------- 6. organic ----------------
org = []
for ck, v in agro.items():
    rows_ = [r for r in v.get('rows', []) if ('عضوي' in r.get('label', '') or 'بلدي' in r.get('label', '')
                                             or any(('بلدي' in it or 'كمبوست' in it or 'عضوي' in it) for it in r.get('items', [])))]
    if rows_:
        org.append((v.get('name') or ARNAME.get(ck, ck), rows_))
org.sort(key=lambda x: -len(x[1]))
org_rows = ''.join('<tr><th style="width:150px">%s</th><td>%s</td></tr>'
                   % (nm, '<br>'.join('%s: %s' % (r['label'], ' '.join(r.get('items', [])[:2])) for r in rs[:2]))
                   for nm, rs in org[:12])
section = ('<section class="page active">'
           + phero('صفحة ٣٩ من ٤٠', '<span>الزراعة العضوية</span>', 'الزراعة العضوية',
                   'خدمة الأرض والتسميد العضوي المتخلخل وتدوير مجموعة المادة الفعالة — من أدلة الزراعة عندنا.')
           + '<div class="wrap page-body">'
           + stats([(an(len(org)), 'محصول فيه بيانات تسميد عضوي'), (an(N_ACT), 'مادة فعالة'),
                    (an(TOTAL), 'كارت مرض وآفة')])
           + '<p class="lead">الزراعة العضوية عندنا معناها: أرض مخدمة، وسماد عضوي متخلخل، وتدوير مجموعة المادة الفعالة، '
             'ومكافحة حيوية، وعدم الرش من غير تشخيص.</p>'
           + '<table class="tb"><tbody>' + org_rows + '</tbody></table>'
           + tools([
               ('المكافحة الحيوية', 'الأعداء الطبيعية والمستحضرات الحيوية.', 'biocontrol.html', 'افتح الصفحة'),
               ('دليل الأعداء الطبيعية', '%s أعداء طبيعية بالاسم والصورة.' % an(enemies['count']), 'enemies.html', 'افتح الدليل'),
               ('خريطة المبيدات الحيوية', 'مقال عن المبيدات الحيوية ومجاميعها.', 'article-biopesticides-map.html', 'اقرا المقال'),
               ('الترايكودرما', 'الفطر اللي بيشتغل على أعفان الجذور والتربة.', 'article-trichoderma.html', 'اقرا المقال'),
               ('باسيلس ثورينجينسيس', 'البكتيريا اللي بتشتغل على يرقات الحشرات.', 'article-bacillus-thuringiensis.html', 'اقرا المقال'),
               ('الأحماض العضوية', 'دور الأحماض العضوية في برامج الرش.', 'article-organic-acids.html', 'اقرا المقال'),
           ])
           + note('مفيش عندنا شهادة عضوية ولا جهة تصديق ولا قواعد تحويل مكتوبة، فالصفحة مش بتدّعي حاجة زي كده. '
                  'اللي معروض هو التسميد العضوي والمكافحة الحيوية من أدلة الزراعة.')
           + prevnext([('herbs.html', '→ الأعشاب'), ('smart.html', 'الزراعة الذكية ←')])
           + '</div></section>')
built.append(('organic.html', doc('organic.html', 'الزراعة العضوية — تسميد عضوي ومكافحة حيوية | اجروتيك جروب',
                                  'التسميد العضوي وخدمة الأرض والمكافحة الحيوية من أدلة الزراعة.', section)))

# ---------------- 7. smart ----------------
section = ('<section class="page active">'
           + phero('صفحة ٤٠ من ٤٠', '<span>الزراعة الذكية</span>', 'الزراعة الذكية',
                   'أدوات رقمية بتوفر وقت وتقلل الرش العشوائي: تشخيص بالصورة، طقس، تنبيهات، وسجل مزرعة.')
           + '<div class="wrap page-body">'
           + stats([(an(TOTAL), 'كارت في قاعدة البيانات'), (an(len(pest_rows)), 'توصية مبيد'),
                    (an(N_ACT), 'مادة فعالة'), (an(len(season)), 'محصول بتقويم موسمي')])
           + '<p class="lead">مفيش هنا أي كلام عن حساسات أو أجهزة مش موجودة. اللي مكتوب هو أدوات شغالة على الموقع.</p>'
           + tools([
               ('شخّص نباتك من صورة', 'تصوّر العَرَض والمشخّص يرشّح الأمراض.', 'camera.html', 'افتح الكاميرا'),
               ('مشخّص الأعراض', 'تختار المحصول والعَرَض وتوصل للمرض.', 'moshakhis.html', 'افتح المشخّص'),
               ('النشرة الجوية ٧ أيام', 'قرار الرش على الطقس، والريح والمطر.', 'forecast.html', 'افتح النشرة'),
               ('تنبيهات الموسم', 'الأمراض المتوقعة الشهر ده.', 'alerts.html', 'افتح التنبيهات'),
               ('حالة مزرعتي النهاردة', 'طقس ومواعيد رش وبلاغات في صفحة واحدة.', 'today.html', 'افتح الصفحة'),
               ('سجل المزرعة', 'سجّل كل رشة وارجع شوفها.', 'farm.html', 'افتح السجل'),
               ('سجل الرشات', 'الرشات اللي عملتها وفترات الأمان.', 'log.html', 'افتح السجل'),
               ('QR لكل محصول', 'كود تطبعه وتوزعه يفتح صفحة المحصول.', 'qr.html', 'افتح الأكواد'),
               ('الشرح الصوتي', 'المقالات والملاحظات بالصوت.', 'audio.html', 'افتح الصوت'),
               ('وضع مفيش نت', 'الصفحات اللي بتشتغل من غير إنترنت.', 'offline.html', 'افتح الصفحة'),
           ])
           + note('الأدوات دي كلها من غير تسجيل ولا حساب، وبتشتغل على التليفون. مفيش أجهزة أو حساسات مذكورة لأنها مش موجودة عندنا.')
           + prevnext([('organic.html', '→ الزراعة العضوية'), ('index.html', 'الرئيسية ←')])
           + '</div></section>')
built.append(('smart.html', doc('smart.html', 'الزراعة الذكية — أدوات الموقع الرقمية | اجروتيك جروب',
                                'أدوات رقمية: تشخيص بالصورة، طقس، تنبيهات، سجل مزرعة، QR، شرح صوتي.', section)))

print('nine pages:')
for f, n in built:
    print('  %-22s %6d bytes' % (f, n))
print('pest totals: insects %d nematode %d other %d total %d' % (INS, NEM, OTH, PEST_TOTAL))
