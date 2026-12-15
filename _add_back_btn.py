# -*- coding: utf-8 -*-
"""Add a light "back" button under the logo in the header of every page.
Idempotent. Usage: python3 _add_back_btn.py [root_dir]
"""
import io, os, re, sys

ROOT = sys.argv[1] if len(sys.argv) > 1 else '.'
SKIP_PREFIX = ('_', 'index_prev_design', 'crop-preview', 'gallery-old')
SKIP_NAMES = {'offline.html', '404.html'}

BTN = ('<button type="button" class="agback" aria-label="رجوع للصفحة السابقة">'
       '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" '
       'stroke-linecap="round" stroke-linejoin="round"><path d="m9 6 6 6-6 6"/></svg>'
       '<span>رجوع</span></button>')

CSS = """
.agback{display:inline-flex;align-items:center;gap:5px;height:30px;padding:0 11px;margin:0 8px 0 0;border:1px solid rgba(30,70,32,.16);border-radius:999px;background:rgba(255,255,255,.92);color:#2A5C2C;font:inherit;font-size:12px;font-weight:800;cursor:pointer;line-height:1;flex:0 0 auto;transition:background .16s,border-color .16s,color .16s}
.agback:hover,.agback:focus-visible{background:#F4F9EE;border-color:#C9D8BE;color:#1E4620;outline:none}
.agback svg{width:13px;height:13px}
.hd-clear .agback,.hd-hero .agback,.hd-trans .agback{background:rgba(255,255,255,.92)}
@media(max-width:600px){.agback{height:28px;padding:0 9px;font-size:11.5px;margin-left:2px}}
"""

JS = """
<script>
(function(){
  document.addEventListener('click',function(e){
    var b=e.target.closest('.agback'); if(!b) return;
    e.preventDefault();
    if(history.length>1){history.back();}
    else{location.href='index.html';}
  });
})();
</script>
"""


def process(path):
    try:
        t = io.open(path, encoding='utf-8').read()
    except Exception:
        return None
    if 'class="agback"' in t or '<header' not in t:
        return 0
    m = re.search(r'<header\b.*?</header>', t, re.S)
    if not m:
        return 0
    head = m.group(0)
    for anchor in ('<div class="hd-top">', '<div class="row">', '<div class="wrap">'):
        if anchor in head:
            new_head = head.replace(anchor, anchor + BTN, 1)
            break
    else:
        new_head = re.sub(r'(<header\b[^>]*>)', r'\1' + BTN, head, count=1)
    t = t.replace(head, new_head, 1)
    if '</head>' in t and '.agback{' not in t:
        t = t.replace('</head>', '<style>%s</style></head>' % CSS, 1)
    if '</body>' in t and "'closest('.agback')'" not in t:
        t = t.replace('</body>', JS + '</body>', 1)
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
            if process(os.path.join(dirpath, fn)):
                fixed += 1
    print('back button: %d/%d pages' % (fixed, pages))


if __name__ == '__main__':
    main()
