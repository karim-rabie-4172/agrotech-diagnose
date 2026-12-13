# -*- coding: utf-8 -*-
"""مكتبة الصور: كل اللوحات اللي اتقصّت من كتب المراجع (نقص العناصر + أمراض/آفات المحاصيل).

بيقرا:
  data/gallery.json          لوحات مقصوصة من كتب/أدلة المحاصيل (اسم + محصول + نوع + ملف + صفحة)
  data/deficiency-book.json  لوحات نقص العناصر (BFS / CTAHR / Kansas State) بعنصرها وصفحتها
  data/crops.json            أسماء المحاصيل وتصنيفها (خض/فاكهة/حقلي)

وبيكتب:
  data/image-library.json    البيان الموحّد
  images/lib/*.webp          نسخة webp لكل صورة (أقصى ٢٥٠ كيلو)
  images.html, images-2.html صفحات المكتبة (١٢٠ صورة كحد أقصى للصفحة) + فلتر

التشغيل: python3 _build_image_library.py
idempotent: بيعيد بناء البيانات والصفحات من الأول في كل مرة.
"""
import html
import json
import os
import re
import sys

try:
    from PIL import Image
except Exception:  # pragma: no cover
    Image = None

ROOT = os.path.dirname(os.path.abspath(__file__)) or '.'


def P(*a):
    return os.path.join(ROOT, *a)


AR_DIGITS = str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩')


def ar(s):
    return str(s).translate(AR_DIGITS)


def esc(t):
    return html.escape(str(t or ''), quote=True)


def norm(s):
    s = (s or '').strip()
    s = re.sub(r'[\u064B-\u0652\u0670]', '', s)
    s = (s.replace('أ', 'ا').replace('إ', 'ا').replace('آ', 'ا')
          .replace('ى', 'ي').replace('ة', 'ه').replace('ؤ', 'و').replace('ئ', 'ي'))
    s = re.sub(r'[\u200f\u200e]', '', s)
    return re.sub(r'\s+', ' ', s)


# ---------------------------------------------------------------- المحاصيل
CROPS = json.load(open(P('data', 'crops.json'), encoding='utf-8'))
BY_KEY = {c['key']: c for c in CROPS}
CAT_AR = {'veg': 'خض', 'fruit': 'فاكهة', 'field': 'حقلي', 'other': 'أخرى'}

# أسماء بديلة موجودة في بيانات المعرض مش مطابقة حرفيًا لأسماء crops.json
ALIASES = {
    'الذره الشاميه': 'maize', 'ذره': 'maize',
    'الفول السوداني': 'peanut',
    'الفول البلدي': 'faba',
    'الموالح': 'citrus',
    'طماطم': 'tomato', 'خيار': 'cucumber', 'ارز': 'rice',
    'البروكلي': 'broccoli',
    'القرع العسلي': 'pumpkin',
    'الشمام': 'melon-watermelon', 'البطيخ': 'melon-watermelon',
    'الشهد': 'cantaloupe',
    'النخيل': 'datepalm', 'نخيل البلح': 'datepalm',
    'كوسه اللب': 'kousa-lub',
}


def crop_key(name):
    n = norm(name)
    if n in ALIASES:
        return ALIASES[n]
    for c in CROPS:
        if norm(c['name']) == n:
            return c['key']
    n2 = re.sub(r'^ال', '', n)
    for c in CROPS:
        if re.sub(r'^ال', '', norm(c['name'])) == n2:
            return c['key']
    return None


def crop_ar(key):
    c = BY_KEY.get(key)
    return c['name'] if c else (key or '')


def crop_cat(key):
    c = BY_KEY.get(key)
    return c['section'] if c else 'other'


# ---------------------------------------------------------------- الأنواع
TYPE_MAP = {
    'فطري': ('disease', 'مرض فطري'),
    'فيروسي': ('disease', 'مرض فيروسي'),
    'بكتيري': ('disease', 'مرض بكتيري'),
    'حشري': ('pest', 'حشرة'),
    'أكاروس': ('pest', 'أكاروس'),
    'نيماتودا': ('pest', 'نيماتودا'),
    'حشائش': ('weed', 'حشائش'),
    'نقص عناصر': ('def', 'نقص عنصري'),
    'غير مصنّف': ('other', 'غير مصنّف'),
}

