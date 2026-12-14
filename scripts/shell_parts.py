# -*- coding: utf-8 -*-
"""Reference header/footer for the new design shell (extracted from shop-categories.html).
Used by scripts/inject_shell.py. Do not hand-edit the strings; regenerate with scripts/make_shell_parts.py."""
import io, os
HERE = os.path.dirname(os.path.abspath(__file__))
def _read(name):
    with io.open(os.path.join(HERE, 'shell', name), encoding='utf-8') as f:
        return f.read()
HEADER = _read('header.html')
FOOTER = _read('footer.html')
CSS_LINK = '<link rel="stylesheet" href="shop.css">\n<link rel="stylesheet" href="shell.css?v=1">'
