# -*- coding: utf-8 -*-
import glob, re
PAT = re.compile(r'<div class="sl-row"><div class="sl-main"><b>(.*?)</b><span class="sl-meta">(.*?)</span>(<a[^>]*>.*?</a>)?</div></div>', re.S)
CSS = """<style id="sl-rows-css">
.ct-row.sl-row{display:block!important;padding:0!important;margin:0 0 9px}
.ct-row.sl-row .sl-meta{display:block;color:#31423a!important;font-size:13px;line-height:1.9;margin:0}
.ct-row.sl-row .faq-link{display:inline-block;margin-top:8px;text-decoration:none;color:#14503a!important;font-weight:800;font-size:12.5px;padding:6px 12px}
</style>"""
n = 0
for f in sorted(glob.glob('*.html')):
    if f.startswith('_') or f.startswith('sample'):
        continue
    h = open(f, encoding='utf-8').read()
    if 'sl-meta' not in h or '</head>' not in h:
        continue
    def repl(m):
        t, d, a = m.group(1), m.group(2), m.group(3) or ''
        sub = re.sub(r'<[^>]+>', '', d).strip()
        sub = sub[:70] + ('…' if len(sub) > 70 else '')
        return ('<details class="ct-row sl-row"><summary class="ct-sum">'
                '<span class="ct-t"><b>%s</b><i>%s</i></span><span class="ct-tog" aria-hidden="true"></span></summary>'
                '<div class="ct-body"><span class="sl-meta">%s</span>%s</div></details>' % (t, sub, d, a))
    h2, c = PAT.subn(repl, h)
    if not c:
        continue
    h2 = h2.replace('</head>', CSS + '</head>', 1)
    open(f, 'w', encoding='utf-8').write(h2)
    n += c
print('sl rows', n)