TOTAL_CROPS = set()

TYPE_TABS = [
    ('', 'كل الأنواع'),
    ('def', 'نقص عنصري'),
    ('disease', 'مرض'),
    ('pest', 'حشرة وأكاروس'),
    ('weed', 'حشائش'),
    ('other', 'غير مصنّف'),
]

EL_AR = {
    'N': 'النيتروجين', 'P': 'الفوسفور', 'K': 'البوتاسيوم', 'Mg': 'الماغنسيوم',
    'S': 'الكبريت', 'Mn': 'المنجنيز', 'Zn': 'الزنك', 'Fe': 'الحديد',
    'Ca': 'الكالسيوم', 'B': 'البورون', 'Cu': 'النحاس', 'Mo': 'الموليبدنم',
}


# أسماء محاصيل جاية من اسم الملف نفسه مش من crops.json
SLUG_AR = {
    'beet': 'بنجر السكر', 'misc': 'محاصيل متنوعة', 'wheatweeds': 'القمح',
    'bean': 'الفاصوليا', 'lubia': 'اللوبيا', 'corn': 'الذرة',
    'kousa': 'الكوسة', 'watermelon': 'البطيخ', 'shahd': 'الشمام',
    'orange': 'الموالح', 'clover': 'البرسيم',
}
SLUG_KEY = {'beet': 'sugarbeet', 'bean': 'beans', 'lubia': 'cowpea', 'corn': 'maize',
            'kousa': 'zucchini', 'watermelon': 'melon-watermelon', 'shahd': 'cantaloupe',
            'orange': 'citrus', 'clover': 'berseem', 'wheatweeds': 'wheat', 'misc': None}


def slug_ar(slug):
    k = SLUG_KEY.get(slug, slug)
    if k and k in BY_KEY:
        return BY_KEY[k]['name']
    return SLUG_AR.get(slug, slug)


def fix_name(n):
    """تنضيف أسماء اتلخبط ترتيب الأقواس فيها وقت استخراج النص من الـPDF."""
    n = (n or '').strip()
    n = n.replace('()', '').replace(') (', ' (')
    if n.count('(') != n.count(')') or n.startswith(')') or ')(' in n:
        cut = n.rfind(')')
        if cut > -1 and n[cut + 1:].strip():
            n = n[cut + 1:].strip()
    m = re.match(r'^\(([^()]*)\)\s*(.+)$', n)
    if m and m.group(2).strip():
        n = '%s (%s)' % (m.group(2).strip(), m.group(1).strip())
    n = re.sub(r'^\)+\s*', '', n)
    return re.sub(r'\s+', ' ', n).strip()


def clean_src(s):
    s = str(s or '').strip()
    s = re.sub(r'^(المصدر|المصدر:|مصدر)\s*[:：]?\s*', '', s)
    return re.sub(r'\s+', ' ', s)


# ---------------------------------------------------------------- بحث عن الصفحة الناقصة
def find_page(pdf_name, needle):
    """بيدوّر على اسم المرض/الحشرة في نص صفحات الدليل ويرجّع رقم صفحة الكتاب المذكور فيها."""
    try:
        import pymupdf
    except Exception:
        return None
    path = P('pdf', pdf_name)
    if not os.path.exists(path):
        return None
    key = norm(needle)
    key = re.sub(r'[^\w\u0600-\u06FF ]', '', key).strip()
    if len(key) < 4:
        return None
    try:
        doc = pymupdf.open(path)
    except Exception:
        return None
    try:
        for page in doc:
            raw = page.get_text()
            t = norm(raw).replace('  ', ' ')
            if key and key in re.sub(r'[^\w\u0600-\u06FF ]', '', t):
                m = re.search(r'صوره\s*الكتاب[^0-9]{0,14}(\d{1,4})', t)
                if not m:
                    m = re.search(r'(\d{1,4})\s*[^0-9]{0,14}صوره\s*الكتاب', t)
                if m:
                    v = int(m.group(1))
                    if 1 <= v <= 900:
                        return v
    finally:
        doc.close()
    return None


