# -*- coding: utf-8 -*-
"""يبني home-2026.html من قالب كريم: يفك صور base64 ويحط بيانات حقيقية ولينكات المحاصيل."""
import io, json, os, re, base64

ROOT = '/downloads/hv2'
SRC = '/downloads/template-agrotech-5541b84e.html'
OUT = os.path.join(ROOT, 'preview2/home.html')
IMGDIR = os.path.join(ROOT, 'preview2/home2026')
os.makedirs(IMGDIR, exist_ok=True)

s = io.open(SRC, encoding='utf-8').read()

# ---------- 1) base64 → files ----------
counter = {'n': 0}


def repl_img(m):
    counter['n'] += 1
    fn = 'i%02d.jpg' % counter['n']
    with open(os.path.join(IMGDIR, fn), 'wb') as f:
        f.write(base64.b64decode(m.group(1)))
    return 'src="home2026/%s"' % fn


s = re.sub(r'src="data:image/\w+;base64,([A-Za-z0-9+/=]+)"', repl_img, s)
if 'url(data:image' in s:
    print('WARN: في صور base64 جوه CSS')
count = counter['n']

# ---------- 2) بيانات حقيقية ----------
idx = json.load(io.open(os.path.join(ROOT, 'data/amrad/index.json'), encoding='utf-8'))
cards_by_key = {}
for c in idx['crops']:
    p = os.path.join(ROOT, 'data/amrad/%s.json' % c['key'])
    if os.path.exists(p):
        cards_by_key[c['key']] = json.load(io.open(p, encoding='utf-8'))
total_cards = sum(len(v) for v in cards_by_key.values())
n_crops = len([c for c in idx['crops'] if c['key'] in cards_by_key and c['key'] not in ('x00',)])
pest = json.load(io.open(os.path.join(ROOT, 'data/pesticides.json'), encoding='utf-8'))
n_rows = len(pest['rows'])
n_acts = len({r[1] for r in pest['rows']})

print('cards', total_cards, 'crops', n_crops, 'pest rows', n_rows, 'actives', n_acts, 'imgs extracted', count)


def crop_card(key, title_prefix, tag):
    cs = cards_by_key.get(key, [])
    ar = next((c['ar'] for c in idx['crops'] if c['key'] == key), '')
    picks = [c for c in cs if c.get('images')]
    picks = picks[:4] if len(picks) >= 4 else cs[:4]
    lis = ''.join(
        '<li data-edit><a href="amrad-crop-%s.html#%s" style="color:inherit;text-decoration:none">%s</a></li>'
        % (key, c.get('id_hint', ''), c['name']) for c in picks)
    return ('<h3 data-edit><a href="crop-%s.html" style="color:inherit;text-decoration:none">%s %s</a></h3>'
            '<p data-edit>%d مرض وآفة على %s — بصور الأعراض والمكافحة والمواد الفعالة المسجّلة.</p>'
            '<ul>%s</ul>'
            '<p style="margin-top:10px"><a href="crop-%s.html" style="color:var(--gold2,#c8a24a);font-weight:900">صفحة %s كاملة ←</a></p>'
            % (key, title_prefix, ar, len(cs), ar, lis, key, ar))


def replace_card(seg, index, new_inner):
    arts = list(re.finditer(r'<article class="dcard">.*?</article>', seg, re.S))
    if index >= len(arts):
        return seg
    a = arts[index]
    old = a.group(0)
    # نحافظ على الصورة والـtag، نغيّر النصوص فقط
    img = re.search(r'<div class="ph">.*?</div>', old, re.S).group(0)
    new = '<article class="dcard">' + img + '<div class="bd">' + new_inner + '</div></article>'
    return seg[:a.start()] + new + seg[a.end():]


i0 = s.find('id="diseases"'); i1 = s.find('id="pests"')
seg = s[i0:i1]
seg = replace_card(seg, 0, crop_card('tomato', 'أمراض', 'خضروات'))
seg = replace_card(seg, 1, crop_card('mango', 'أمراض', 'فواكه'))
seg = replace_card(seg, 2, crop_card('cucumber', 'أمراض', 'خضروات'))
s = s[:i0] + seg + s[i1:]

