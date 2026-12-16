# -*- coding: utf-8 -*-
"""الثيم الفاتح المعتمد (preview-h) على كل صفحات الموقع.

- يقلب لوحة الصفحات الغامقة إلى الفاتحة (خلفيات فاتحة، نص حبر غامق، أكسنت أخضر).
- يحقن الهيدر/الشريط العلوي/الفوتر الموحّد + هيرو AGROTECH (حروف صورة + لوك-أب + عنوان الصفحة).
- يشيل سكشن الهيرو القديم (ph-hero / t-hero / hero / page-hero) والعنوان المكرر.
- idempotent: العلامة <!--lh-shell--> بتتشال وتتحقن من جديد.

الاستخدام: python3 _apply_light_h.py '*.html' styles.css shell.css ...
"""
import glob
import io
import os
import re
import sys

INK = '#15251B'
INK2 = '#5A6B60'
LINE = '#E1EBE0'
PAPER = '#fff'
SOFT = '#F5FBF2'
G = '#1B8A3F'
G2 = '#0F5B29'
RED = '#B3402E'
GOLD = '#8A6A12'

HEX = re.compile(r'#[0-9a-fA-F]{3,6}')
RGBA_W = re.compile(r'rgba?\(\s*255\s*,\s*255\s*,\s*255\s*(?:,\s*([0-9.]+)\s*)?\)', re.I)
RGBA_D = re.compile(r'rgba?\(\s*(?:18\s*,\s*36\s*,\s*27|10\s*,\s*20\s*,\s*16|15\s*,\s*29\s*,\s*22|11\s*,\s*46\s*,\s*34)\s*,\s*([0-9.]+)\s*\)', re.I)


def rgb(h):
    h = h.lstrip('#')
    if len(h) == 3:
        h = ''.join(c * 2 for c in h)
    if len(h) != 6:
        return None
    try:
        return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    except ValueError:
        return None


def lum_sat(h):
    v = rgb(h)
    if not v:
        return None
    r, g, b = v
    lum = (0.2126 * r + 0.7152 * g + 0.0722 * b) / 255.0
    sat = max(r, g, b) - min(r, g, b)
    return lum, sat, r, g, b


def _accent(lum, sat, r, g, b):
    """يرجّع لون الأكسنت الفاتح المناسب أو None."""
    if sat < 40:
        return None
    if r - g > 55 and r - b > 55:            # أحمر
        return RED
    if g >= r and g >= b:                    # أخضر
        return G2 if lum < 0.45 else G
    if r >= g >= b:                          # ذهبي / دافي
        return G
    return None


def map_bg(val):
    val = RGBA_D.sub(lambda m: 'rgba(245,251,242,%s)' % m.group(1), val)
    val = RGBA_W.sub(lambda m: 'rgba(21,37,27,%s)' % (m.group(1) or '1'), val)

    def repl(m):
        v = lum_sat(m.group(0))
        if not v:
            return m.group(0)
        lum, sat, r, g, b = v
        if sat < 40 and lum < 0.34:
            return PAPER
        if sat < 40 and lum < 0.60:
            return SOFT
        a = _accent(lum, sat, r, g, b)
        if a and lum < 0.80:
            return a
        return m.group(0)
    return HEX.sub(repl, val)


def map_fg(val):
    def repl(m):
        v = lum_sat(m.group(0))
        if not v:
            return m.group(0)
        lum, sat, r, g, b = v
        a = _accent(lum, sat, r, g, b)
        if a and lum > 0.35:
            return a
        if sat < 45 and lum > 0.86:
            return INK
        if sat < 45 and lum > 0.58:
            return INK2
        return m.group(0)
    return HEX.sub(repl, val)


def map_bd(val):
    def repl(m):
        v = lum_sat(m.group(0))
        if not v:
            return m.group(0)
        lum, sat, r, g, b = v
        a = _accent(lum, sat, r, g, b)
        if a and sat >= 90:
            return a
        return LINE
    return HEX.sub(repl, val)


TEXT_VAR = re.compile(r'(ink|text|fg|tx|fore|muted|mut|sub|body|heading|title|dark)', re.I)
SURF_VAR = re.compile(r'(bg|paper|cream|panel|surface|card|sheet|base|blk|block|band|strip)', re.I)


