# -*- coding: utf-8 -*-
"""يشيل تكرار سطر المصدر حوالين الصورة: يفضل سطر واحد بعد الصورة."""
import io, re, glob, os
PAT = re.compile(r'<p class="(fg|am)-src">([^<]*)</p>\s*(<div class="\1-media">.*?</div>)\s*(?:<p class="\1-src">([^<]*)</p>)?', re.S)

total = 0
for p in ['amrad.html'] + [os.path.basename(x) for x in glob.glob('amrad-crop-*.html')] + \
         [os.path.basename(x) for x in glob.glob('crop-*.html')] + \
         [os.path.basename(x) for x in glob.glob('disease-*.html')] + \
         [os.path.basename(x) for x in glob.glob('photos-*.html')]:
    if not os.path.exists(p):
        continue
    h = io.open(p, encoding='utf-8').read()
    n = [0]

    def rep(m):
        fam, pre, media, post = m.group(1), (m.group(2) or '').strip(), m.group(3), (m.group(4) or '').strip()
        txt = post or pre
        n[0] += 1
        out = media
        if txt:
            out += '<p class="%s-src">%s</p>' % (fam, txt)
        return out

    h2 = PAT.sub(rep, h)
    if h2 != h:
        io.open(p, 'w', encoding='utf-8').write(h2)
        total += n[0]
        print(p, 'media blocks normalised', n[0])
print('total', total)