# ---------- 3) آفات القطن: أسماء حقيقية + لينك ----------
j0 = s.find('id="pests"'); j1 = s.find('id="crops"')
pseg = s[j0:j1]
cotton = [c for c in cards_by_key.get('cotton', []) if c.get('sec') == 'insects'][:4]
if cotton:
    items = ''.join('<div><b data-edit>%s</b><span data-edit>%s</span></div>'
                    % (c['name'], (c.get('symptoms') or '')[:110].split('،')[0]) for c in cotton)
    pseg = re.sub(r'<div class="pest-list">.*?</div>\s*</div>',
                  '<div class="pest-list">' + items + '</div>'
                  '<p style="margin-top:12px"><a href="crop-cotton.html" style="color:#c8a24a;font-weight:900">كل آفات وأمراض القطن ←</a></p></div>',
                  pseg, count=1, flags=re.S)
    s = s[:j0] + pseg + s[j1:]

# ---------- 4) أرقام حقيقية في قسم about ----------
stats = ('<div class="real-stats" style="display:flex;flex-wrap:wrap;gap:14px;margin-top:18px">'
         '<div style="background:rgba(255,255,255,.06);border:1px solid rgba(255,255,255,.14);border-radius:12px;padding:10px 14px"><b style="display:block;font-size:1.4rem;color:#e5c263">%d</b><span style="font-size:.85rem;color:#c9ddcf">كارت مرض وآفة</span></div>'
         '<div style="background:rgba(255,255,255,.06);border:1px solid rgba(255,255,255,.14);border-radius:12px;padding:10px 14px"><b style="display:block;font-size:1.4rem;color:#e5c263">%d</b><span style="font-size:.85rem;color:#c9ddcf">محصول</span></div>'
         '<div style="background:rgba(255,255,255,.06);border:1px solid rgba(255,255,255,.14);border-radius:12px;padding:10px 14px"><b style="display:block;font-size:1.4rem;color:#e5c263">%d</b><span style="font-size:.85rem;color:#c9ddcf">مستحضر مسجّل</span></div>'
         '<div style="background:rgba(255,255,255,.06);border:1px solid rgba(255,255,255,.14);border-radius:12px;padding:10px 14px"><b style="display:block;font-size:1.4rem;color:#e5c263">%d</b><span style="font-size:.85rem;color:#c9ddcf">مادة فعالة</span></div>'
         '</div>') % (total_cards, n_crops, n_rows, n_acts)
pass


