#!/usr/bin/env python3
"""مولّد صفحات المحاصيل: نظام واحد، لون المحصول، صورة هيرو، ومحتوى من بيانات الموقع.
الاستخدام: python3 _build_crop_page.py cucumber   (مفتاح واحد أو أكتر)
مفيش رقم أو توصية من عندنا: كل حاجة من data/crop-content.json + data/library.json."""
import json, io, os, re, html, sys

# --- مطابقة اسم المحصول مع تسمية اللوحات في data/dz.json (قمح / أرز / بطاطس ...) ---
def _load_dz_labels():
    try:
        d = json.load(io.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', 'dz.json'), encoding='utf-8'))
        # التسميات اللي ليها لوحات فعلًا (مش كل المحاصيل المذكورة في الداتا)
        return set(c.get('crop') for c in d.get('cards') or [] if c.get('crop'))
    except Exception:
        return set()


DZ_LABELS = _load_dz_labels()


def dz_label_for(name_ar):
    """يرجّع تسمية اللوحات المطابقة لاسم المحصول، أو None لو مفيش لوحات ليه."""
    if not DZ_LABELS:
        return None
    n = (name_ar or '').strip()
    bare = n[2:] if n.startswith('\u0627\u0644') else n
    cands = [n, bare]
    for part in reversed(bare.split()):
        cands.append(part[2:] if part.startswith('\u0627\u0644') else part)
    for c in cands:
        if c in DZ_LABELS:
            return c
    return None


try:
    import _deficiency_block as DEFB
except Exception:
    DEFB = None

CONTENT = json.load(io.open('data/crop-content.json', encoding='utf-8'))
RATES = json.load(io.open('data/rates-parsed.json', encoding='utf-8'))
LIBALL = json.load(io.open('data/library.json', encoding='utf-8'))
try:
    DMAP = json.load(io.open('data/disease-page-map.json', encoding='utf-8'))
except Exception:
    DMAP = {}
_DREV = {}
for _c, _m in DMAP.items():
    for _n, _eid in _m.items():
        _DREV[(_c, _eid)] = 'disease-%s-%s.html' % (_c, _n)
CROPS = json.load(io.open('data/crops.json', encoding='utf-8'))
GAL_LIB = json.load(io.open('data/gallery.json', encoding='utf-8'))


def _slug(c):
    return re.sub(r'[^a-z0-9]+', '-', str(c).lower()).strip('-')


# خريطة «FRAC 3» → صفحة المجموعة على الموقع (من ملفات المجاميع)
GROUP_PAGES = {}
for _sysname, _fn in (('HRAC', 'data/groups-hrac.json'), ('FRAC', 'data/groups-frac.json'), ('IRAC', 'data/groups-irac.json')):
    try:
        _d = json.load(io.open(_fn, encoding='utf-8'))
    except Exception:
        continue
    for _g in (_d.get('groups') or []):
        _code = str(_g.get('code') or '').strip()
        if _code:
            GROUP_PAGES['%s %s' % (_sysname, _code)] = 'group-%s-%s.html' % (_sysname.lower(), _slug(_code))

GREF = ('display:inline-block;font-size:10.5px;font-weight:800;color:#2c5a48;background:#eef3ea;'
        'border:1px solid #dbe6db;border-radius:999px;padding:0 7px;margin-inline-start:4px;text-decoration:none')

# حد أدنى لعرض الصورة المعروضة (بكسل) - أقل من كده تتشال من العرض
MINW = 700

try:
    HIDDEN_XC = json.load(io.open('data/hidden-crosscrop.json', encoding='utf-8'))
except Exception:
    HIDDEN_XC = {}
try:
    IMGW = json.load(io.open('data/img-widths.json', encoding='utf-8'))
except Exception:
    IMGW = {}


_WCACHE = {}


def img_w(p):
    if not p:
        return 0
    p = p.split('?')[0]
    if p in _WCACHE:
        return _WCACHE[p]
    w = 0
    try:
        from PIL import Image
        with Image.open(p) as im:
            w = im.size[0]
    except Exception:
        v = IMGW.get(p)
        w = v[0] if v else 0
    _WCACHE[p] = w
    return w


# الصورة بتتقبل بأي عرض لو مصدرها مادة كريم نفسه (مكتبة الموقع أو كتبه)،
# والصور الخارجية (ويكيميديا/iNaturalist/Bugwood/أي أرشيف أو رخصة) لازم 700 بكسل.
OWN_BOOK_MARKS = ('لوحات', 'كتاب لجنة المبيدات', 'Diseases and Pests of Vegetable Crops', 'الكتاب الكندي', '.pdf')
EXT_MARKS = ('http', 'CC0', 'CC BY', 'CC-BY', 'Public domain', 'Wikimedia', 'iNaturalist', 'Bugwood',
             'IPM Images', 'Pestoscope', 'LucidCentral', 'رخصة')


def _src_text_map():
    _m = {}
    for _k, _v in (CONTENT or {}).items():
        if not isinstance(_v, dict):
            continue
        for _e in (_v.get('entries') or []):
            if not isinstance(_e, dict):
                continue
            _s = (_e.get('img_source') or '').strip()
            for _f in ('img', 'img2', 'img3', 'img4', 'img5', 'img6', 'img7', 'img8'):
                _p = (_e.get(_f) or '')
                if _p:
                    _m.setdefault(_p.split('?')[0], _s)
    return _m


SRC_TEXT = _src_text_map()
GAL_OWN, GAL_EXT = set(), set()
for _g in (GAL_LIB if isinstance(GAL_LIB, list) else []):
    if isinstance(_g, dict) and _g.get('img'):
        (GAL_EXT if (_g.get('credit') or '').strip() else GAL_OWN).add(_g['img'].split('?')[0])


def is_own_img(p):
    b = (p or '').split('?')[0]
    if not b:
        return False
    if b in GAL_OWN:
        return True
    if b in GAL_EXT:
        return False
    s = SRC_TEXT.get(b) or ''
    # سطر «استخدام تعليمي» معناه صورة من أرشيف الموقع نفسه → مادة كريم، بتظهر بأي عرض
    if 'استخدام تعليمي' in s:
        return True
    if any(t in s for t in EXT_MARKS):
        return False
    if any(t in s for t in OWN_BOOK_MARKS):
        return True
    # ملف موجود في ريبو الموقع ومفيش سطر مصدر خارجي عليه → مادة كريم
    return os.path.exists(b)


def ok_img(p):
    if not p:
        return False
    b = p.split('?')[0]
    if not os.path.exists(b):
        return False
    if is_own_img(b):
        return True
    return img_w(p) >= MINW

try:
    VAR = json.load(io.open('data/img-variants.json', encoding='utf-8'))
except Exception:
    VAR = {}


EFF_TITLE = 'مواد فعالة بتكافح المرض ده'


def efficacy_of(e):
    """يقرأ efficacy الجديد، ولو مش موجود يرجع للمفاتيح القديمة actives_effective."""
    ef = e.get('efficacy')
    if isinstance(ef, dict):
        acts = []
        for x in (ef.get('actives') or []):
            if not isinstance(x, dict):
                continue
            acts.append({'a': str(x.get('active') or '').strip(),
                         'ar': str(x.get('active_ar') or '').strip(),
                         'g': [_grp_txt(g) for g in (x.get('group') or []) if _grp_txt(g)],
                         'c': [str(c).strip() for c in (x.get('crops_registered') or []) if str(c).strip()],
                         'dose': x.get('dose')})
        return {'title': str(ef.get('title') or EFF_TITLE).strip(), 'actives': acts,
                'text': str(ef.get('text') or '').strip(), 'note': str(ef.get('note') or '').strip(),
                'legacy': False}
    le = e.get('actives_effective')
    if isinstance(le, list):
        acts = []
        for x in le:
            if not isinstance(x, dict):
                continue
            acts.append({'a': str(x.get('active') or '').strip(), 'ar': '',
                         'g': [], 'c': [str(c).strip() for c in (x.get('registered_on') or []) if str(c).strip()]})
        return {'title': EFF_TITLE, 'actives': acts, 'text': '',
                'note': str(e.get('actives_effective_note') or '').strip(), 'legacy': True}
    return None



def _grp_txt(g):
    """المجموعة ممكن تكون نص أو dict {committee, code, name}."""
    if isinstance(g, dict):
        c = str(g.get('committee') or '').strip()
        code = str(g.get('code') or '').strip()
        return (c + ' ' + code).strip() if (c or code) else str(g.get('name') or '').strip()
    return str(g).strip()


def _reg_list(v):
    if isinstance(v, (list, tuple)):
        return [str(x).strip() for x in v if str(x).strip()]
    return [x.strip() for x in str(v or '').split('،') if x.strip()]


OLD_NOTE_MARK = 'المعدل وفترة الأمان بيتحددوا'


def active_rate(a):
    """معدل المادة: من dose لو موجود، وإلا من المادة نفسها (rate/unit)."""
    if not isinstance(a, dict):
        return ''
    d = a.get('dose') if isinstance(a.get('dose'), dict) else {}
    rate = str(d.get('rate') or '').strip()
    unit = str(d.get('unit') or '').strip()
    if not rate:
        rate = str(a.get('rate') or '').strip()
        unit = str(a.get('unit') or '').strip()
    if not rate:
        return ''
    if unit and unit not in rate:
        rate = (rate + ' ' + unit).strip()
    return rate


def eff_html(e, acts_fallback=None, compact=False):
    ef = efficacy_of(e)
    if ef:
        head = '<b style="display:block;font-size:11.5px;margin-bottom:3px">%s</b>' % esc(ef['title'])
        rows = []
        for a in ef['actives']:
            nm = (a['ar'] + ((' (%s)' % a['a']) if a['a'] else '')) if a['ar'] else a['a']
            rt = active_rate(a)
            line = (nm + (' — ' + rt if rt else '')) if nm else rt
            gl = ''
            for t in (a.get('g') or []):
                if t in GROUP_PAGES:
                    gl += '<a href="%s" style="%s">%s</a>' % (GROUP_PAGES[t], GREF, esc(t))
                else:
                    gl += '<span style="%s">%s</span>' % (GREF, esc(t))
            if line:
                rows.append('<span style="display:block;padding:2px 0">• %s%s</span>' % (esc(line), gl))
        more = ''
        body = ''.join(rows)
        if not ef['actives'] and ef['text']:
            body = '<span style="display:block">%s</span>' % esc(ef['text'][:400])
        _nt = '' if OLD_NOTE_MARK in ef['note'] else ef['note']
        note = ('<i style="display:block;font-size:10.5px;opacity:.8;margin-top:3px">%s</i>' % esc(_nt)) if _nt else ''
        return '<span class="t-act">%s%s%s%s</span>' % (head, body, more, note)
    if acts_fallback:
        return '<span class="t-act">المادة الفعالة: %s</span>' % esc('، '.join(acts_fallback[:3]))
    ra = [str(x).strip() for x in (e.get('registered_actives_on_crop_kind') or []) if str(x).strip()]
    if ra:
        return '<span class="t-act">مواد فعالة مسجلة على المحصول: %s</span>' % esc('، '.join(ra[:4]))
    return ''


def img_tag(src, alt, sizes='(max-width:699px) 78vw, 320px'):
    v = VAR.get(src) or {}
    w = img_w(src)
    h = (IMGW.get(src) or [0, 0])[1]
    parts = ['%s %sw' % (v[t], t) for t in sorted(v, key=lambda x: int(x))]
    if w:
        parts.append('%s %dw' % (src, w))
    ss = (' srcset="%s" sizes="%s"' % (esc(', '.join(parts)), esc(sizes))) if len(parts) > 1 else ''
    dim = (' width="%d" height="%d" style="max-width:%dpx"' % (w, h, w)) if w and h else ''
    return '<img src="%s"%s%s alt="%s" loading="lazy" decoding="async">' % (esc(src), ss, dim, esc(alt))

AKM = json.load(io.open('data/active-kind-map.json', encoding='utf-8'))
def _ak(x):
    return AKM.get(re.sub(r'[^a-z0-9]', '', str(x).lower()), '')
def want_kind(kind):
    k = (kind or '').strip()
    if k == 'مرض فطري':
        return 'frac'
    if k in ('حشرة', 'أكاروس', 'نيماتودا'):
        return 'irac'
    if k in ('حشيشة', 'حشائش'):
        return 'hrac'
    return ''
def filter_actives(kind, actives):
    w = want_kind(kind)
    if not w:
        return []
    return [x for x in actives if _ak(x) == w]


COLORS = {'tomato':'#c0392b','cucumber':'#2f7d32','wheat':'#c9a227','maize':'#d9a441','potato':'#8d6e63',
 'onion':'#7b5ea7','garlic':'#6d8f4e','pepper':'#d35400','eggplant':'#5b3a8e','okra':'#4e7d3a',
 'grape':'#6a2c70','citrus':'#e08b1e','mango':'#e6a817','strawberry':'#c2185b','banana':'#d4b106',
 'datepalm':'#8b5e34','apple':'#b03a2e','fig':'#7d4a8d','peach':'#e07a5f','pomegranate':'#9b1b30',
 'olive':'#6b7d3a','pear':'#a8b545','guava':'#7cb342','watermelon':'#2e7d32','melon-watermelon':'#2e7d32',
 'cantaloupe':'#d9a441','pumpkin':'#d2691e','zucchini':'#3f7d20','cabbage':'#4b7f3a','cauliflower':'#8a9a5b',
 'carrot':'#e07b39','turnip':'#8a6d9e','lettuce':'#5f9e3f','spinach':'#2f6b3a','beans':'#4c7a34',
 'faba':'#5b7d3a','pea':'#4f8a3d','lentil':'#a9762f','chickpea':'#c19a4a','rice':'#8a9a3b',
 'cotton':'#b8a06a','sugarcane':'#6f8f3a','sugarbeet':'#8e3b6b','sesame':'#b08d57','peanut':'#b78628',
 'sunflower':'#d4a017','soybean':'#5d7a3a','flax':'#5a7d9a','hibiscus':'#8b1e3f','cowpea':'#6d7a3a',
 'barley':'#c2a24a','berseem':'#3f7a3f','artichoke':'#6b8e4e','sweetpotato':'#b5651d','broccoli':'#3f6b3a',
 'kousa-lub':'#5f8f3a','seedmelon':'#2e7d32','shahd':'#4a7d3a','cherimoya':'#7a9a4a','persimmon':'#e07b39',
 'plum':'#6a2c70','apricot':'#e08b1e','quince':'#d4b106','kiwi':'#6f8f3a','almond':'#a9762f',
 'avocado':'#4e7d3a','papaya':'#e08b1e','pricklypear':'#6d8f4e','cycadpalm':'#4e7d3a','minor-fruits':'#7a5ea7'}

MIST = json.load(io.open('data/crop-mistakes.json', encoding='utf-8'))

MISTAKES_BY_CROP = {'tomato': [
    ("شتلة مجهولة المصدر", "لتوفير الفرق في السعر — بتيجي مع فيروس أو بكتيريا تخرب الموسم كله."),
    ("آزوت زيادة في أول الموسم", "ورق كبير، عقد قليل، وإصابة أعلى."),
    ("ري غزير بعد جفاف", "تشقق ثمار وعفن طرف زهري."),
    ("رش نفس المجموعة ٤–٥ مرات", "مقاومة سريعة وخسارة الفلوس."),
    ("الرش في عز الحر أو وقت التزهير", "حرق وتقليل عقد وضرر للنحل."),
]}

PDF_TITLES = [('guide', 'دليل زراعة %s وإنتاجها'), ('pest', 'آفات %s وبرنامج المكافحة'),
              ('spray-card', 'كارت الرش'), ('card2026', 'بطاقة الموسم ٢٠٢٦'),
              ('wd', 'حشائش %s'), ('-10', 'أمراض %s'), ('diseases', 'أمراض %s')]


def hex2rgb(h):
    h = h.lstrip('#')
    return '%d,%d,%d' % tuple(int(h[i:i+2], 16) for i in (0, 2, 4))


def shade(h, k):
    r, g, b = (int(h.lstrip('#')[i:i+2], 16) for i in (0, 2, 4))
    f = lambda v: max(0, min(255, int(v * k)))
    return '#%02x%02x%02x' % (f(r), f(g), f(b))


def clean_img(p):
    return (p or '').split('?')[0]


def esc(t):
    return html.escape(str(t or ''))


def short(t, n):
    t = re.sub(r'\s+', ' ', str(t or '')).strip()
    return t if len(t) <= n else t[:n].rsplit(' ', 1)[0] + '…'


def old_mistakes(key):
    f = 'crop-%s.html' % key
    src = ''
    try:
        import subprocess
        src = subprocess.run(['git', 'show', 'HEAD:%s' % f], capture_output=True, text=True).stdout or ''
    except Exception:
        src = ''
    if not src and os.path.exists(f):
        src = io.open(f, encoding='utf-8').read()
    if not src:
        return None
    i = src.find('id="mistakes"')
    if i < 0:
        return None
    j = src.find('<ul', i)
    k = src.find('</ul>', j)
    if j < 0 or k < 0:
        return None
    items = re.findall(r'<li[^>]*>(.*?)</li>', src[j:k], re.S)
    out = []
    for it in items:
        txt = html.unescape(re.sub(r'<[^>]+>', '', it)).strip()
        if not txt:
            continue
        if ':' in txt:
            a, b = txt.split(':', 1)
            out.append((a.strip(), b.strip()))
        else:
            out.append((txt, ''))
    return out or None


def old_page(key):
    f = 'crop-%s.html' % key
    try:
        import subprocess
        src = subprocess.run(['git', 'show', 'HEAD:%s' % f], capture_output=True, text=True).stdout or ''
    except Exception:
        src = ''
    if not src and os.path.exists(f):
        src = io.open(f, encoding='utf-8').read()
    return src


def old_assets(key):
    src = old_page(key)
    dis, pdfs, used = [], [], set()
    for m in re.finditer(r'<a[^>]+href="(disease-[^"?#]+\.html)[^"]*"[^>]*>(.*?)</a>', src, re.S):
        url, txt = m.group(1), html.unescape(re.sub(r'<[^>]+>', '', m.group(2))).strip()
        if url not in used:
            used.add(url)
            dis.append((url, txt))
    seen = set()
    for m in re.finditer(r'<a[^>]+href="(pdf/[^"?#]+\.pdf)[^"]*"[^>]*>(.*?)</a>', src, re.S):
        url, txt = m.group(1), html.unescape(re.sub(r'<[^>]+>', '', m.group(2))).strip()
        if url in seen:
            continue
        seen.add(url)
        pdfs.append((url, txt))
    return dis, pdfs


def template():
    src = io.open('_build_crop_tomato_v2.py', encoding='utf-8').read()
    t = src.split("page = '''", 1)[1].split("\n'''", 1)[0]
    t = t.replace('الطماطم', '@@crop@@').replace('>طماطم<', '>@@cropshort@@<')
    t = t.replace('images/heroes/tomato.jpg', '@@hero@@')
    t = t.replace('#c0392b', '@@color@@').replace('#5e1a12', '@@dark@@')
    t = t.replace('rgba(192,57,43', 'rgba(@@rgb@@').replace('rgba(94,26,18', 'rgba(@@rgbd@@')
    # سكشن الأخطاء: يظهر بس للمحاصيل اللي ليها قائمة أخطاء في المولّد
    a = t.index('<section class="t-sec" id="mistakes">')
    b = t.index('</section>', a) + len('</section>')
    t = t[:a] + '@@mistakes_block@@' + t[b:]
    for sid, tok in (('symptoms', 'sec_sym'), ('cycle', 'sec_cycle'), ('program', 'sec_prog'), ('check', 'sec_check')):
        a = t.index('<section class="t-sec" id="%s">' % sid)
        b = t.index('</section>', a) + len('</section>')
        t = t[:a] + '@@%s@@' % tok + t[b:]
    t = t.replace('<a href="#symptoms">١ · الأعراض</a>', '@@nav_sym@@')
    t = t.replace('<a href="#cycle">٢ · دورة الإصابة</a>', '@@nav_cycle@@')
    t = t.replace('<a href="#program">٣ · برنامج الرش</a>', '@@nav_prog@@')
    t = t.replace('<a href="#mistakes">٤ · أخطاء متكررة</a>', '@@nav_mistakes@@')
    t = t.replace('<a href="#check">٥ · قبل ما ترش</a>', '<a href="#check">@@num_check@@ · قبل ما ترش</a>')
    t = t.replace('<span class="num">٥</span> قبل ما ترش', '<span class="num">@@num_check@@</span> قبل ما ترش')
    t = t.replace('— اعرف المرض، برنامج الرش، والأخطاء اللي بتكلف الموسم', '@@title_tail@@')
    # بلوك نقص العناصر: بيتحط بعد سكشن الأعراض (فاضي لو المحصول مفيهوش نقص موثق)
    t = t.replace('@@sec_sym@@', '@@sec_sym@@@@sec_defic@@@@sec_dz@@', 1)
    if 'js/img-zoom.js' not in t:
        t = t.replace('</body>', '<script src="js/img-zoom.js?v=1" defer></script>\n</body>', 1)
    t = t.replace('id="check">', 'id="check">')
    # لينك الفيديوهات في الهيدر والفوتر + نسخة crop-chips (عشان ميتشالش في أي إعادة بناء)
    if 'videos.html' not in t:
        t = t.replace('<a href="index.html">الرئيسية</a></nav>',
                      '<a href="index.html">الرئيسية</a><a href="videos.html">الفيديوهات</a><a href="guide.html">دليل المبيدات</a><a href="deficiency.html?v=567" style="color:#facc15">نقص العناصر</a><a href="images.html?v=568">مكتبة الصور</a> <a href="diseases.html">أمراض من المراجع</a><a href="amrad.html">أمراض المحاصيل</a></nav>')
        t = t.replace('<a href="sitemap.html">خريطة الموقع</a>',
                      '<a href="sitemap.html">خريطة الموقع</a> · <a href="videos.html">الفيديوهات</a> · <a href="guide.html">دليل المبيدات</a> · <a href="deficiency.html?v=567" style="color:#facc15">نقص العناصر</a>')
    t = t.replace('crop-chips.js?v=570', 'crop-chips.js?v=572').replace('crop-chips.js?v=571', 'crop-chips.js?v=572')
    return t



JUNK_NAME = ('أعراض مصوّرة', 'مستحضرات مسجّلة', 'غير محددة في البيانات', 'البيانات مش بتسمّي', 'من غير اسم', 'غير محدد')
JUNK_EXACT = {'', 'مرض', 'عَرَض', 'عرض', 'الآفة', 'آفة', 'مظهر الإصابة', 'صورة'}


def is_junk_name(n):
    n = (n or '').strip()
    if n in JUNK_EXACT or len(n) < 4:
        return True
    if any(j in n for j in JUNK_NAME):
        return True
    if n.startswith('معاملة بذرة'):
        return True
    return False


def canon_kind(raw):
    t = (raw or '').replace('\u0640', '').strip()
    if not t:
        return 'غير مصنّف'
    KINDS = ('مرض فطري', 'مرض بكتيري', 'فيروس', 'فيتوبلازما', 'حشرة', 'أكاروس',
             'نيماتودا', 'حشيشة', 'نقص عنصري', 'اضطراب فيسيولوجي', 'اضطراب وراثي', 'غير مصنّف')
    if t in KINDS:
        return t
    n = t.replace('أ', 'ا').replace('إ', 'ا').replace('آ', 'ا')
    if 'فطر' in n:
        return 'مرض فطري'
    if 'بكتير' in n:
        return 'مرض بكتيري'
    if 'فيروس' in n:
        return 'فيروس'
    if 'فيتوبلازما' in n:
        return 'فيتوبلازما'
    if 'نيماتو' in n:
        return 'نيماتودا'
    if 'اكاروس' in n or 'أكاروس' in n or 'حلم' in n:
        return 'أكاروس'
    if 'حشر' in n or 'دودة' in n or 'ديدان' in n:
        return 'حشرة'
    if 'حشيش' in n or 'حشائش' in n:
        return 'حشيشة'
    if 'نقص' in n or 'عنصر' in n:
        return 'نقص عنصري'
    if 'وراث' in n:
        return 'اضطراب وراثي'
    if 'اضطراب' in n or 'فسيولوج' in n or 'فيسيولوج' in n:
        return 'اضطراب فيسيولوجي'
    return 'غير مصنّف'


def clean_entries(ents):
    """كل مدخل في الداتا يظهر كارت — من غير فلتر تكرار ولا استبعاد."""
    return [e for e in ents if isinstance(e, dict) and (e.get('name_ar') or '').strip()]


FOLD_CSS = ('<style>'
            '.t-fold{background:#fff;border:1.5px solid #dcd7c6;border-radius:16px;margin:0 0 10px;'
            'box-shadow:0 6px 18px -16px rgba(0,0,0,.5);overflow:hidden}'
            '.t-fold>summary{list-style:none;cursor:pointer;display:flex;align-items:center;gap:10px;'
            'padding:14px 16px;font-size:16px;font-weight:900;color:#0b2e22}'
            '.t-fold>summary::-webkit-details-marker{display:none}'
            '.t-fold>summary .num{background:#c8a24a;color:#1d1503;border-radius:999px;padding:2px 9px;font-size:13px;font-weight:900}'
            '.t-fold>summary:after{content:"\\25BC";margin-inline-start:auto;font-size:12px;color:#5d6b60}'
            '.t-fold[open]>summary{background:#0b2e22;color:#f4e4b6}'
            '.t-fold[open]>summary:after{content:"\\25B2";color:#f4e4b6}'
            '.t-fold-in{padding:10px 14px 14px}'
            '.t-sec>.w>h2{display:none}'
            '</style>')

FOLD_JS = ('<script>(function(){'
           'function openHash(){var h=(location.hash||"").replace("#","");if(!h)return;'
           'var el=document.getElementById(h);if(!el)return;'
           'var sec=el.closest?el.closest("section.t-sec"):null;if(!sec)return;'
           'var d=sec.querySelector("details.t-fold");if(d)d.open=true;}'
           'window.addEventListener("hashchange",openHash);openHash();})();</script>')


GAL_CSS = ('<style>'
           '.t-galgrid{display:grid;grid-template-columns:1fr;gap:12px}'
           '@media(min-width:700px){.t-galgrid{grid-template-columns:1fr 1fr}}'
           '.t-galfig{margin:0;background:#fff;border:1.5px solid #dcd7c6;border-radius:14px;overflow:hidden}'
           '.t-galfig img{width:100%;height:auto;max-height:none;object-fit:contain;display:block;background:#f4f1e6}'
           '.t-galzoom{display:block;line-height:0}'
           '.t-galfig figcaption{padding:11px 13px 13px;font-size:13.5px;line-height:1.95;color:#0b2e22}'
           '.t-galfig figcaption .t-gline{display:block;margin-bottom:3px}'
           '.t-galfig figcaption .t-gline:first-child{font-weight:800}'
           '.t-galfig figcaption .t-gsrc{display:block;font-size:11px;color:#6b7a70;margin-top:6px}'
           '</style>')


CALC_CSS = ('<style>'
            '.t-calc{background:#fff;border:1.5px solid #dcd7c6;border-radius:16px;padding:14px;display:grid;gap:10px}'
            '.t-calc label{display:grid;gap:5px;font-size:12.5px;font-weight:800;color:#0b2e22}'
            '.t-calc label[hidden],.t-calc div[hidden]{display:none!important}'
            '.t-calc select,.t-calc input{width:100%;box-sizing:border-box;min-height:46px;border:1.5px solid #dcd7c6;'
            'border-radius:12px;padding:9px 11px;font-family:inherit;font-size:14px;color:#0b2e22;background:#fdfcf7}'
            '.t-calc-out{background:#f4f1e6;border:1px solid #e2ded0;border-radius:12px;padding:11px 12px;'
            'font-size:13.5px;line-height:1.95;color:#0b2e22}'
            '.t-calc-out .warn{color:#8a5a00;font-weight:800}'
            '.t-variant{display:flex;gap:8px;flex-wrap:wrap}'
            '.t-variant label{display:flex;align-items:center;gap:6px;background:#fdfcf7;border:1.5px solid #dcd7c6;'
            'border-radius:999px;padding:7px 12px;font-size:12.5px;font-weight:800;cursor:pointer}'
            '.t-variant input{width:auto;min-height:0}'
            '.t-comp{display:block;font-size:11px;color:#6b7a70;font-weight:700;margin-top:2px}'
            '</style>')

CALC_JS = ('<script>(function(){'
           'var sel=document.getElementById("tc-prod"),tank=document.getElementById("tc-tank"),'
           'area=document.getElementById("tc-area"),areaw=document.getElementById("tc-area-wrap"),'
           'fw=document.getElementById("tc-fw"),fww=document.getElementById("tc-fw-wrap"),'
           'varw=document.getElementById("tc-var-wrap"),out=document.getElementById("tc-out");'
           'if(!sel||!tank||!out) return;'
           'function num(x){var v=parseFloat(String(x||"").replace(/[\\u0660-\\u0669]/g,function(d){return "\\u0660\\u0661\\u0662\\u0663\\u0664\\u0665\\u0666\\u0667\\u0668\\u0669".indexOf(d);}).replace(",","."));return isFinite(v)?v:NaN;}'
           'function fmt(n){return (Math.round(n*100)/100).toString();}'
           'function rows(){var o=sel.options[sel.selectedIndex];if(!o) return [];try{return JSON.parse(o.getAttribute("data-rows")||"[]");}catch(e){return [];}}'
           'function pickVariant(rs){'
           'var kinds=[];rs.forEach(function(r){if(r.kind&&kinds.indexOf(r.kind)<0)kinds.push(r.kind);});'
           'if(varw){varw.innerHTML="";varw.hidden=kinds.length<2;}'
           'if(kinds.length<2){return rs[0];}'
           'var html="";kinds.forEach(function(k,i){html+="<label><input type=\\"radio\\" name=\\"tc-var\\" value=\\""+k+"\\""+(i===0?" checked":"")+">"+k+"</label>";});'
           'varw.innerHTML="<span style=\\"font-size:12.5px;font-weight:800;color:#0b2e22\\">المعدل فيه أكتر من حالة — اختار:</span><div class=\\"t-variant\\">"+html+"</div>";'
           'varw.querySelectorAll("input").forEach(function(r){r.addEventListener("change",calc);});'
           'return rs[0];'
           '}'
           'function chosen(rs){var r=document.querySelector("input[name=tc-var]:checked");if(!r) return rs[0];var k=r.value;'
           'for(var i=0;i<rs.length;i++){if(rs[i].kind===k) return rs[i];}return rs[0];}'
           'function calc(){'
           'var rs=rows();if(!rs.length){out.innerHTML="<span class=\\"warn\\">مفيش معدل مسجّل للمستحضر ده في البيانات.</span>";return;}'
           'pickVariant(rs);var r=chosen(rs);'
           'if(areaw) areaw.hidden=(r.basis!=="perFeddan");'
           'if(fww) fww.hidden=(r.basis!=="perFeddan");'
           'if(r.value==null||!r.basis){out.innerHTML="<span class=\\"warn\\">المعدل مش واضح في الجدول — راجع البطاقة.</span><br><span style=\\"font-size:12px\\">المكتوب: "+r.raw+"</span>";return;}'
           'var T=num(tank.value),A=num(area&&area.value),W=num(fw&&fw.value);'
           'var head="<b>"+r.trade+"</b><br>المعدل المسجّل: "+r.raw+"<br>";'
           'if(r.basis==="per100L"){'
           'if(!(T>0)){out.innerHTML=head+"اكتب لتر الماء في التانك.";return;}'
           'var amt=r.value*T/100;'
           'out.innerHTML=head+"الكمية للتانك: <b>"+fmt(amt)+" "+r.unit+"</b> في "+fmt(T)+" لتر ماء.";'
           '}else if(r.basis==="perL"){'
           'if(!(T>0)){out.innerHTML=head+"اكتب لتر الماء في التانك.";return;}'
           'var amt2=r.value*T;'
           'out.innerHTML=head+"الكمية للتانك: <b>"+fmt(amt2)+" "+r.unit+"</b> في "+fmt(T)+" لتر ماء.";'
           '}else if(r.basis==="perFeddan"||r.basis==="perArea"){'
           'var txt=head;'
           'if(A>0){var amt3=r.value*A;txt+="المساحة المدخلة "+fmt(A)+" فدان → الكمية: <b>"+fmt(amt3)+" "+r.unit+"</b>.";}'
           'else if(W>0){var fd=T/W;txt+="تانك "+fmt(T)+" لتر على أساس "+fmt(W)+" لتر ماء للفدان يغطي تقريبًا <b>"+fmt(fd)+" فدان</b>، وتحتاج <b>"+fmt(r.value*fd)+" "+r.unit+"</b> (تقديري — مساحة الرش مش مدخلة).";}'
           'else{txt+="المعدل مسجّل للمساحة ("+r.value+" "+r.unit+"). اكتب مساحة الرش بالفدان، أو لتر ماء الفدان، عشان تطلع الكمية — البيانات مفيهاش لتر ماء الفدان فمش بنخمّن.";}'
           'out.innerHTML=txt;'
           '}else{out.innerHTML=head+"<span class=\\"warn\\">المعدل مش واضح في الجدول — راجع البطاقة.</span>";}'
           '}'
           'sel.addEventListener("change",function(){tank.value=tank.value;calc();});'
           'tank.addEventListener("input",calc);if(area) area.addEventListener("input",calc);if(fw) fw.addEventListener("input",calc);'
           'calc();'
           '})();</script>')


def fold_sec(sec):
    """يحوّل القسم لـ<details> مقفول في الـHTML نفسه — مش معتمد على JS."""
    if not sec or 'class="t-sec"' not in sec:
        return sec
    m = re.search(r'<h2[^>]*>(.*?)</h2>', sec, re.S)
    if not m:
        return sec
    inner = m.group(1).strip()
    sec = (sec[:m.start()]
           + '<details class="t-fold"><summary>' + inner + '</summary><div class="t-fold-in">'
           + sec[m.end():])
    tail = '</div></section>'
    idx = sec.rfind(tail)
    if idx > -1:
        sec = sec[:idx] + '</div></details></div></section>' + sec[idx + len(tail):]
    return sec


def build(key):
    cc = CONTENT.get(key) or {}
    ents = cc.get('entries') or []
    name = cc.get('name_ar') or next((c['name'] for c in CROPS if c['key'] == key), key)
    def _ncrop(x):
        x = str(x or '')
        for a, b in (('ى','ي'),('أ','ا'),('إ','ا'),('آ','ا'),('ة','ه'),('ـ','')):
            x = x.replace(a, b)
        return re.sub(r'\s+', ' ', x).strip()
    _names = {_ncrop(name)}
    if ' و' in name:
        _h, _t = name.split(' و', 1)
        _names.add(_ncrop(_h)); _names.add(_ncrop(_t if _t.startswith('ال') else 'ال' + _t))
    lib = [r for r in LIBALL if isinstance(r, dict) and _ncrop(r.get('crop')) in _names]
    color = COLORS.get(key, '#2f6d3a')
    dark = shade(color, .45)
    hero = 'images/heroes/%s.jpg' % key
    if not os.path.exists(hero):
        hero = next((clean_img(e['img']) for e in ents if ok_img(clean_img(e.get('img')))), '')

    kinds = {}
    for e in ents:
        kinds[e.get('kind') or 'غير محدد'] = kinds.get(e.get('kind') or 'غير محدد', 0) + 1
    pests = []
    for r in lib:
        if r['pest'] not in pests:
            pests.append(r['pest'])
    by_pest = {p: [r for r in lib if r['pest'] == p] for p in pests}
    phis = [r['phi'] for r in lib if isinstance(r.get('phi'), int)]
    ents = clean_entries(ents)

    def _renderable(e):
        _i = clean_img(e.get('img'))
        if not ok_img(_i):
            for _a in ('img2', 'img3', 'img4', 'img5', 'img6', 'img7', 'img8'):
                _c = clean_img(e.get(_a))
                if ok_img(_c):
                    _i = _c
                    break
        if not ok_img(_i):
            for _g in (e.get('imgs') or []):
                _c = clean_img(_g.get('src') if isinstance(_g, dict) else _g)
                if ok_img(_c):
                    _i = _c
                    break
        return ok_img(_i) and bool(e.get('control') or e.get('control_extra'))

    ents = [e for e in ents if ('%s|%s' % (key, (e.get('id') or '').strip())) not in HIDDEN_XC]
    ents = [e for e in ents if _renderable(e)]
    sym = list(ents)
    sym.sort(key=lambda e: (0 if (clean_img(e.get('img')) and os.path.exists(clean_img(e['img']))) else 1,
                            0 if e.get('symptoms') else 1,
                            -(len(e.get('symptoms') or ''))))
    kcount = {}
    for _e in sym:
        _k = canon_kind(_e.get('kind'))
        kcount[_k] = kcount.get(_k, 0) + 1
    kbar_items = [('', 'الكل', len(sym))] + [(k, k, n) for k, n in sorted(kcount.items(), key=lambda x: (-x[1], x[0]))]
    kbar = ''.join('<button type="button" class="t-kf%s" data-k="%s">%s <b>%d</b></button>' % (
        ' on' if k == '' else '', esc(k), esc(lbl), n) for i, (k, lbl, n) in enumerate(kbar_items))
    kbar_extra = ('<style>.t-kbar{display:flex;flex-wrap:wrap;gap:6px;margin:0 0 10px}'
             '.t-kf{border:1.5px solid #dcd7c6;background:#fff;color:#0b2e22;font-family:inherit;font-size:12.5px;'
             'font-weight:800;border-radius:999px;padding:7px 12px;cursor:pointer}'
             '.t-kf.on{background:#0b2e22;color:#f4e4b6;border-color:#0b2e22}'
             '.t-kf b{font-weight:900;opacity:.7;font-size:11px}'
             '.t-card[hidden]{display:none!important}'
             '.t-imgsrc{display:block;font-size:10.5px;color:#6b7a70;line-height:1.5;padding:5px 9px 0;text-align:center;font-weight:700}'
             '.t-act{display:block;margin-top:6px;font-size:11.5px;font-weight:800;color:#0b2e22;background:#eef3ea;border-radius:8px;padding:5px 8px;line-height:1.6}'
             '.t-treat{display:block;margin-top:6px;font-size:11.5px;color:#33463b;background:#f7f4ec;border:1px solid #e6e0cf;border-radius:8px;padding:5px 8px;line-height:1.6}'
             '.t-card img{object-fit:contain!important;background:#f4f1e6;width:auto!important;height:auto!important;max-width:100%;max-height:360px;margin:0 auto;display:block}'
             '.t-gal img{height:auto;max-height:92px;width:auto;max-width:100%;object-fit:contain;margin:0 auto}'
             '.t-gal{display:grid;grid-template-columns:1fr 1fr;gap:6px;margin:8px 0 0}'
             '.t-gal figure{margin:0;background:#f7f3e8;border:1px solid #e6e0cf;border-radius:10px;overflow:hidden}'
             '.t-gal img{width:100%;height:92px;object-fit:cover;display:block}'
             '.t-gal figcaption{font-size:10.5px;color:#6b7a70;padding:4px 6px;line-height:1.5}</style>'
             '<script>(function(){var bar=document.getElementById("t-kbar");if(!bar)return;'
             'bar.addEventListener("click",function(e){var b=e.target.closest(".t-kf");if(!b)return;'
             '[].forEach.call(bar.querySelectorAll(".t-kf"),function(x){x.classList.toggle("on",x===b)});'
             'var k=b.getAttribute("data-k")||"";'
             '[].forEach.call(document.querySelectorAll("#t-cards .t-card"),function(c){'
             'c.hidden=!!k && (c.getAttribute("data-k")||"")!==k;});'
             'var h=document.getElementById("t-khint"); if(h) h.hidden=true;});})();</script>')
    main = [e for e in ents if e.get('timing') and canon_kind(e.get('kind')) in ('فيروس', 'مرض بكتيري', 'مرض فطري')]

    OLD_DIS, OLD_PDFS = old_assets(key)
    by_text = {t: u for u, t in OLD_DIS if t}
    sym_cards = []
    used_dis = set()
    for e in sym:
        img = clean_img(e.get('img'))
        if not ok_img(img):
            for _alt in ('img2', 'img3', 'img4', 'img5', 'img6', 'img7', 'img8'):
                _c = clean_img(e.get(_alt))
                if ok_img(_c):
                    img = _c
                    break
        if not ok_img(img):
            for _g in (e.get('imgs') or []):
                _c = clean_img(_g.get('src') if isinstance(_g, dict) else _g)
                if ok_img(_c):
                    img = _c
                    break
        has_img = ok_img(img)
        link = _DREV.get((key, e['id'])) or ('disease-%s-%s.html' % (key, e['id'].replace('_', '-')))
        if not os.path.exists(link) and e['name_ar'] in by_text:
            link = by_text[e['name_ar']]
        if not os.path.exists(link):
            link = 'crop.html?c=%s&d=%s' % (key, e['id'])
        if link.startswith('disease-'):
            used_dis.add(link)
        kd = canon_kind(e.get('kind'))
        gal = []
        for _g in (e.get('imgs') or []):
            if not isinstance(_g, dict):
                continue
            _src = clean_img(_g.get('src'))
            if not _src or not os.path.exists(_src):
                continue
            _cap = (str(_g.get('source') or '').strip())
            if _g.get('page'):
                _cap = (_cap + ' — ص ' + str(_g.get('page'))).strip(' —')
            gal.append((_src, _cap, str(_g.get('caption') or '').strip()))
        gal_html = ''
        if gal:
            gal_html = ('<div class="t-gal">' + ''.join(
                '<figure><img src="%s" alt="%s" loading="lazy" decoding="async"><figcaption>%s</figcaption></figure>' % (
                    esc(g[0]), esc(g[2] or e['name_ar']), esc(g[1] or 'المصدر غير مذكور'))
                for g in gal[:4]) + '</div>')
        _isrc = str(e.get('img_source') or '').strip()
        _ipage = e.get('img_page')
        _iline = ''
        if _isrc or _ipage:
            _iline = '<span class="t-imgsrc">%s</span>' % esc(
                (_isrc + ((' — ص ' + str(_ipage)) if _ipage else '')) if _isrc else ('ص ' + str(_ipage)))
        _acts = []
        for _p in (e.get('products') or []):
            if not isinstance(_p, dict):
                continue
            _a = str(_p.get('active_ar') or _p.get('active') or '').strip()
            if _a and _a not in _acts:
                _acts.append(_a)
        _ctl = e.get('control') if isinstance(e.get('control'), dict) else {}
        _tparts = [str(_ctl.get(k) or '').strip() for k in ('cultural', 'biological')]
        if not any(_tparts):
            _ce = e.get('control_extra') or []
            if isinstance(_ce, list):
                _tparts = [str(_ce[0]).strip()] if _ce else []
            elif _ce:
                _tparts = [str(_ce).strip()]
        _ttext = re.sub(r'\s+', ' ', ' '.join([x for x in _tparts if x]))
        if len(_ttext) > 170:
            _ttext = _ttext[:170].rstrip() + '…'
        _tline = ('<span style="display:block;margin-top:6px;font-size:11.5px;color:#33463b;background:#f7f4ec;border:1px solid #e6e0cf;border-radius:8px;padding:5px 8px;line-height:1.6">العلاج: %s</span>' % esc(_ttext)) if _ttext else ''
        _aline = eff_html(e, _acts)
        if not has_img:
            continue
        if not (e.get('control') or e.get('control_extra')):
            continue
        sym_cards.append('<a class="t-card" data-k="%s" href="%s">%s%s<div class="t-cbody">%s<b>%s</b><p>%s</p>%s%s%s</div></a>' % (
            esc(kd), link,
            (img_tag(img, e['name_ar'])) if has_img else '<div class="t-noimg"><i>من غير صورة</i><span>%s</span></div>' % esc(e['name_ar']),
            _iline,
            ('' if kd in ('', 'غير محدد') else '<span class="t-kind">%s</span>' % esc(kd)), esc(e['name_ar']), esc(short(e.get('symptoms'), 110)), _tline, _aline, gal_html))

    cycle_cards = []
    for e in main[:3]:
        c = e.get('control') or {}
        cult = c.get('cultural') if isinstance(c, dict) else ''
        cycle_cards.append('<article class="t-cycle"><b>%s</b><ol>'
                           '<li><span>إمتى بيظهر</span><p>%s</p></li>'
                           '<li><span>الأعراض اللي تشوفها</span><p>%s</p></li>'
                           '<li><span>الوقائي في البيانات</span><p>%s</p></li></ol></article>' % (
                               esc(e['name_ar']), esc(short(e.get('timing'), 190)),
                               esc(short(e.get('symptoms'), 190)), esc(short(cult, 190))))

    prog = []
    for p in pests:
        rows = by_pest[p]
        trs = ''.join('<tr><td data-l="المستحضر"><b>%s</b>%s</td><td data-l="المادة الفعالة">%s</td>'
                      '<td data-l="المعدل">%s</td><td data-l="فترة الأمان">%s</td><td data-l="صفحة">%s</td></tr>' % (
                          esc(r.get('trade')), ('<span class="t-comp">%s</span>' % esc(r.get('company'))) if r.get('company') else '', esc(r.get('active')), esc(r.get('rate')),
                          esc(r.get('phi') if r.get('phi') is not None else '—'), esc(r.get('book_page'))) for r in rows[:14])
        more = ''
        if len(rows) > 14:
            more = '<p class="t-more">و%s مستحضر تاني على نفس الآفة في <a href="products.html">دليل المستحضرات</a>.</p>' % (len(rows) - 14)
        prog.append('<details class="t-pest"><summary><span>%s</span><i>%d مستحضر</i></summary>'
                    '<div class="t-tablewrap"><table class="t-table"><thead><tr><th>المستحضر</th><th>المادة الفعالة</th><th>المعدل</th><th>فترة الأمان</th><th>صفحة</th></tr></thead><tbody>%s</tbody></table></div>%s</details>' % (
                        esc(p), len(rows), trs, more))

    def chip_label(u, t):
        if os.path.exists(u):
            s2 = io.open(u, encoding='utf-8', errors='ignore').read(6000)
            m = re.search(r'<title>(.*?)</title>', s2, re.S)
            if m:
                lab = m.group(1).split('|')[0].strip()
                if lab and not is_junk_name(lab):
                    return lab
        t = re.sub(r'\s+', ' ', (t or '')).strip()
        if not t or is_junk_name(t) or len(t) > 60:
            return ''
        return t

    extra = [(u, chip_label(u, t)) for u, t in OLD_DIS if u not in used_dis]
    extra = [(u, t) for u, t in extra if t]
    extra_dis = ('  <div class="t-pdfs" style="margin-top:12px">%s</div>' % ''.join(
        '<a href="%s">%s</a>' % (u, esc(t)) for u, t in extra[:14])) if extra else ''
    NUM = '١٢٣٤٥٦٧'
    mist = MISTAKES_BY_CROP.get(key) or MIST.get(key) or old_mistakes(key)
    order = []
    if sym_cards or extra_dis: order.append('sym')
    if cycle_cards: order.append('cycle')
    order.append('prog')
    if mist: order.append('mist')
    order.append('check')
    N = {k: NUM[i] for i, k in enumerate(order)}

    sec_sym = nav_sym = ''
    if not sym_cards and extra_dis:
        sec_sym = ('<section class="t-sec" id="symptoms"><a id="diseases"></a><div class="w">\n'
                   '  <h2><span class="num">%s</span> صفحات الأمراض</h2>\n'
                   '  <p class="lead">صفحات الأمراض المصوّرة على الموقع للمحصول.</p>\n'
                   '%s\n</div></section>' % (N['sym'], extra_dis))
        nav_sym = '<a href="#symptoms">%s · الأمراض</a>' % N['sym']
    if sym_cards:
        sec_sym = ('<section class="t-sec" id="symptoms"><a id="diseases"></a><div class="w">\n'
                   '  <h2><span class="num">%s</span> اعرف المشكلة من العَرَض</h2>\n'
                   '  <p class="lead">%s مدخل على المحصول ده. اختار النوع من الأزرار فوق عشان تشوف الكروت.</p>\n'
                   '  <div class="t-kbar" id="t-kbar">%s</div>%s\n'
                   '  <p class="catf-hint" id="t-khint" style="margin:0 0 12px;color:#6b7a70;font-size:13px;font-weight:700;text-align:center">اختار نوع من الأزرار فوق، وبعدها دوس على أي كارت تفتح التفاصيل والمستحضرات.</p>\n'
                   '  <div class="t-scroll" id="t-cards">%s</div>\n%s\n</div></section>' % (N['sym'], str(len(sym_cards)), kbar, kbar_extra, ''.join(sym_cards), extra_dis))
        nav_sym = '<a href="#symptoms">%s · الأعراض</a>' % N['sym']
    # ---- قسم منفصل: مداخل المحصول اللي ملهاش صورة (أو صورتها أقل من 700) ----
    _noimg = []
    for e in (cc.get('entries') or []):
        if not isinstance(e, dict) or not (e.get('name_ar') or '').strip():
            continue
        _k = '%s|%s' % (key, (e.get('id') or '').strip())
        _ok = any(ok_img(clean_img(c)) for c in [e.get('img')] + [e.get('img%d' % i) for i in range(2, 9)])
        if not _ok:
            _ok = any(ok_img(clean_img(g.get('src') if isinstance(g, dict) else g)) for g in (e.get('imgs') or []))
        if _ok and _k not in HIDDEN_XC:
            continue
        _noimg.append(e)
    if False and _noimg:
        _rows = []
        for e in _noimg:
            _ctl = e.get('control') if isinstance(e.get('control'), dict) else {}
            _tb = [str(_ctl(k) or '').strip() if callable(_ctl) else str(_ctl.get(k) or '').strip() for k in ('cultural', 'biological')]
            _t = re.sub(r'\s+', ' ', ' '.join([x for x in _tb if x]))[:420]
            _ef = efficacy_of(e)
            _ac = ''
            if _ef:
                _bits = []
                for a in _ef['actives'][:12]:
                    nm = (a['ar'] + ((' (%s)' % a['a']) if a['a'] else '')) if a['ar'] else a['a']
                    rt = active_rate(a)
                    line = (nm + (' — ' + rt if rt else '')) if nm else rt
                    if line:
                        _bits.append('<span style="display:block;padding:1px 0">• %s</span>' % esc(line))
                if _bits:
                    _ac = ('<div style="margin-top:6px;font-size:11.5px;background:#eef3ea;border-radius:8px;padding:6px 9px">'
                           '<b style="display:block;margin-bottom:3px">%s</b>%s</div>' % (esc(_ef['title']), ''.join(_bits)))
                elif str(_ef.get('text') or '').strip():
                    _ac = ('<div style="margin-top:6px;font-size:11.5px;background:#eef3ea;border-radius:8px;padding:6px 9px">'
                           '<b style="display:block;margin-bottom:3px">%s</b>%s</div>' % (
                               esc(_ef['title']), esc(str(_ef['text']).strip()[:600])))
            _nt = ''
            if _ef and str(_ef.get('note') or '').strip():
                _nt = ('<p style="margin:6px 0 0;font-size:11px;color:#4d3d36">%s</p>' % esc(str(_ef['note']).strip()))
            _pn = ''
            if str(e.get('products_note') or '').strip():
                _pn = ('<p style="margin:6px 0 0;font-size:11.5px;background:#f7f4ec;border:1px solid #e6e0cf;'
                       'border-radius:8px;padding:6px 9px">%s</p>' % esc(str(e['products_note']).strip()))
            _pd = ''
            _pb = []
            for x in (e.get('product_names') or []):
                if not isinstance(x, dict):
                    continue
                _bits = []
                if str(x.get('product') or '').strip():
                    _bits.append(str(x.get('product')).strip())
                if str(x.get('active_ar') or x.get('active') or '').strip():
                    _bits.append(str(x.get('active_ar') or x.get('active')).strip())
                _r = str(x.get('rate') or '').strip()
                _u = str(x.get('unit') or '').strip()
                if _r:
                    _bits.append((_r + ((' ' + _u) if _u and _u not in _r else '')).strip())
                _ph = x.get('phi')
                if _ph not in (None, '', 0, '0'):
                    _bits.append('فترة أمان %s أيام' % _ph)
                if _bits:
                    _pb.append('<span style="display:block;padding:1px 0">• %s</span>' % esc(' — '.join(_bits)))
            if _pb:
                _pd = ('<div style="margin-top:6px;font-size:11.5px;background:#f7f4ec;border:1px solid #e6e0cf;'
                       'border-radius:8px;padding:6px 9px"><b style="display:block;margin-bottom:3px">مستحضرات مسجّلة</b>%s</div>'
                       % ''.join(_pb[:12]))
            _sy = re.sub(r'\s+', ' ', str(e.get('symptoms') or '')).strip()
            _rows.append('<details class="t-fold"><summary><span style="flex:1">%s</span>'
                         '<span class="num" style="background:#fbe9d6;color:#8a4b1e">من غير صورة</span></summary>'
                         '<div class="t-fold-in">%s%s%s</div></details>' % (
                             esc(e.get('name_ar') or ''),
                             ('<p style="margin:0 0 6px"><b>الأعراض:</b> %s</p>' % esc(_sy[:600])) if _sy else '',
                             ('<p style="margin:0 0 6px;background:#f7f4ec;border:1px solid #e6e0cf;border-radius:8px;padding:6px 9px"><b>العلاج الزراعي والحيوي:</b> %s</p>' % esc(_t)) if _t else '',
                             _ac + _nt + _pn + _pd))
        sec_sym += ('<div class="w" style="margin-top:14px">'
                    '<details class="t-fold" id="noimg"><summary><span style="flex:1">أمراض من غير صورة</span>'
                    '<span class="num" style="background:#8a4b1e;color:#fff">%d</span></summary>'
                    '<div class="t-fold-in"><p style="margin:0 0 10px;font-size:12.5px;color:#6b7a70">'
                    'المداخل دي بياناتها كاملة على الموقع لكن ملهاش صورة على نفس المحصول لحد الآن، فمش ظاهرة في الكروت المصوّرة.</p>%s</div>'
                    '</details></div>' % (len(_noimg), ''.join(_rows)))

    sec_cycle = nav_cycle = ''
    if cycle_cards:
        sec_cycle = ('<section class="t-sec" id="cycle"><div class="w">\n'
                     '  <h2><span class="num">%s</span> دورة الإصابة — من نص البيانات</h2>\n'
                     '  <p class="lead">تلات خطوات لكل مرض: إمتى بيظهر، الأعراض، والوقائي المكتوب في البيانات. مفيش جملة مضافة من عندنا.</p>\n'
                     '  %s\n</div></section>' % (N['cycle'], ''.join(cycle_cards)))
        nav_cycle = '<a href="#cycle">%s · دورة الإصابة</a>' % N['cycle']
    if prog:
        sec_prog = ('<section class="t-sec" id="program"><a id="spray"></a><div class="w">\n'
                    '  <h2><span class="num">%s</span> برنامج الرش — %d مستحضر مسجّل</h2>\n'
                    '  <p class="lead">مجمّع بالآفة. كل سطر منقول من توصيات لجنة المبيدات كما هي في المكتبة، ورقم الصفحة جنبه. راجع ملصق العبوة قبل الاستخدام.</p>\n'
                    '  %s\n</div></section>' % (N['prog'], len(lib), ''.join(prog)))
    else:
        sec_prog = ('<section class="t-sec" id="program"><div class="w">\n'
                    '  <h2><span class="num">%s</span> برنامج الرش</h2>\n'
                    '  <p class="lead">مفيش مستحضر مسجّل على %s في بيانات المكتبة لحد دلوقتي. راجع <a href="products.html">دليل المستحضرات</a> وملصق العبوة قبل أي رش.</p>\n'
                    '</div></section>' % (N['prog'], esc(name)))
    nav_prog = '<a href="#program">%s · برنامج الرش</a>' % N['prog']

    if mist:
        mistakes_block = ('<section class="t-sec" id="mistakes"><div class="w">\n'
                          '  <h2><span class="num">%s</span> أخطاء بتتكرر وبتكلف الموسم</h2>\n'
                          '  <p class="lead">من دليل المحصول على الموقع.</p>\n'
                          '  <ul class="t-mistakes">%s</ul>\n</div></section>\n'
                          % (N['mist'], ''.join('<li><b>%s</b><span>%s</span></li>' % (esc(a), esc(b)) for a, b in mist)))
        nav_mistakes = '<a href="#mistakes">%s · أخطاء متكررة</a>' % N['mist']
        num_check = N['check']
        title_tail = '— اعرف المرض، برنامج الرش، والأخطاء اللي بتكلف الموسم'
    else:
        mistakes_block, nav_mistakes, num_check = '', '', N['check']
        title_tail = '— اعرف المرض وبرنامج الرش'

    CHECK = [("هل التشخيص صح؟", "ابدأ من العَرَض والصورة قبل اسم المستحضر.", "diseases-index.html"),
             ("هل المستحضر مسجّل على %s؟" % name, "كل مستحضر في الدليل له محصوله ومعدله.", "products.html"),
             ("فترة الأمان كام يوم؟", "احسب آخر يوم رش قبل الحصاد.", "phi.html"),
             ("الخلط صح؟", "قواعد الخلط قبل ما تحط حاجة في التنك.", "mix.html")]
    checks = ''.join('<a class="t-check" href="%s"><b>%s</b><span>%s</span></a>' % (esc(u), esc(q), esc(d)) for q, d, u in CHECK)


    pdfs = [(u, t) for u, t in OLD_PDFS if os.path.exists(u)]
    for f in ([] if pdfs else sorted(os.listdir('pdf'))):
        if not f.endswith('.pdf') or key not in f or os.path.getsize('pdf/' + f) < 2000:
            continue
        title = None
        for pat, tmpl in PDF_TITLES:
            if pat in f:
                title = tmpl % name if '%s' in tmpl else tmpl
                break
        if title:
            pdfs.append(('pdf/' + f, title))
    seen_t, uniq = set(), []
    for u, t in pdfs:
        if t in seen_t:
            continue
        seen_t.add(t); uniq.append((u, t))
    pdfs = uniq
    pdfs_html = ''.join('<a href="%s" target="_blank" rel="noopener">%s</a>' % (u, t) for u, t in pdfs[:8])

    kinds = {}
    for _e in ents:
        _k = canon_kind(_e.get('kind'))
        kinds[_k] = kinds.get(_k, 0) + 1
    DIS_KINDS = ('مرض فطري', 'مرض بكتيري', 'فيروس', 'نيماتودا', 'فيتوبلازما')
    PEST_KINDS = ('حشرة', 'أكاروس')
    stat_d = sum(v for k, v in kinds.items() if k in DIS_KINDS)
    stat_p = sum(v for k, v in kinds.items() if k in PEST_KINDS)

    _dm = DMAP.get(key) or {}
    _byname = {x.get('id'): x.get('name_ar') for x in ents}
    dis_pages_html = ''.join(
        '<a href="disease-%s-%s.html">%s</a>' % (key, n, esc(_byname.get(_dm[n]) or ('صفحة %s' % n)))
        for n in sorted(_dm, key=lambda z: int(z))) if _dm else ''
    sec_check = ('<section class="t-sec" id="check"><div class="w">\n'
                 '  <h2><span class="num">%s</span> قبل ما ترش — أربع أسئلة</h2>\n'
                 '  <p class="lead">الترتيب ده بيوفر فلوس ورشات.</p>\n'
                 '  <div class="t-checks">%s</div>\n'
                 '  <h3 class="t-pdfs-h">أدلة %s PDF</h3>\n'
                 '  <div class="t-pdfs">%s</div>\n'
                 '  <h3 class="t-pdfs-h">صفحات الأمراض التفصيلية</h3>\n'
                 '  <div class="t-pdfs">%s</div>\n'
                 '  <div class="t-sign"><div><b>م. كريم ربيع</b><span>مهندس مكافحة آفات — اجرو تيك جروب</span></div><div class="mark">%s</div></div>\n'
                 '  <p class="t-src">\n'
                 '    المصادر: توصيات لجنة مبيدات الآفات الزراعية — وزارة الزراعة واستصلاح الأراضي، إصدار ٢٠٢٥ (صفحات %s في بيانات الموقع)، وبيانات صفحات الأمراض في الموقع.\n'
                 '    الأرقام والمعدلات منقولة كما هي؛ اللي مش موجود في البيانات مكتوب «—» ومش بنحسبه بالنيابة.\n'
                 '  </p>\n</div></section>' % (
                     num_check, checks, esc(name), pdfs_html, dis_pages_html, esc(name.split()[0] if name.split() else name),
                     '، '.join(str(p) for p in sorted({r.get('book_page') for r in lib if r.get('book_page')}))))

    page = template()
    sec_defic = DEFB.crop_section(key) if DEFB else ''
    _dzname = dz_label_for(cc.get('name_ar') or name)
    # بلوك «أمراض المحصول من المراجع» بيظهر بس للمحاصيل اللي ليها لوحات فعلًا في data/dz.json
    sec_dz = ''
    if _dzname:
        sec_dz = ('<div class="w" style="margin-top:14px"><section class="dz-block" style="background:#fff;border:1.5px solid #e6e0cf;border-radius:18px;padding:14px 16px">'
                  '<h2 style="margin:0 0 6px;font-size:17px">أمراض المحصول من المراجع</h2>'
                  '<p style="margin:0 0 10px;font-size:13px;color:#6b7a70">لوحات مصورة من كتب المراجع لهذا المحصول.</p>'
                  '<a class="dl" style="display:inline-block;background:#0b2e22;color:#f4e4b6;text-decoration:none;border-radius:14px;padding:10px 16px;font-weight:900" href="diseases.html?crop=%s">شوف اللوحات</a></section></div>' % __import__('urllib.parse',fromlist=['quote']).quote(_dzname))
    VALS = dict(crop=name, cropshort=name.split()[0] if name.split() else name, hero=hero,
                color=color, dark=dark, rgb=hex2rgb(color), rgbd=hex2rgb(dark), key=key,
                n_ent=len(ents), n_lib=len(lib), stat_d=stat_d, stat_p=stat_p,
                phi_min=min(phis) if phis else '—', phi_max=max(phis) if phis else '—',
                sym_cards=''.join(sym_cards), cycle_cards=''.join(cycle_cards), prog=''.join(prog),
                mistakes_block=fold_sec(mistakes_block), nav_mistakes=nav_mistakes, num_check=num_check,
                sec_sym=fold_sec(sec_sym), sec_cycle=fold_sec(sec_cycle), sec_prog=fold_sec(sec_prog),
                sec_check=fold_sec(sec_check),
                sec_defic=sec_defic,
                sec_dz=sec_dz,
                nav_sym=nav_sym, nav_cycle=nav_cycle, nav_prog=nav_prog,
                title_tail=title_tail,
                checks=checks, pdfs=pdfs_html,
                pages='، '.join(str(p) for p in sorted({r.get('book_page') for r in lib if r.get('book_page')})),
                canonical='https://karim-rabie-4172.github.io/agrotech-diagnose/crop-%s.html' % key)
    for k, v in VALS.items():
        page = page.replace('@@%s@@' % k, str(v))
    rows = [r for r in RATES if isinstance(r, dict) and r.get('crop') == name and r.get('trade')]
    groups = []
    gmap = {}
    for r in rows:
        raw = str(r.get('rate_raw') or '')
        kind = ''
        if '(صوب)' in raw or 'صوب' in raw:
            kind = 'صوب'
        elif '(مكشوف)' in raw or 'مكشوف' in raw:
            kind = 'مكشوف'
        gkey = (r.get('trade'), r.get('active'))
        if gkey not in gmap:
            gmap[gkey] = {'trade': r.get('trade'), 'active': r.get('active'), 'rows': []}
            groups.append(gmap[gkey])
        gmap[gkey]['rows'].append({'trade': r.get('trade'), 'raw': raw, 'value': r.get('value'), 'unit': r.get('unit'),
                                  'basis': r.get('basis') or '', 'kind': kind, 'phi': r.get('phi')})
    gal_items, _seen_src = [], set()
    # 1) Karim's own field photos (crop-content gallery) come first
    for _g in (cc.get('gallery') or []):
        if not isinstance(_g, dict):
            continue
        _src = clean_img(_g.get('src'))
        if not _src or _src in _seen_src or not os.path.exists(_src):
            continue
        _lines = [re.sub(r'\s+', ' ', _l).strip() for _l in str(_g.get('caption') or '').split('\n')]
        _lines = [x for x in _lines if x]
        if not _lines:
            continue
        _seen_src.add(_src)
        _srcname = str(_g.get('source') or '').strip()
        _page = _g.get('page')
        _meta = (_srcname + ((' — ص ' + str(_page)) if _page else '')) if _srcname else (('ص ' + str(_page)) if _page else '')
        gal_items.append((_src, _lines[0], _meta))
    # 2) reference photos from the image library, only photos whose own crop is this crop
    _seen_n = set()
    for _g in GAL_LIB:
        if len(gal_items) >= 6:
            break
        if not isinstance(_g, dict):
            continue
        _cs = _g.get('crops') or []
        if not _cs or _cs[0] != name:
            continue
        _n = re.sub(r'\s+', ' ', str(_g.get('name') or '')).strip()
        _img = clean_img(_g.get('img'))
        if not _n or not _img or _n in _seen_n or _img in _seen_src or not os.path.exists(_img):
            continue
        _seen_n.add(_n)
        _seen_src.add(_img)
        _type = str(_g.get('type') or '').strip()
        _file = str(_g.get('file') or '').strip()
        _page = _g.get('page')
        _credit = str(_g.get('credit') or '').strip()
        _bits = []
        if _file:
            _bits.append(_file + ((' — ص ' + str(_page)) if _page else ''))
        elif _page:
            _bits.append('ص ' + str(_page))
        if _credit:
            _bits.append(_credit)
        gal_items.append((_img, _n + ((' — ' + _type) if _type else ''), ' · '.join(_bits)))
    gal_items = gal_items[:6]
    if gal_items:
        gal_html = ''.join(
            '<figure class="t-galfig"><a class="t-galzoom" href="%s" target="_blank" rel="noopener"><img src="%s" alt="%s" loading="lazy" decoding="async"></a>'
            '<figcaption>%s%s</figcaption></figure>' % (
                esc(g[0]), esc(g[0]), esc(g[1][:80] or 'صورة من الحقل'),
                ''.join('<span class="t-gline">%s</span>' % esc(_l) for _l in g[1].split('\n') if _l.strip()),
                ('<span class="t-gsrc">%s</span>' % esc(g[2])) if g[2] else '')
            for g in gal_items)
        gal_sec = ('<section class="t-sec" id="gallery"><div class="w">\n'
                   '  <h2><span class="num">%s</span> صور من الحقل</h2>\n'
                   '  <p class="lead">%s من الحقل. المصدر ورقم الصفحة مكتوبين تحت الصورة اللي ليهم مصدر.</p>\n'
                   '  <div class="t-galgrid">%s</div>\n'
                   '</div></section>') % ('٧', ('صورة واحدة' if len(gal_items)==1 else ('صورتين' if len(gal_items)==2 else ('%d صور' % len(gal_items) if len(gal_items)<=10 else '%d صورة' % len(gal_items)))), gal_html)
        gal_sec = fold_sec(gal_sec)
        page = page.replace('</body>', GAL_CSS + '\n</body>', 1)
        idx2 = page.find('</section>', page.find('id="symptoms"'))
        if idx2 > -1:
            page = page[:idx2 + len('</section>')] + '\n' + gal_sec + page[idx2 + len('</section>'):]
    if groups:
        opts = ''.join('<option value="%d" data-rows="%s">%s — %s</option>' % (
            i, esc(json.dumps(g['rows'], ensure_ascii=False)), esc(g['trade']), esc(g['active']))
            for i, g in enumerate(groups))
        calc_sec = ('<section class="t-sec" id="calc"><div class="w">\n'
                    '  <h2><span class="num">%s</span> حاسبة محلول الرش</h2>\n'
                    '  <p class="lead">اختار المستحضر، اكتب لتر الماء في التانك، والحاسبة تحسب الكمية من المعدل المسجّل في البيانات. مفيش أرقام من عندنا.</p>\n'
                    '  <div class="t-calc">\n'
                    '    <label>المستحضر<select id="tc-prod">%s</select></label>\n'
                    '    <label>لتر الماء في التانك<input id="tc-tank" type="number" min="0" step="any" inputmode="decimal" placeholder="مثال: 100"></label>\n'
                    '    <div id="tc-var-wrap" hidden></div>\n'
                    '    <label id="tc-area-wrap" hidden>مساحة الرش بالفدان (لو المعدل للمساحة)<input id="tc-area" type="number" min="0" step="any" inputmode="decimal" placeholder="مثال: 1"></label>\n'
                    '    <label id="tc-fw-wrap" hidden>لتر ماء الفدان (لو تعرفه — للتغطية التقديرية)<input id="tc-fw" type="number" min="0" step="any" inputmode="decimal" placeholder="مثال: 200"></label>\n'
                    '    <div class="t-calc-out" id="tc-out">اختار مستحضر واكتب لتر الماء.</div>\n'
                    '  </div>\n'
                    '</div></section>') % ('٦', opts)
        calc_sec = fold_sec(calc_sec)
        page = page.replace('</body>', CALC_CSS + CALC_JS + FOLD_CSS + FOLD_JS + '\n</body>', 1)
        idx = page.find('</section>', page.find('id="program"'))
        if idx > -1:
            page = page[:idx + len('</section>')] + '\n' + calc_sec + page[idx + len('</section>'):]
    else:
        page = page.replace('</body>', FOLD_CSS + FOLD_JS + '\n</body>', 1)
    nav_new = ('<div class="t-menu-grid">'
               '<a href="#symptoms">١ · الأعراض</a>'
               '<a href="#gallery">٢ · صور من الحقل</a>'
               '<a href="#cycle">٣ · دورة الإصابة</a>'
               '<a href="#program">٤ · برنامج الرش</a>'
               '<a href="#calc">٥ · حاسبة الرش</a>'
               '<a href="#mistakes">٦ · أخطاء متكررة</a>'
               '<a href="#check">٧ · قبل ما ترش</a>'
               '</div>')
    page = re.sub(r'<div class="t-menu-grid">.*?</div>', nav_new, page, count=1, flags=re.S)

    def _renum(mm):
        _renum.i += 1
        ar = ''.join('٠١٢٣٤٥٦٧٨٩'[int(d)] for d in str(_renum.i))
        return '<summary><span class="num">%s</span>' % ar
    _renum.i = 0
    page = re.sub(r'<summary><span class="num">[^<]*</span>', _renum, page)
    _single = '<link rel="icon" href="/agrotech-diagnose/favicon-2026.ico?v=570" sizes="any">'
    if _single in page:
        _full = ('<link rel="manifest" href="/agrotech-diagnose/manifest.json?v=570">'
                 '<link rel="icon" href="/agrotech-diagnose/favicon-2026.ico?v=570" sizes="any">'
                 '<link rel="icon" type="image/png" sizes="32x32" href="/agrotech-diagnose/icons/agrotech-32-2026.png?v=570">'
                 '<link rel="icon" type="image/svg+xml" href="/agrotech-diagnose/icons/agrotech-icon-2026.svg?v=570">'
                 '<link rel="apple-touch-icon" sizes="180x180" href="/agrotech-diagnose/icons/agrotech-180-2026.png?v=570">')
        page = page.replace(_single, _full, 1)
    if 'ag-srch' not in page and '</header>' in page:
        page = page.replace('</header>', '<form class="ag-srch" action="search.html" method="get" role="search" style="margin:10px 0 0;display:flex;gap:6px;width:100%"><input name="q" type="search" placeholder="ابحث: مرض، عرض، حشرة، محصول" aria-label="بحث" style="flex:1;min-width:0;border:1.5px solid #dcd7c6;border-radius:999px;padding:9px 14px;font:inherit;font-size:13.5px;background:#fff;color:#0b2e22"><button type="submit" style="border:0;border-radius:999px;background:#c8a24a;color:#0b2e22;font:inherit;font-weight:900;padding:0 14px;cursor:pointer">بحث</button></form>' + '</header>', 1)
    # لينك «أمراض المحاصيل» في الهيدر (بيتطبق دايمًا، مش بس لما الهيدر يتبني)
    if 'amrad.html' not in page:
        page = page.replace('<a href="diseases.html">أمراض من المراجع</a>',
                            '<a href="diseases.html">أمراض من المراجع</a><a href="amrad.html">أمراض المحاصيل</a>', 1)
    # بلوك «أمراض المحاصيل» (حزمة amrad) — للطماطم بس، وبيتحط قبل بلوك نقص العناصر
    if 'amrad-crop' not in page:
        _fr = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'amrad-crop-%s.html' % key)
        if os.path.exists(_fr):
            _frag = io.open(_fr, encoding='utf-8').read()
            # البلوك يفضل مقفول: الزرار (summary) هو اللي بيفتح الكروت
            _frag = re.sub(r'(<details class="t-fold")\s+open(\s+id="amrad-crop-[^"]*")', r'\1\2', _frag, count=1)

            _mk = '<!-- def-block:crop-deficiency -->'
            if _mk in page:
                page = page.replace(_mk, _frag + _mk, 1)
            elif '<details class="t-fold" open>' in page:
                page = page.replace('<details class="t-fold" open>', _frag + '<details class="t-fold" open>', 1)
            elif '<footer' in page:
                page = page.replace('<footer', '\n<section class="t-sec" id="diseases"><div class="w">' + _frag + '</div></details></div></section>\n<footer', 1)
            _aid = 'amrad-crop-%s' % key
            if '<nav class="t-nav">' in page and ('href="#%s"' % _aid) not in page:
                page = page.replace('<nav class="t-nav">', '<nav class="t-nav"><a href="#%s" style="color:#0b2e22;font-weight:900">الأمراض</a>' % _aid, 1)
    if 'amrad-crop-' in page and 'amrad-open-hash' not in page:
        page = page.replace('</body>', '<script id="amrad-open-hash">(function(){function o(){var h=location.hash.slice(1);if(!h)return;var e=document.getElementById(h);if(e&&e.tagName==="DETAILS")e.setAttribute("open","")}addEventListener("hashchange",o);o();})();</script>\n</body>', 1)
    # قسم «حشائش» + شرائح أقسام المحصول (للمحاصيل اللي عندها ملفات حشائش)
    _root = os.path.dirname(os.path.abspath(__file__))
    _wfr = os.path.join(_root, 'weeds-crop-%s.html' % key)
    if os.path.exists(_wfr) and ('weeds-crop-%s' % key) not in page:
        _wfrag = io.open(_wfr, encoding='utf-8').read()
        _cyc = '<section class="t-sec" id="cycle">'
        if _cyc in page:
            page = page.replace(_cyc, _wfrag + '\n' + _cyc, 1)
        else:
            page = page.replace('</body>', _wfrag + '\n</body>', 1)

    # شرائح أقسام المحصول على كل صفحة محصول
    _cfr = os.path.join(_root, 'weeds-chips-%s.html' % key)
    if os.path.exists(_cfr) and 'id="crop-cats-row"' not in page:
        page = page.replace(nav_new, nav_new + io.open(_cfr, encoding='utf-8').read(), 1)
    # ===== هيدر شفاف فوق هيرو المحصول (لازم هنا عشان البيلد بيعيد توليد الصفحات) =====
    if 'hd-clear' not in page:
        page = page.replace('<body>', '<body class="hd-clear hd-hero">', 1)
        if 'hd-clear.css' not in page:
            page = page.replace('</head>', '<link rel="stylesheet" href="hd-clear.css?v=1">\n</head>', 1)
        if 'hd-stuck.js' not in page:
            page = page.replace('</body>', '<script src="js/hd-stuck.js?v=1" defer></script>\n</body>', 1)
    out = 'crop-%s.html' % key
    if os.environ.get('DRY'):
        print('DRY %-22s ents %2d lib %3d pests %2d pdf %d hero %s' % (key, len(ents), len(lib), len(pests), len(pdfs), os.path.basename(hero) or '—'))
        return
    io.open(out, 'w', encoding='utf-8').write(page)
    left = re.findall(r'@@[a-z_]+@@', page)
    print('%s: %d bytes | entries %d | lib %d | pests %d | pdfs %d | left %s' % (
        out, len(page), len(ents), len(lib), len(pests), len(pdfs), left[:5]))


if __name__ == '__main__':
    for k in (sys.argv[1:] or ['tomato']):
        build(k)