def map_var(val, name=''):
    """المتغيرات: الغامق الغير مشبع = سطح (فاتح)، الفاتح الغير مشبع = نص (غامق)."""
    tv, sv = bool(TEXT_VAR.search(name)), bool(SURF_VAR.search(name))

    def repl(m):
        v = lum_sat(m.group(0))
        if not v:
            return m.group(0)
        lum, sat, r, g, b = v
        a = _accent(lum, sat, r, g, b)
        if a and lum > 0.30 and sat >= 40:
            return a
        if sat >= 45:
            return m.group(0)
        if tv and not sv:
            return INK if lum > 0.55 else m.group(0)
        if sv and not tv:
            return PAPER if lum < 0.55 else m.group(0)
        if lum < 0.45:
            return PAPER
        if lum > 0.86:
            return INK
        if lum > 0.60:
            return INK2
        return m.group(0)
    return HEX.sub(repl, val)


DECL = re.compile(r'([-a-zA-Z][-a-zA-Z0-9]*)\s*:\s*([^;{}"]+)')


def _map_block(decls):
    """يحوّل تصريحات بلوك واحد. لو البلوك فيه خلفية أكسنت مشبعة، النص يفضل أبيض."""
    items = list(DECL.finditer(decls))
    accent_bg = False
    for m in items:
        prop = m.group(1).lower()
        if prop.startswith('background'):
            for h in HEX.findall(m.group(2)):
                v = lum_sat(h)
                if v and v[1] >= 60 and v[0] < 0.55:
                    accent_bg = True
    out, pos = [], 0
    for m in items:
        prop = m.group(1).lower()
        val = m.group(2)
        if prop.startswith('--'):
            val = map_var(val, prop)
        elif prop.startswith('background'):
            val = map_bg(val)
        elif prop in ('color', 'fill', 'stroke'):
            val = map_fg(val)
            if accent_bg and val.strip().lower() in (INK.lower(), INK2.lower()):
                val = '#fff'
        elif prop.startswith('border') or prop.endswith('-color'):
            val = map_bd(val)
        out.append(decls[pos:m.start()])
        out.append(m.group(1) + ':' + val)
        pos = m.end()
    out.append(decls[pos:])
    return ''.join(out)


def fix_css(css):
    """يشتغل على أعمق بلوكات التصريحات، وبعدين اللي فاضل بره البلوكات."""
    out, pos = [], 0
    for m in re.finditer(r'\{([^{}]*)\}', css):
        out.append(css[pos:m.start()])
        out.append('{' + _map_block(m.group(1)) + '}')
        pos = m.end()
    rest = css[pos:]
    out.append(_map_block(rest) if ':' in rest else rest)
    return ''.join(out)


def fix_style_attrs(src):
    def repl(m):
        return 'style="' + _map_block(m.group(1)) + '"'
    return re.sub(r'style="([^"]*)"', repl, src)


# ---------------------------------------------------------------- shell
TITLE_FALLBACK = 'اجرو تيك جروب'

NAV = [
    ('index.html', 'الرئيسية'),
    ('crops.html', 'دليل المحاصيل'),
    ('amrad.html', 'دليل الأمراض'),
    ('actives.html', 'المستحضرات'),
    ('library.html', 'المكتبة'),
    ('about.html', 'من نحن'),
]

SECTIONS = {
    'crops': ('crops.html', 'دليل المحاصيل'),
    'amrad': ('amrad.html', 'دليل الأمراض'),
    'actives': ('actives.html', 'المستحضرات'),
    'products': ('actives.html', 'المستحضرات'),
    'library': ('library.html', 'المكتبة'),
    'article': ('library.html', 'المكتبة'),
    'about': ('about.html', 'من نحن'),
    'search': ('search.html', 'البحث'),
}


def nav_for(fn):
    base = fn
    if fn.startswith('crop-'):
        base = 'crops.html'
    elif fn.startswith('disease-') or fn.startswith('amrad') or fn.startswith('weeds-'):
        base = 'amrad.html'
    elif fn.startswith('article-'):
        base = 'library.html'
    elif fn.startswith('library'):
        base = 'library.html'
    elif fn.startswith('actives') or fn.startswith('product'):
        base = 'actives.html'
    elif fn.startswith('about'):
        base = 'about.html'
    elif fn.startswith('search'):
        base = 'search.html'
    elif fn == 'index.html':
        base = 'index.html'
    out = []
    for href, label in NAV:
        cls = ' class="on"' if href == base else ''
        out.append('<a%s href="%s">%s</a>' % (cls, href, label))
    return '\n    '.join(out)


MARK = '''<svg class="lh-mark" viewBox="0 0 1000 200" preserveAspectRatio="xMidYMid meet" role="img" aria-label="AGROTECH">
      <defs>
        <pattern id="lhph" patternUnits="userSpaceOnUse" x="0" y="0" width="1000" height="200">
          <image href="images/heroes/tomato.jpg" x="0" y="0" width="1000" height="200" preserveAspectRatio="xMidYMid slice"/>
        </pattern>
      </defs>
      <text x="500" y="150" text-anchor="middle" font-family="Cairo, sans-serif" font-weight="900" font-size="168" letter-spacing="-2" fill="url(#lhph)">AGROTECH</text>
    </svg>'''