def pdf_credit(pdf_name, needle):
    """حقوق صورة اللوحة زي ما هي مكتوبة في صفحة الدليل (Wikimedia/Bugwood + الرخصة)."""
    try:
        import pymupdf
    except Exception:
        return ''
    path = P('pdf', pdf_name)
    if not os.path.exists(path):
        return ''
    key = re.sub(r'[^\w\u0600-\u06FF ]', '', norm(needle)).strip()
    if len(key) < 4:
        return ''
    try:
        doc = pymupdf.open(path)
    except Exception:
        return ''
    try:
        for page in doc:
            t = page.get_text()
            if key not in re.sub(r'[^\w\u0600-\u06FF ]', '', norm(t)):
                continue
            flat = re.sub(r'\s+', ' ', t)
            m = re.search(r'Wikimedia Commons\s*[—–-]\s*([^—–\n]{2,80}?)\s*[—–-]\s*CC([^\n]{0,40})', flat)
            if not m:
                return ''
            artist = re.sub(r'[()\[\]]', ' ', ' '.join(m.group(1).split())).strip()
            rest = m.group(2)
            tail = flat[flat.find(m.group(0)) + len(m.group(0)):]
            ver = re.match(r'\s*([\d.]+[A-Za-z ]{0,6})', tail)
            lic = 'CC' + rest + (' ' + ver.group(1) if ver else '')
            toks = [w for w in re.split(r'[^A-Za-z0-9.\-]+', lic) if w]
            keep = []
            for w in toks:
                if re.fullmatch(r'CC0?', w) or w in ('BY', 'SA', 'NC', 'ND', 'US') or re.fullmatch(r'\d(\.\d)?', w):
                    keep.append(w)
            lic = ' '.join(keep) or 'CC'
            return 'Wikimedia Commons — %s (%s)' % (artist, lic)
    finally:
        doc.close()
    return ''


# ---------------------------------------------------------------- بناء البيان
def build_items():
    items = []
    gallery = json.load(open(P('data', 'gallery.json'), encoding='utf-8'))
    for e in gallery:
        img = (e.get('img') or '').split('?')[0]
        if not img or not os.path.exists(P(img)):
            continue
        # الصور اللي مصدرها مش كتاب (صور عناصر من IPM Images) بتتساب لمكتبة تانية
        if '/nutrients/' in img:
            continue
        tkey, tar = TYPE_MAP.get(e.get('type') or '', ('other', 'غير مصنّف'))
        keys = []
        for cn in (e.get('crops') or []):
            k = crop_key(cn)
            if k and k not in keys:
                keys.append(k)
        if not keys:
            keys = ['other']
        page = e.get('page') or None
        pdf = e.get('file') or ''
        if not page and pdf:
            page = find_page(pdf, e.get('name') or '')
        book = ''
        if pdf:
            m = re.match(r'^(pest|wd)-(.+?)-(\d+[a-z]?)\.pdf$', pdf)
            if m:
                pre, bk = m.group(1), m.group(2)
                book = ('دليل حشائش %s' if pre == 'wd' else 'دليل مبيدات %s') % slug_ar(bk)
            else:
                book = pdf
        src = ''
        if book and page:
            src = '%s — صفحة %s' % (book, ar(page))
        elif book:
            src = book
        elif page:
            src = 'المرجع — صفحة %s' % ar(page)
        else:
            src = clean_src(e.get('credit')) or 'المرجع'
        cred = clean_src(e.get('credit'))
        if not cred and pdf:
            cred = pdf_credit(pdf, e.get('name') or '')
        items.append({
            'name': fix_name(e.get('name')),
            'img': img,
            'type': tkey,
            'type_ar': tar,
            'crops': keys,
            'src': clean_src(src),
            'page': page,
            'credit': cred,
            'origin': 'gallery',
        })

    db = json.load(open(P('data', 'deficiency-book.json'), encoding='utf-8'))
    for it in db.get('items', []):
        img = (it.get('img') or '').split('?')[0]
        if not img or not os.path.exists(P(img)):
            continue
        key = it.get('crop') or 'other'
        if key not in BY_KEY:
            key = crop_key(it.get('crop_ar') or '') or 'other'
        el = it.get('el') or ''
        name = 'نقص %s على %s' % (EL_AR.get(el, el), it.get('crop_ar') or crop_ar(key))
        items.append({
            'name': name,
            'img': img,
            'type': 'def',
            'type_ar': 'نقص عنصري',
            'crops': [key],
            'src': ''.join(ar(ch) if ch.isdigit() else ch for ch in
                           (clean_src(it.get('src')) or (it.get('srcname') or ''))),
            'page': it.get('page'),
            'credit': '',
            'sym': (it.get('sym') or '').strip(),
            'origin': 'defbook',
        })
    return items