# ---------- 5) استبدال نصوص القالب بنصوص بتاعتنا ----------
LIVE = 'https://karim-rabie-4172.github.io/agrotech-diagnose/'
COPY = [
    ('زراعة ذكية لمستقبل أخضر ومستدام', 'أمراض وآفات المحاصيل — بالصور والأعراض وخطة المكافحة'),
    ('حلول متكاملة لكل مراحل الزراعة', 'اللي بيقدمه الموقع'),
    ('من أول ظهور الأعراض على الورقة لحد برنامج المكافحة الكامل — دعم فني يمشي معاك خطوة بخطوة.',
     'من أول ظهور الأعراض على الورقة لحد برنامج المكافحة: تشخيص بالصور، ثم مبيد مسجّل بالجرعة وفترة الأمان.'),
    ('زراعة دقيقة', 'تشخيص قبل الرش'),
    ('متابعة المحصول أول بأول واكتشاف المشكلة قبل ما تكبر.', 'الفرق بين مرض وآخر يبدأ من شكل الإصابة ومكانها على النبات.'),
    ('اعرف المرض قبل ما ينتشر', 'أمراض النبات بالصور'),
    ('أهم الأمراض اللي بتصيب المحاصيل عندنا، وأعراضها المميزة عشان تلحقها بدري.',
     'أكثر الأمراض اللي بتصيب المحاصيل عندنا، وأعراضها المميزة على الورق والثمار والجذور.'),
    ('مكافحة ذكية مش رش وخلاص', 'مكافحة الآفات بالبرنامج'),
    ('المكافحة المتكاملة تجمع بين المتابعة والوقاية والمبيد المناسب في التوقيت المناسب.',
     'متابعة دورية + الطور الحساس للآفة + مبيد مسجّل في التوقيت المناسب.'),
    ('دليلك لكل محصول: أهم مشاكله وازاي تتعامل معاها', 'دليل المحاصيل: ٨٣ محصول بعدد كروت حقيقي'),
    ('اختار نوع المحصول عشان تعرض البطاقات الخاصة بيه.', 'اختار المحصول تشوف كروت أمراضه وآفاته بالصور.'),
    ('يعني إيه EC و SC و WP؟', 'أنواع المستحضرات: EC وSC وWP'),
    ('بدّل المجموعة… تحافظ على المبيد', 'تدوير مجموعة المادة الفعالة'),
    ('مقالات عملية من قلب الحقل', 'مقالات من بيانات الموقع'),
    ('عندك مشكلة في المحصول؟ احكي لنا عليها', 'عندك مشكلة في المحصول؟ ابعت صورة ووصف'),
    ('تواصل مع اجروتيك جروب', 'تواصل معانا'),
    ('منصّة معلوماتية عن أمراض النبات ومكافحة الآفات ودليل المحاصيل ومستحضرات المبيدات وإدارة المقاومة.',
     '٢٢٦١ كارت مرض وآفة على ٨٣ محصول، و٢١٦٣ توصية مبيد مسجّلة، و٥٠٩ مادة فعالة.'),
    ('نحو زراعة أذكى… لحياة أفضل', 'تشخيص قبل الرش'),
    ('زراعة مستدامة، رؤية مستقبلية', 'أمراض النبات ومكافحة الآفات'),
    ('زراعة مستدامة ، رؤية مستقبلية', 'أمراض النبات ومكافحة الآفات'),
    ('مهندس دعم فني', 'مهندس مكافحة آفات'),
    ('م. كريم ربيع — مهندس دعم فني', 'كريم ربيع — مهندس مكافحة آفات'),
    ('استشارة مجانية: صِف المشكلة أو ابعت صورة الأعراض وهنرد عليك بالتوصية.',
     'استشارة: ابعت صورة الأعراض ووصف قصير، ويترد عليك بالتشخيص والتوصية.'),
    ('برامج مكافحة متكاملة تراعي سلامة المحصول والبيئة وفترة الأمان قبل الحصاد.',
     'برامج مكافحة بتراعي فترة الأمان قبل الحصاد.'),
    ('شرح مبسط لمستحضرات المبيدات وتصنيف IRAC لإدارة المقاومة.', 'المستحضرات وتصنيف IRAC لإدارة المقاومة.'),
    ('راقب وافحص', 'افحص قبل ما تقرر'),
    ('افحص المحصول بانتظام وحدد الآفة وعددها قبل قرار الرش.', 'افحص الورق السفلي والمصائد قبل أي قرار رش.'),
    ('اختار التوقيت', 'اختار الطور الحساس'),
    ('رش في الطور الحساس للآفة، ويفضل الصباح الباكر أو آخر النهار.', 'الرش في الطور الحساس للآفة، ويفضل الصباح الباكر أو آخر النهار.'),
    ('بدّل المجموعة', 'دوّر المادة الفعالة'),
    ('غيّر مجموعة IRAC كل مرة عشان متتكونش مقاومة.', 'غيّر مجموعة IRAC كل مرة عشان متتكونش مقاومة.'),
    ('احترم فترة الأمان', 'احترم فترة ما قبل الحصاد'),
    ('متحصدش قبل انتهاء فترة ما قبل الحصاد المكتوبة على العبوة.', 'متحصدش قبل انتهاء فترة ما قبل الحصاد المكتوبة على العبوة.'),
    ('تحديد المرض من شكل الأعراض على الورق والثمار والجذور، والفرق بينه وبين نقص العناصر.',
     '٢٢٦١ كارت: أعراض مكتوبة من الأدلة، وصور حقيقية لكل مرض.'),
    ('مكافحة متكاملة للحشرات والأكاروسات بتبديل مجموعات IRAC وتوقيت رش مظبوط.',
     'توصيات مسجّلة للحشرات والأكاروسات بالجرعة وفترة الأمان.'),
    ('الفرق بين EC وSC وWP وغيرها، وازاي تختار الصورة المناسبة لمحصولك وطريقة الرش.',
     'أنواع المستحضرات واختيار الصورة المناسبة لطريقة الرش.'),
    ('خطط تبديل بين مجموعات طريقة التأثير عشان الآفة متكوّنش مقاومة وتفضل المكافحة فعالة.',
     'تبديل مجموعات طريقة التأثير عشان الآفة متكوّنش مقاومة.'),
]
miss = []
for a, b in COPY:
    if a in s:
        s = s.replace(a, b)
    else:
        miss.append(a[:40])
