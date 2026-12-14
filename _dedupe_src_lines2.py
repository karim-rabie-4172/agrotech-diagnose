# -*- coding: utf-8 -*-
"""يوحّد سطر المصدر جوه كل كارت: سطر واحد بس، بعد آخر صورة، وبيفضّل اللي فيه لينك مصدر."""
import io, re, glob, os
CARD = re.compile(r'<article class="(fg|am)-card".*?</article>', re.S)


def fix_card(card, fam):
    srcpat = re.compile(r'<p class="%s-src">(.*?)</p>' % fam, re.S)
    blocks = srcpat.findall(card)
    if len(blocks) <= 1 and not (blocks and not blocks[0].strip()):
        return card, 0
    def score(t):
        t = t.strip()
        return (1 if 'href' in t else 0, 1 if t else 0, len(t))
    keep = max(blocks, key=score) if blocks else ''
    inner = srcpat.sub('', card)
    # إزالة أي سطر مصدر فاضي أو مكرر
    m = re.match(r'(<article class="%s-card"[^>]*>)(.*)(</article>)$' % fam, inner, re.S)
    if not m:
        return card, 0
    head, body, tail = m.group(1), m.group(2), m.group(3)
    if keep.strip():
        srch = '<p class="%s-src">%s</p>' % (fam, keep)
        media = list(re.finditer(r'<div class="%s-media">.*?</div>' % fam, body, re.S))
        if media:
            pos = media[-1].end()
            body = body[:pos] + srch + body[pos:]
        else:
            body = srch + body
    return head + body + tail, 1


total = 0
files = ['amrad.html'] + [os.path.basename(x) for x in glob.glob('amrad-crop-*.html')] + \
        [os.path.basename(x) for x in glob.glob('crop-*.html')] + \
        [os.path.basename(x) for x in glob.glob('disease-*.html')] + \
        [os.path.basename(x) for x in glob.glob('photos-*.html')]
for p in files:
    if not os.path.exists(p):
        continue
    h = io.open(p, encoding='utf-8').read()
    n = [0]

    def rep(m):
        fam = m.group(1)
        new, changed = fix_card(m.group(0), fam)
        n[0] += changed
        return new

    h2 = CARD.sub(rep, h)
    if h2 != h:
        io.open(p, 'w', encoding='utf-8').write(h2)
        total += n[0]
        print(p, 'cards fixed', n[0])
print('total', total)