# ---------------------------------------------------------------- تحويل الصور
def to_webp(src_rel, out_rel, max_w=1100, limit=250 * 1024):
    src = P(src_rel)
    out = P(out_rel)
    if Image is None:
        raise SystemExit('Pillow مش متاح')
    im = Image.open(src)
    if im.mode in ('RGBA', 'LA', 'P'):
        im = im.convert('RGBA')
        bg = Image.new('RGB', im.size, (255, 255, 255))
        bg.paste(im, mask=im.split()[-1])
        im = bg
    else:
        im = im.convert('RGB')
    if im.width > max_w:
        h = round(im.height * max_w / im.width)
        im = im.resize((max_w, h), Image.LANCZOS)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    for q in (84, 78, 72, 66, 60, 52):
        im.save(out, 'WEBP', quality=q, method=4)
        if os.path.getsize(out) <= limit:
            break
    return im.width, im.height


# ---------------------------------------------------------------- صفحة HTML
HEAD_TPL = '''<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<script>if("serviceWorker" in navigator){window.addEventListener("load",function(){navigator.serviceWorker.register("sw.js?v=573").catch(function(){})})}</script>
<script src="js/pageface.js?v=567"></script>
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>__TITLE__</title>
<meta name="description" content="__DESC__">
<link rel="canonical" href="https://karim-rabie-4172.github.io/agrotech-diagnose/__SLUG__">
<meta name="robots" content="index,follow,max-image-preview:large">
<meta property="og:type" content="website">
<meta property="og:site_name" content="اجرو تيك جروب | AgroTech Group">
<meta property="og:locale" content="ar_EG">
<meta property="og:title" content="__TITLE__">
<meta property="og:description" content="__DESC__">
<meta property="og:url" content="https://karim-rabie-4172.github.io/agrotech-diagnose/__SLUG__">
<meta name="theme-color" content="#0b2e22">
<link rel="manifest" href="/agrotech-diagnose/manifest.json?v=570">
<link rel="icon" href="/agrotech-diagnose/favicon-2026.ico?v=570" sizes="any">
<link rel="stylesheet" href="fonts/cairo.css?v=567">
<link rel="stylesheet" href="styles.css?v=567">
<style>
.lib-hero{background:#0b2e22;color:#f4e4b6;border-radius:0 0 22px 22px;padding:18px 0 16px;margin-bottom:14px}
.lib-hero h1{margin:0 0 6px;font-size:23px;color:#fff}
.lib-hero p{margin:0;font-size:13.5px;line-height:1.8;color:#dbe7dc}
.lib-stats{display:flex;gap:10px;flex-wrap:wrap;margin-top:12px}
.lib-stat{background:rgba(255,255,255,.08);border:1px solid rgba(244,228,182,.25);border-radius:12px;padding:7px 12px;font-size:12px}
.lib-stat b{display:block;font-size:17px;color:#facc15}
.lib-note{background:#fff8e1;border:1.5px solid #e8c96b;border-radius:14px;padding:11px 14px;font-size:12.5px;line-height:1.85;color:#5b4a12;margin:0 0 12px}
.lib-note b{color:#8a6a05}
.libbar{position:sticky;top:0;z-index:30;background:rgba(250,248,240,.96);backdrop-filter:blur(6px);border:1px solid #e5e0d0;border-radius:14px;padding:10px;margin:0 0 12px;display:flex;gap:8px;flex-wrap:wrap;align-items:center}
.libbar select,.libbar input{font:inherit;font-size:13px;border:1.5px solid #dcd7c6;border-radius:999px;padding:8px 12px;background:#fff;color:#0b2e22;min-width:0}
.libbar select{max-width:190px}
.libbar input{flex:1 1 170px}
.lib-count{font-size:12.5px;font-weight:800;color:#2f6b3a;margin-inline-start:auto}
.libgrid{display:grid;grid-template-columns:repeat(auto-fill,minmax(158px,1fr));gap:11px;margin:0 0 18px}
.libcard{margin:0;background:#fff;border:1px solid #e5e0d0;border-radius:14px;overflow:hidden;box-shadow:0 1px 3px rgba(11,46,34,.07);display:flex;flex-direction:column}
.libcard .libimg{position:relative;aspect-ratio:4/3;background:#f1eee2;overflow:hidden}
.libcard .libimg img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;display:block}
.libcard figcaption{padding:7px 9px 9px;display:flex;flex-direction:column;gap:3px;flex:1}
.libcard b{font-size:12.5px;line-height:1.5;color:#0b2e22}
.libcard .lmeta{font-size:11.5px;color:#4b5b4f}
.libcard .ltype{display:inline-block;align-self:flex-start;background:#eef4ea;color:#2f6b3a;border:1px solid #d7e6d3;border-radius:999px;padding:0 8px;font-size:10.5px;font-weight:800}
.libcard .lsrc{margin-top:auto;font-size:10.5px;color:#7a8377;line-height:1.5}
.libcard .lcred{font-size:10px;color:#98a094;line-height:1.45}
.libpager{display:flex;gap:8px;flex-wrap:wrap;margin:0 0 16px}
.libpager a,.libpager span{border:1.5px solid #dcd7c6;border-radius:999px;padding:7px 15px;font-size:12.5px;font-weight:800;text-decoration:none;color:#0b2e22;background:#fff}
.libpager span.on{background:#0b2e22;color:#f4e4b6;border-color:#0b2e22}
.libgo{display:flex;gap:9px;flex-wrap:wrap;margin:0 0 20px}
.libgo a{flex:1 1 150px;text-align:center;background:#f6f4ea;border:1.5px solid #e5e0d0;border-radius:12px;padding:11px 12px;font-size:12.5px;font-weight:800;color:#0b2e22;text-decoration:none}
@media(max-width:600px){.libgrid{grid-template-columns:repeat(auto-fill,minmax(132px,1fr));gap:9px}.lib-hero h1{font-size:19px}}
</style>
</head>
<body>
'''