print('copy not found:', miss)

# ---------- 6) لينكات داخلية → الموقع الحالي ----------
s = re.sub(r'href="((?:crop|amrad|amrad-crop|article|deficiency|crops|library)[a-z0-9-]*\.html)', r'href="' + LIVE + r'\1', s)


# ---------- 7) عناوين الأقسام (القالب كان مقسّمها spans) ----------
NEW_H1 = 'أمراض وآفات المحاصيل — بالصور والأعراض وخطة المكافحة'
NEW_HERO_P = ('٢٢٦١ كارت مرض وآفة على ٨٣ محصول، بأعراض مكتوبة من الأدلة وصور حقيقية، '
              'ومبيدات مسجّلة بالجرعة وفترة ما قبل الحصاد. مفيش رشة من غير تشخيص.')
pass  # hero paragraph handled by COPY below
s = re.sub(r'<h1>.*?</h1>', '<h1>' + NEW_H1 + '</h1>', s, count=1, flags=re.S)

NEW_H2 = [
    'مين اللي بيبني المحتوى',
    'اللي بيقدمه الموقع',
    'أمراض النبات بالصور',
    'مكافحة الآفات بالبرنامج',
    'دليل المحاصيل: ٨٣ محصول بعدد كروت حقيقي',
    'أنواع المستحضرات: EC وSC وWP',
    'تدوير مجموعة المادة الفعالة',
    'مقالات من بيانات الموقع',
    'عندك مشكلة في المحصول؟ ابعت صورة ووصف',
    'تواصل معانا',
]
_seq = {'i': 0}


def _h2(m):
    i = _seq['i']
    _seq['i'] += 1
    if i < len(NEW_H2):
        return '<h2>' + NEW_H2[i] + '</h2>'
    return m.group(0)


s = re.sub(r'<h2>.*?</h2>', _h2, s, flags=re.S)
print('h2 replaced:', _seq['i'])


# ---------- 8) الهيرو: البادج والنص التعريفي ----------
s = re.sub(r'(<span class="badge"[^>]*>).*?(</span>)',
           lambda m: m.group(1) + 'أمراض النبات ومكافحة الآفات' + m.group(2), s, count=1, flags=re.S)
s = re.sub(r'(<p class="lead"[^>]*>).*?(</p>)',
           lambda m: m.group(1) + NEW_HERO_P + m.group(2), s, count=1, flags=re.S)


# ---------- 9) فقرات القالب الباقية ----------
PARA = {
    'متابعة المحصول أول بأول': 'الفرق بين مرض وآخر يبدأ من شكل الإصابة ومكانها على النبات.',
    'تحديد المرض من شكل الأعراض': '٢٢٦١ كارت: أعراض مكتوبة من الأدلة، وصور حقيقية لكل مرض.',
    'مكافحة متكاملة للحشرات': 'توصيات مسجّلة للحشرات والأكاروسات بالجرعة وفترة الأمان.',
    'الفرق بين EC وSC': 'أنواع المستحضرات واختيار الصورة المناسبة لطريقة الرش.',
    'خطط تبديل': 'تبديل مجموعات طريقة التأثير عشان الآفة متكوّنش مقاومة.',
    'منصّة معلوماتية': NEW_HERO_P,
    'منصة معلوماتية': NEW_HERO_P,
    'دليل المحاصيل ومستحضرات': NEW_HERO_P,
}


def _pfix(m):
    attrs, txt = m.group(1), m.group(2)
    if '<' in txt:
        return m.group(0)
    for k, v in PARA.items():
        if k in txt:
            return '<p' + attrs + '>' + v + '</p>'
    return m.group(0)


s = re.sub(r'<p([^>]*)>([^<]{5,600}?)</p>', _pfix, s, flags=re.S)


# ---------- 10) شيل شريط المحرر من نسخة المعاينة ----------
s = re.sub(r'<div class="editbar" id="editbar">.*?</div>\s*</div>',
           '<div class="editbar" id="editbar" style="display:none!important" aria-hidden="true"></div>', s, count=1, flags=re.S)
if '</head>' in s:
    s = s.replace('</head>', '<style>.editbar,#editbar{display:none!important}</style></head>', 1)

io.open(OUT, 'w', encoding='utf-8').write(s)
print('wrote', OUT, os.path.getsize(OUT) // 1024, 'KB')