CHROME = '''<div class="lh-tb"><div class="lh-wrap in">
  <a href="tel:+201101871185"><svg viewBox="0 0 24 24"><path d="M6 3h3l2 5-2 1a12 12 0 0 0 6 6l1-2 5 2v3a2 2 0 0 1-2 2A17 17 0 0 1 4 5a2 2 0 0 1 2-2Z"/></svg><bdi class="lh-n">0110 187 1185</bdi></a>
  <a href="mailto:kemorabiee4@gmail.com"><svg viewBox="0 0 24 24"><rect x="3" y="5" width="18" height="14" rx="2"/><path d="m3 7 9 6 9-6"/></svg>kemorabiee4@gmail.com</a>
  <div class="sp"><span class="lng">AR</span><a href="search.html" aria-label="بحث"><svg viewBox="0 0 24 24"><circle cx="11" cy="11" r="7"/><path d="m16.5 16.5 4.5 4.5"/></svg></a></div>
</div></div>
<div class="lh-hd"><div class="lh-wrap in">
  <a class="lh-brand" href="index.html"><img src="images/brand/logo-mark.png" alt="اجرو تيك جروب"><span><b>اجرو تيك جروب</b><i>AGROTECH GROUP</i></span></a>
  <nav class="lh-nv">
    %s
  </nav>
  <a class="lh-cta" href="https://wa.me/201101871185">اطلب استشارة<span class="ar">←</span></a>
</div></div>
<div class="lh-mnav"><div class="lh-wrap in">
  %s
</div></div>'''

FOOTER = '''<div class="lh-ft"><div class="lh-wrap">
  <div class="cols">
    <div>
      <div class="brand"><img src="images/brand/logo-mark.png" alt="اجرو تيك جروب"><span><b>اجرو تيك جروب</b><i>AGROTECH GROUP</i></span></div>
      <p>دليل مصري لتشخيص أمراض النبات والآفات ونقص العناصر — بقلم م. كريم ربيع، مهندس مكافحة آفات، الإسكندرية.</p>
    </div>
    <div><h4>الأقسام</h4><a href="crops.html">دليل المحاصيل</a><a href="amrad.html">دليل الأمراض</a><a href="actives.html">المستحضرات</a><a href="library.html">المكتبة</a></div>
    <div><h4>أدوات</h4><a href="search.html">البحث</a><a href="camera.html">شخّص من صورة</a><a href="gallery.html">معرض الصور</a><a href="about.html">من نحن</a></div>
    <div><h4>تواصل</h4><a href="https://wa.me/201101871185">01101871185</a><a href="mailto:kemorabiee4@gmail.com">kemorabiee4@gmail.com</a><span>الإسكندرية — مصر</span></div>
  </div>
  <div class="fbot"><span>© ٢٠٢٦ اجرو تيك جروب — جميع الحقوق محفوظة</span><span><a href="sitemap.html">خريطة الموقع</a> · <a href="terms.html">الشروط والأحكام</a></span></div>
</div></div>'''

RESET = '''<style id="ag-light-h">
body{background:#fff!important;color:#15251B!important;padding-top:0!important}
header,.hd,.t-head,.bc-bar,footer,.ft{display:none!important}
.lh-ft{display:block!important}
[style*="#12241b"],[style*="#0f1d16"],[style*="#0a1410"],[style*="#0b2e22"]{background-color:#fff!important}
</style>'''


def esc(t):
    return (t.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
            .replace('"', '&quot;'))


def page_title(src):
    """عنوان الصفحة من h1 (مع إزالة سكشن الهيرو القديم لو موجود)."""
    out = src
    title = None
    m = re.search(r'<h1[^>]*>(.*?)</h1>', out, re.S)
    if m:
        title = re.sub(r'<[^>]+>', ' ', m.group(1))
        title = re.sub(r'\s+', ' ', title).strip()
        # هل السكشن اللي فيه العنوان هيرو؟
        start = None
        for t in re.finditer(r'<(\w+)[^>]*class="[^"]*hero[^"]*"[^>]*>', out[:m.start()]):
            start = t
        if start is not None and m.start() - start.end() < 6000:
            tag = start.group(1)
            depth, end = 0, None
            for mm in re.finditer(r'<%s\b|</%s>' % (tag, tag), out[start.start():]):
                if mm.group(0).startswith('</'):
                    depth -= 1
                    if depth == 0:
                        end = start.start() + mm.end()
                        break
                else:
                    depth += 1
            if end:
                out = out[:start.start()] + out[end:]
            else:
                out = out[:m.start()] + out[m.end():]
        else:
            out = out[:m.start()] + out[m.end():]
    if not title:
        t = re.search(r'<title>(.*?)</title>', out, re.S)
        if t:
            title = re.split(r'\s*[|—–]\s*', re.sub(r'\s+', ' ', t.group(1)))[0].strip()
    if not title:
        title = TITLE_FALLBACK
    return out, title[:120]


