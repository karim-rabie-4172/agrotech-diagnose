#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ثيم غامق للصفحات الداخلية المولّدة (crop-*.html / disease-*.html ...).

إعادة تلوين على مستوى الملف كله:
- الخلفيات الفاتحة (بما فيها متغيرات --t-*) تبقى غامقة.
- النصوص الغامقة على خلفية فاتحة تبقى فاتحة.
- الأكسنت (أحمر/ذهبي) مبيتغيّرش.
idempotent. الاستخدام: python3 _apply_inner_dark.py crop-*.html
"""
import io
import re
import sys

# خلفيات فاتحة -> غامقة
BG = [
    ('#ffffff', '#12241b'), ('#fff', '#12241b'), ('#fefefe', '#12241b'),
    ('#eef3ea', '#0f1d16'), ('#eef3ee', '#0f1d16'), ('#f2f7ef', '#0f1d16'),
    ('#f7f4ec', '#0d1a13'), ('#f4f1e6', '#0d1a13'), ('#f6f6f2', '#0d1a13'),
    ('#faf7f0', '#0d1a13'), ('#fdf6e9', '#0f1d16'), ('#fbf3ea', '#0a1410'),
    ('#fffaf4', '#0f1d16'), ('#fbe9d6', '#14231b'),
    ('#e6e0cf', '#1a2b22'), ('#dcd7c6', '#1a2b22'), ('#efe9d8', '#1a2b22'),
    ('#dbe6db', '#1b2d24'), ('#e3ebdd', '#1b2d24'), ('#e8eee2', '#1b2d24'),
    ('#e3e0d3', '#1b2d24'), ('#f4e4b6', '#1f2a1a'), ('#def', '#12241b'),
]
# نصوص غامقة -> فاتحة
FG = [
    ('#2c5a48', '#cfe0d4'), ('#33463b', '#dfe9e0'), ('#4d3d36', '#d8cbb8'),
    ('#6b7a70', '#a9bcae'), ('#14503a', '#cfe0d4'), ('#7b6a62', '#a9bcae'),
    ('#8a6d00', '#e6d3a3'), ('#946f10', '#e6d3a3'), ('#7a4a12', '#e6d3a3'),
    ('#8a4b1e', '#e6c9a3'), ('#1f4d2e', '#cfe0d4'), ('#2a1d18', '#e8f0e9'),
    ('#561913', '#c9a961'), ('#0b2e22', '#08110c'), ('#c0392b', '#e0745f'), ('#a93226', '#e0745f'),
]

def _lum(h):
    h = h.lstrip('#')
    if len(h) == 3:
        h = ''.join(c * 2 for c in h)
    if len(h) != 6:
        return None
    try:
        r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    except ValueError:
        return None
    return (0.2126 * r + 0.7152 * g + 0.0722 * b) / 255.0, r, g, b


def _bg_auto(val):
    def repl(m):
        h = m.group(0)
        v = _lum(h)
        if v and v[0] > 0.80:
            return '#12241b'
        return h
    return re.sub(r'#[0-9a-fA-F]{3,6}', repl, val)

BG_PROPS = r'(?:background|background-color|--t-[a-z-]+)'
FG_PROPS = r'(?:color|--t-ink|--t-muted|--t-green|--t-dark|--t-red)'
BD_PROPS = r'(?:border|border-color|border-top|border-bottom|border-left|border-right)'


def sub_props(css, props, table):
    pat = re.compile(r'(' + props + r')\s*:\s*([^;{}"]+)', re.I)

    def repl(m):
        val = m.group(2)
        for a, b in table:
            val = re.sub(a + r'(?![0-9a-f])', b, val, flags=re.I)
        if props == BG_PROPS:
            val = _bg_auto(val)
        return m.group(1) + ':' + val

    return pat.sub(repl, css)


def fix(css):
    css = sub_props(css, BG_PROPS, BG)
    css = sub_props(css, FG_PROPS, FG)
    css = sub_props(css, BD_PROPS, BG)
    return css



EXTRA = """<style id="ag-dark-inner">
.t-cats-row button[aria-pressed="true"]{background:#c9a961!important;border-color:#c9a961!important;color:#08110c!important}
.t-cats-row button[aria-pressed="true"] i{background:#08110c!important;color:#e6d3a3!important}
.t-fold>summary,.t-pest summary{color:#e8f0e9!important}
[style*="background:#fff"],[style*="background: #fff"],[style*="background:#ffffff"],[style*="background: rgb(255"],[style*="rgb(255, 255, 255)"],[style*="background-color:#fff"]{background:#12241b!important;color:#e8f0e9!important}
[style*="background:#fff"] *,[style*="background: #fff"] *{color:#e8f0e9!important}
</style>"""


def inject(path, src):
    if 'id="ag-dark-inner"' in src:
        return src
    i = src.lower().find('</head>')
    if i < 0:
        return src
    return src[:i] + EXTRA + src[i:]

def process(path):
    with io.open(path, encoding='utf-8') as f:
        src = f.read()
    out = inject(path, fix(src))
    if out != src:
        with io.open(path, 'w', encoding='utf-8') as f:
            f.write(out)
        return True
    return False


if __name__ == '__main__':
    n = sum(1 for p in sys.argv[1:] if process(p))
    print('themed:', n, 'of', len(sys.argv) - 1)