FILTER_JS = '''<script>
(function(){
  var cat=document.getElementById('f-cat'),crop=document.getElementById('f-crop'),type=document.getElementById('f-type'),
      q=document.getElementById('f-q'),cnt=document.getElementById('f-count');
  if(!cat)return;
  var cards=[].slice.call(document.querySelectorAll('.libcard'));
  var p=new URLSearchParams(location.search);
  ['cat','crop','type'].forEach(function(k){var v=p.get(k);if(v){var el=document.getElementById(k==='cat'?'f-cat':k==='crop'?'f-crop':'f-type');if(el){for(var i=0;i<el.options.length;i++){if(el.options[i].value===v){el.selectedIndex=i;break;}}}}});
  if(p.get('q'))q.value=p.get('q');
  function low(s){return (s||'').toLowerCase();}
  function has(hay,needle){return (' '+hay+' ').indexOf(' '+needle+' ')>-1;}
  function apply(){
    var c=cat.value,t=type.value,cr=crop.value,qq=low(q.value.trim()),n=0;
    for(var i=0;i<cards.length;i++){
      var el=cards[i],ok=true;
      if(c&&!has(el.dataset.cat,c))ok=false;
      if(ok&&t&&el.dataset.type!==t)ok=false;
      if(ok&&cr&&!has(el.dataset.crop,cr))ok=false;
      if(ok&&qq&&low(el.dataset.name).indexOf(qq)===-1)ok=false;
      el.style.display=ok?'':'none';
      if(ok)n++;
    }
    cnt.textContent=n+' صورة';
  }
  [cat,crop,type].forEach(function(el){el.addEventListener('change',apply);});
  q.addEventListener('input',apply);
  apply();
})();
</script>
<script src="js/img-zoom.js?v=1" defer></script>
</body>
</html>
'''


def grab(page, start, end):
    s = open(P(page), encoding='utf-8').read()
    i = s.find(start)
    j = s.find(end, i)
    return s[i:j + len(end)] if i > -1 and j > -1 else ''


def header_html():
    h = grab('deficiency.html', '<header', '</header>')
    h = re.sub(r'\s*<a class="nav-cta" href="images\.html\?v=568">مكتبة الصور</a>', '', h)
    h = h.replace('<a class="nav-cta" href="gallery.html?v=567">المعرض</a>',
                  '<a class="nav-cta" href="gallery.html?v=567">المعرض</a>\n      '
                  '<a class="nav-cta" href="images.html?v=568">مكتبة الصور</a>')
    h = h.replace(' style="color:#facc15"', '')
    return h