def clean_body_tag(src):
    def repl(m):
        cls = m.group(1) or ''
        drop = {'hd-clear', 'hd-hero', 'ghashero', 'hd-legacy', 'sr', 'ghasband', 'hd-gh'}
        keep = [c for c in cls.split() if c and c not in drop]
        return '<body' + (' class="%s"' % ' '.join(keep) if keep else '') + '>'
    return re.sub(r'<body(?:\s+class="([^"]*)")?[^>]*>', repl, src, count=1)


def strip_dark_extra(src):
    return re.sub(r'<style id="ag-dark-inner2">.*?</style>\s*', '', src, flags=re.S)


def inject(src, fn):
    src = strip_dark_extra(src)
    src = clean_body_tag(src)
    src, title = page_title(src)
    nav = nav_for(fn)
    mnav = '\n  '.join('<a href="%s">%s</a>' % (h, l) for h, l in NAV)
    shell = ('<!--lh-shell-->\n' + CHROME % (nav, mnav) +
             '\n<div class="lh-hero"><div class="lh-wrap in">\n  ' + MARK +
             '\n  <div class="lh-lock"><span class="ln"></span><span><b>اجرو تيك جروب</b><i>AGROTECH GROUP</i></span><span class="ln"></span></div>\n  <h1 class="lh-title">' +
             esc(title) + '</h1>\n</div></div>\n<!--/lh-shell-->')
    i = src.lower().find('<body')
    if i < 0:
        return src
    j = src.find('>', i) + 1
    src = src[:j] + '\n' + shell + src[j:]
    k = src.lower().rfind('</body>')
    if k > 0:
        head, tail = src[:k], src[k:]
        for tag in ('details', 'div'):
            n = len(re.findall(r'<%s\b' % tag, head)) - len(re.findall(r'</%s>' % tag, head))
            if n > 0:
                head += '</%s>' % tag * n
        src = head + '<!--lh-shell-->' + FOOTER + '<!--/lh-shell-->\n' + tail
    # css + reset last in head
    h = src.lower().find('</head>')
    if h > 0:
        src = src[:h] + '<link rel="stylesheet" href="css/light-h.css?v=1">\n' + RESET + '\n' + src[h:]
    return src


def unskin(src):
    return re.sub(r'<!--lh-shell-->.*?<!--/lh-shell-->\s*', '', src, flags=re.S)


def process_html(path):
    with io.open(path, encoding='utf-8') as f:
        src = f.read()
    base = unskin(src)
    out = inject(fix_style_attrs(fix_css(base)), os.path.basename(path))
    if out != src:
        with io.open(path, 'w', encoding='utf-8') as f:
            f.write(out)
        return True
    return False


def process_css(path):
    with io.open(path, encoding='utf-8') as f:
        src = f.read()
    out = fix_css(src)
    if out != src:
        with io.open(path, 'w', encoding='utf-8') as f:
            f.write(out)
        return True
    return False


def process_js(path):
    with io.open(path, encoding='utf-8') as f:
        src = f.read()

    def repl(m):
        return m.group(1) + map_bg(m.group(2))
    out = re.sub(r'(background(?:-color)?\s*:\s*)([^;"\'}]+)', repl, src)
    out = re.sub(r'(color\s*:\s*)([^;"\'}]+)', lambda m: m.group(1) + map_fg(m.group(2)), out)
    if out != src:
        with io.open(path, 'w', encoding='utf-8') as f:
            f.write(out)
        return True
    return False


def _skip(path):
    b = os.path.basename(path)
    return (b == 'preview-h.html' or b.startswith('preview-') or b.startswith('_chk')
            or b.startswith('_sim') or b.startswith('_'))


if __name__ == '__main__':
    expanded = []
    for a in sys.argv[1:]:
        expanded.extend(sorted(glob.glob(a)) if any(c in a for c in '*?[') else [a])
    paths = [p for p in expanded if not _skip(p)]
    n = 0
    for p in paths:
        if p.endswith('.html'):
            n += 1 if process_html(p) else 0
        elif p.endswith('.css'):
            n += 1 if process_css(p) else 0
        elif p.endswith('.js'):
            n += 1 if process_js(p) else 0
    print('light skin:', n, 'of', len(paths))
