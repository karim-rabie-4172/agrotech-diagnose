#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v2: ثيم غامق للصفحات الداخلية + الملفات المشتركة (styles.css).

- خلفيات فاتحة (لمعان > 0.80) → غامق.
- نصوص غامقة/باهتة (لمعان < 0.60 وتشبّع < 55) → فاتح.
- أكسنت غامق مشبّع → ذهبي لو دافي، أحمر فاتح لو أحمر.
- حدود فاتحة → حدود غامقة.
- متغيرات CSS (--x): الفاتح جدًا → غامق، الغامق جدًا → فاتح، الوسط سيبه.
idempotent. الاستخدام: python3 _apply_inner_dark2.py styles.css disease-*.html
"""
import io
import re
import sys

BG_PROPS = r'(?:background|background-color|background-image)'
FG_PROPS = r'(?:color|fill|stroke)'
BD_PROPS = r'(?:border|border-color|border-top|border-bottom|border-left|border-right|outline-color)'
VAR_PROPS = r'(?:--[a-zA-Z][a-zA-Z0-9-]*)'

PANEL = '#12241b'
PANEL2 = '#0f1d16'
TEXT = '#e8f0e9'
GOLD = '#e6d3a3'
RED = '#e0745f'
LINE = '#22352b'

HEX = re.compile(r'#[0-9a-fA-F]{3,6}')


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


RGBA_W = re.compile(r'rgba?\(\s*255\s*,\s*255\s*,\s*255\s*(?:,\s*([0-9.]+)\s*)?\)', re.I)


def map_bg(val):
    def _rw(m):
        a = m.group(1)
        return 'rgba(18,36,27,%s)' % a if a is not None else '#12241b'
    val = RGBA_W.sub(_rw, val)
    def repl(m):
        v = lum_sat(m.group(0))
        if not v:
            return m.group(0)
        lum = v[0]
        return PANEL if lum > 0.80 else m.group(0)
    return HEX.sub(repl, val)


def map_fg(val):
    def repl(m):
        v = lum_sat(m.group(0))
        if not v:
            return m.group(0)
        lum, sat, r, g, b = v
        if lum < 0.60 and sat < 55:
            return TEXT
        if lum < 0.45:
            return GOLD if (r >= g >= b) else RED
        return m.group(0)
    return HEX.sub(repl, val)


def map_bd(val):
    def repl(m):
        v = lum_sat(m.group(0))
        if not v:
            return m.group(0)
        return LINE if v[0] > 0.78 else m.group(0)
    return HEX.sub(repl, val)


def map_var(val):
    def repl(m):
        v = lum_sat(m.group(0))
        if not v:
            return m.group(0)
        lum = v[0]
        if lum > 0.85:
            return PANEL2
        if lum < 0.50:
            return TEXT
        return m.group(0)
    return HEX.sub(repl, val)


def fix(css):
    out = []
    pos = 0
    for m in re.finditer(r'([-a-zA-Z][-a-zA-Z0-9]*)\s*:\s*([^;{}"]+)', css):
        prop = m.group(1).lower()
        val = m.group(2)
        if prop.startswith('--'):
            val = map_var(val)
        elif prop.startswith('background'):
            val = map_bg(val)
        elif prop in ('color', 'fill', 'stroke'):
            val = map_fg(val)
        elif prop.startswith('border') or prop.endswith('-color'):
            val = map_bd(val)
        out.append(css[pos:m.start()])
        out.append(m.group(1) + ':' + val)
        pos = m.end()
    out.append(css[pos:])
    return ''.join(out)




EXTRA = """<style id="ag-dark-inner2">
body{background:#0a1410!important;color:#e8f0e9!important}
[style*="#fff"],[style*="#FFF"],[style*="rgb(255, 255, 255)"],[style*="rgb(255,255,255)"],[style*="#f7f4ec"],[style*="#f4f6f4"],[style*="#f3f8f2"],[style*="#fbf8f1"],[style*="rgba(255, 255, 255"],[style*="rgba(255,255,255"]{background:#12241b!important}
input::placeholder,textarea::placeholder{color:#a9bcae!important}
input[type="search"],input[type="text"]{color:#e8f0e9!important}
</style>"""


def inject(src):
    if 'id="ag-dark-inner2"' in src:
        return src
    i = src.lower().find('</head>')
    if i < 0:
        return src
    return src[:i] + EXTRA + src[i:]

def process(path):
    with io.open(path, encoding='utf-8') as f:
        src = f.read()
    out = inject(fix(src))
    if out != src:
        with io.open(path, 'w', encoding='utf-8') as f:
            f.write(out)
        return True
    return False




def fix_js(src):
    """في ملفات JS: نلمّس خلفيات فاتحة بس، من غير ما نلمس الألوان التانية."""
    def repl(m):
        return m.group(1) + map_bg(m.group(2))
    src = re.sub(r'(background(?:-color)?\s*:\s*)([^;"\'}]+)', repl, src)
    src = RGBA_W.sub(lambda m: 'rgba(18,36,27,%s)' % (m.group(1) or '1'), src)
    return src


def process_js(path):
    with io.open(path, encoding='utf-8') as f:
        src = f.read()
    out = fix_js(src)
    if out != src:
        with io.open(path, 'w', encoding='utf-8') as f:
            f.write(out)
        return True
    return False

def _skip(path):
    import os
    b = os.path.basename(path)
    return b == 'index.html' or b.startswith('preview-') or b.startswith('_chk') or b.startswith('_sim')


if __name__ == '__main__':
    import glob as _glob
    expanded = []
    for a in sys.argv[1:]:
        expanded.extend(sorted(_glob.glob(a)) if any(c in a for c in '*?[') else [a])
    paths = [p for p in expanded if not _skip(p)]
    n = sum(1 for p in paths if (process_js(p) if p.endswith('.js') else process(p)))
    print('themed:', n, 'of', len(paths))