def footer_html():
    return grab('deficiency.html', '<footer', '</footer>')


def card(it, idx):
    cats = ' '.join(sorted({crop_cat(k) for k in it['crops']}))
    crops = ' '.join(it['crops'])
    crop_txt = '، '.join(crop_ar(k) for k in it['crops'][:2])
    if len(it['crops']) > 2:
        crop_txt += ' وغيرها'
    cat_txt = ' · '.join(CAT_AR.get(crop_cat(k), 'أخرى') for k in it['crops'][:2])
    alt = '%s — %s' % (it['name'], crop_txt)
    w = it.get('w') or ''
    h = it.get('h') or ''
    dim = (' width="%d" height="%d"' % (w, h)) if w and h else ''
    data_name = norm(' '.join([it['name'], crop_txt, it['type_ar'], it['src']]))
    return ('<figure class="libcard" data-cat="{cat}" data-crop="{crops}" data-type="{type}" data-name="{dn}">'
            '<div class="libimg"><img src="{img}" alt="{alt}"{dim} loading="lazy" decoding="async"></div>'
            '<figcaption><b>{name}</b>'
            '<span class="lmeta">{crop} · {cat_txt}</span>'
            '<span class="ltype">{tar}</span>'
            '<span class="lsrc">المصدر: {src}</span>{cred}'
            '</figcaption></figure>').format(
        cat=esc(cats), crops=esc(crops), type=esc(it['type']), dn=esc(data_name),
        img=esc(it['img']), alt=esc(alt), dim=dim, name=esc(it['name']),
        crop=esc(crop_txt), cat_txt=esc(cat_txt), tar=esc(it['type_ar']), src=esc(it['src']),
        cred=('<span class="lcred">الصورة: %s</span>' % esc(it['credit'])) if it.get('credit') else '')


def build_page(slug, title, desc, items, pages, idx, head_extra=''):
    cats = [('', 'كل التصنيفات'), ('veg', 'خض'), ('fruit', 'فاكهة'), ('field', 'حقلي'), ('other', 'أخرى')]
    crop_opts = sorted({(k, crop_ar(k)) for it in items for k in it['crops']}, key=lambda x: x[1])
    type_opts = [(v, l) for v, l in TYPE_TABS if v]
    opts_cat = ''.join('<option value="%s">%s</option>' % (v, esc(l)) for v, l in cats)
    opts_crop = ''.join('<option value="%s">%s</option>' % (esc(k), esc(l)) for k, l in crop_opts)
    opts_type = ''.join('<option value="%s">%s</option>' % (esc(v), esc(l)) for v, l in type_opts)

    total_all = sum(len(p['items']) for p in pages)
    n_crops = len(TOTAL_CROPS)
    n_def = sum(1 for p in pages for it in p['items'] if it['type'] == 'def')
    n_dis = sum(1 for p in pages for it in p['items'] if it['type'] == 'disease')

    pager = ''.join(
        ('<span class="on">%s</span>' % esc(p['label'])) if i == idx
        else ('<a href="%s">%s</a>' % (p['slug'], esc(p['label'])))
        for i, p in enumerate(pages))

    cards = '\n'.join(card(it, i) for i, it in enumerate(items))
    body = (HEAD_TPL.replace('__TITLE__', esc(title)).replace('__DESC__', esc(desc))
            .replace('__SLUG__', slug))
    body += header_html()
    body += '''
<section class="lib-hero"><div class="wrap">
  <h1>{h1}</h1>
  <p>{lead}</p>
  <div class="lib-stats">
    <div class="lib-stat"><b>{total}</b>صورة في المكتبة</div>
    <div class="lib-stat"><b>{ncrops}</b>محصول</div>
    <div class="lib-stat"><b>{ndef}</b>لوحة نقص عنصري</div>
    <div class="lib-stat"><b>{ndis}</b>لوحة أمراض</div>
  </div>
</div></section>

<main class="wrap">
<section class="lib-note">
  <b>قبل ما تستخدم أي حاجة من المرجع:</b> الصور والجمل مأخوذة من مراجع زراعية، وبعض المستحضرات المذكورة فيها مش مسجّلة أو مش متاحة في مصر.
  أي مبيد تكتبه في خطة رش لازم يكون من جداول لجنة المبيدات المعتمدة، وبالمعدل وفترة الأمان المسجّلين لمحصولك.
</section>

<div class="libbar">
  <select id="f-cat" aria-label="التصنيف">{opts_cat}</select>
  <select id="f-crop" aria-label="المحصول"><option value="">كل المحاصيل</option>{opts_crop}</select>
  <select id="f-type" aria-label="النوع"><option value="">كل الأنواع</option>{opts_type}</select>
  <input id="f-q" type="search" placeholder="ابحث باسم المرض أو الحشرة أو العنصر" aria-label="بحث">
  <span class="lib-count" id="f-count"></span>
</div>

<div class="libpager">{pager}</div>

<div class="libgrid">
{cards}
</div>

<div class="libpager">{pager}</div>

<div class="libgo">
  <a href="deficiency.html?v=567">نقص العناصر — التشخيص والعلاج</a>
  <a href="diseases-index.html?v=567">فهرس الأمراض</a>
  <a href="gallery.html?v=567">معرض صور الأمراض</a>
  <a href="gallery-book5.html?v=567">كتاب أمراض الخضر — كل الصفحات</a>
</div>
</main>
'''.format(h1=esc(title.split('|')[0].strip()), lead=esc(desc), total=ar(total_all), ncrops=ar(n_crops),
           ndef=ar(n_def), ndis=ar(n_dis), opts_cat=opts_cat, opts_crop=opts_crop, opts_type=opts_type,
           pager=pager, cards=cards)
    body += footer_html()
    body += FILTER_JS
    open(P(slug), 'w', encoding='utf-8').write(body)


