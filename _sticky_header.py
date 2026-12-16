# -*- coding: utf-8 -*-
"""Keep the header (all its bars) pinned while scrolling, on every page."""
import io, os, sys

ROOT = sys.argv[1] if len(sys.argv) > 1 else '.'
SKIP_PREFIX = ('_', 'index_prev_design', 'crop-preview', 'gallery-old')
SKIP_NAMES = {'offline.html', '404.html'}

CSS = """
/* شريط بحث واحد بس: نشيل صناديق البحث اللي جوه الصفحات */
form.csearch,.csearch,.page-search,.qsearch,.dsearch,.lib-search{display:none!important}
/* هيدر ثابت في كل الصفحات */
header.hd,header.hd-v3,.hd{position:sticky;top:0;z-index:120}
.hd .wrap,.hd-top,.hd-nav,.row{position:relative}
@media(max-width:600px){header.hd,header.hd-v3,.hd{position:sticky;top:0}}
"""


def process(path):
    try:
        t = io.open(path, encoding='utf-8').read()
    except Exception:
        return 0
    if 'هيدر ثابت في كل الصفحات' in t or '<header' not in t or '</head>' not in t:
        return 0
    t = t.replace('</head>', '<style>%s</style></head>' % CSS, 1)
    io.open(path, 'w', encoding='utf-8').write(t)
    return 1


def main():
    root = os.path.abspath(ROOT)
    pages = fixed = 0
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in ('.git', '_site', 'node_modules', 'scripts', '_queue')]
        for fn in sorted(filenames):
            if not fn.endswith('.html') or fn in SKIP_NAMES or fn.startswith(SKIP_PREFIX):
                continue
            pages += 1
            fixed += process(os.path.join(dirpath, fn))
    print('sticky header: %d/%d pages' % (fixed, pages))


if __name__ == '__main__':
    main()
    # Restore the standalone crop directory after the shared page transforms.
    if os.path.abspath(ROOT) == os.getcwd() and os.path.isfile("_build_crops_pro.py"):
        import runpy
        runpy.run_path("_build_crops_pro.py", run_name="__main__")
    # These standalone previews already use the compact reference shell.
    # Keep all upstream transforms for the original pages unchanged.
    if os.path.abspath(ROOT) == os.getcwd() and os.path.isdir(".git"):
        import subprocess
        from pathlib import Path
        for name in ("amrad-pro.html", "actives-pro.html", "library-pro.html"):
            if Path(name).is_file():
                source = subprocess.check_output(["git", "show", f"HEAD:{name}"])
                Path(name).write_bytes(source)
