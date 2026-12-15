# -*- coding: utf-8 -*-
"""Make sure every page that uses the v3 header links the shell stylesheets.
Idempotent. Usage: python3 _ensure_shell_css.py [root_dir]
"""
import io, os, re, sys

ROOT = sys.argv[1] if len(sys.argv) > 1 else '.'
SHELL = ['shell-fix.css', 'home-header-v3.css', 'shell.css', 'hd-clear.css']
SKIP_PREFIX = ('_', 'index_prev_design')


def prefix_for(path):
    rel = os.path.relpath(path, ROOT)
    depth = rel.count(os.sep)
    return '../' * depth


def process(path, root):
    try:
        t = io.open(path, encoding='utf-8').read()
    except Exception:
        return None
    if 'hd-v3' not in t:
        return None
    # بعض الصفحات المولّدة فيها <head> من غير </head> — نقفلها الأول
    if '</head>' not in t:
        cut = t.find('<body')
        if cut < 0:
            cut = t.find('<header')
        if cut < 0:
            return None
        t = t[:cut] + '</head>' + t[cut:]
    have = {h.split('?')[0].split('/')[-1] for h in re.findall(r'href="([^"]+\.css[^"]*)"', t)}
    missing = [f for f in SHELL if f not in have]
    if not missing:
        return 0
    pre = prefix_for(path) if path.startswith(root) else ''
    if path.startswith(os.path.join(root, 'preview')):
        pre = '../'
    links = ''.join('<link rel="stylesheet" href="%s%s">' % (pre, f) for f in missing)
    t = t.replace('</head>', links + '</head>', 1)
    io.open(path, 'w', encoding='utf-8').write(t)
    return len(missing)


def main():
    root = os.path.abspath(ROOT)
    pages = fixed = 0
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in ('.git', '_site', 'node_modules', 'scripts', '_queue')]
        for fn in sorted(filenames):
            if not fn.endswith('.html') or fn.startswith(SKIP_PREFIX):
                continue
            p = os.path.join(dirpath, fn)
            r = process(p, root)
            if r is None:
                continue
            pages += 1
            if r:
                fixed += 1
    print('shell css: %d pages fixed out of %d pages with the v3 header' % (fixed, pages))


if __name__ == '__main__':
    main()