def main():
    items = build_items()
    # ترتيب: التصنيف ثم المحصول ثم النوع ثم الاسم
    cat_order = {'veg': 0, 'fruit': 1, 'field': 2, 'other': 3}
    items.sort(key=lambda it: (cat_order.get(crop_cat(it['crops'][0]), 3),
                               crop_ar(it['crops'][0]), it['type'], it['name']))
    global TOTAL_CROPS
    TOTAL_CROPS = {k for it in items for k in it['crops']}
    os.makedirs(P('images', 'lib'), exist_ok=True)
    for i, it in enumerate(items, 1):
        out = 'images/lib/lib-%03d.webp' % i
        w, h = to_webp(it['img'], out)
        it['w'], it['h'] = w, h
        it['img'] = out
        it['id'] = 'lib-%03d' % i
    json.dump({'generated': '2026-12-13', 'count': len(items), 'items': items},
              open(P('data', 'image-library.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

    a = [it for it in items if it['type'] in ('def', 'disease', 'other')]
    b = [it for it in items if it['type'] in ('pest', 'weed')]
    pages = [
        {'slug': 'images.html', 'label': '١ · نقص العناصر والأمراض', 'items': a},
        {'slug': 'images-2.html', 'label': '٢ · الحشرات والحشائش', 'items': b},
    ]
    if len(a) > 120 or len(b) > 120:
        raise SystemExit('صفحة فيها أكتر من ١٢٠ صورة: %d / %d — لازم تقسيم إضافي' % (len(a), len(b)))

    build_page('images.html', 'مكتبة الصور — كل لوحات نقص العناصر وأمراض النبات من المراجع | اجرو تيك جروب',
               'كل صورة اتقصّت من كتب المراجع في مكان واحد: نقص العناصر، أمراض النبات، الحشرات والحشائش — باسمها ومحصولها ومصدرها ورقم صفحتها، مع تكبير بالضغط.',
               a, pages, 0)
    build_page('images-2.html', 'مكتبة الصور ٢ — الحشرات والأكاروس والحشائش من المراجع | اجرو تيك جروب',
               'الجزء التاني من مكتبة صور المراجع: حشرات وأكاروس ونيماتودا وحشائش بمصدرها ورقم صفحتها، مع فلتر بالمحصول والنوع وتكبير بالضغط.',
               b, pages, 1)
    print('المكتبة: %d صورة (%d + %d)' % (len(items), len(a), len(b)))


if __name__ == '__main__':
    main()
