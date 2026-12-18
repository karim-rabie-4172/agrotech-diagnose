# -*- coding: utf-8 -*-
"""Lighten the crop pages inside the 40: one line of text per card (<=90 chars),
no extra photo strip, and cards past the first 12 folded into a <details>.
Card count per page never changes - nothing is dropped, only folded."""
import io, re, glob, os

OUT = '/downloads/hv2/preview2/b'
CROP_PAGES = ['crop-maize', 'crop-cotton', 'crop-eggplant', 'crop-faba', 'crop-onion', 'crop-pepper',
              'crop-rice', 'crop-strawberry', 'crop-olive', 'crop-sugarbeet', 'crop-guava',
              'crop-datepalm', 'crop-pomegranate', 'crop-sugarcane', 'tomato-diseases',
              'potato-diseases', 'wheat-diseases', 'citrus-diseases', 'cucumber-diseases',
              'grape-diseases', 'mango-diseases']
VISIBLE = 12


def clean(t):
    return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', t or '')).strip()


def short(txt, n=90):
    t = clean(txt)
    if len(t) <= n:
        return t
    return t[:n].rsplit(' ', 1)[0].rstrip('،.,؛') + '…'


def lighten_article(a):
    name = re.search(r'<h3[^>]*>(.*?)</h3>', a, re.S)
    para = re.search(r'<p[^>]*>(.*?)</p>', a, re.S)
    thumb = re.search(r'<div class="thumb">.*?</div>', a, re.S)
    if not name:
        return a, False
    body = '<div class="body"><h3 class="ed">%s</h3>' % name.group(1)
    if para:
        body += '<p class="ed">%s</p>' % short(para.group(1))
    body += '</div>'
    new = '<article class="card">%s%s</article>' % (thumb.group(0) if thumb else '', body)
    return new, (new != a)


report = []
for page in CROP_PAGES:
    p = OUT + '/' + page + '.html'
    if not os.path.exists(p):
        report.append((page, 'MISSING', 0, 0, 0))
        continue
    s = io.open(p, encoding='utf-8').read()
    before = len(s)
    start = s.find('<div class="cards">')
    if start < 0:
        report.append((page, 'no cards block', 0, 0, 0))
        continue
    tail_marker = min([x for x in (s.find('<div class="tips"', start), s.find('<div class="prevnext"', start),
                                   s.find('</section>', start)) if x > 0])
    block = s[start:tail_marker]
    inner = block[len('<div class="cards">'):]
    inner = inner.rstrip()
    assert inner.endswith('</div>'), page
    inner = inner[:-len('</div>')]
    arts = re.findall(r'<article class="card">.*?</article>', inner, re.S)
    n_before = len(arts)
    arts = [lighten_article(a)[0] for a in arts]
    if len(arts) <= VISIBLE:
        newblock = '<div class="cards">' + ''.join(arts) + '</div>'
    else:
        newblock = ('<div class="cards">' + ''.join(arts[:VISIBLE]) + '</div>'
                    '<details class="more"><summary>اعرض باقي الكروت (%s)</summary><div class="cards">'
                    % str(len(arts) - VISIBLE).translate(str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩'))
                    + ''.join(arts[VISIBLE:]) + '</div></details>')
    s = s[:start] + newblock + s[tail_marker:]
    io.open(p, 'w', encoding='utf-8').write(s)
    report.append((page, 'ok', n_before, len(re.findall(r'<article class="card">', s)), before - len(s)))

print('%-20s %-6s %5s %5s %8s' % ('page', 'state', 'cards', 'after', 'bytes -'))
for r in report:
    print('%-20s %-6s %5s %5s %8s' % r)
print('total bytes saved:', sum(r[4] for r in report if isinstance(r[4], int)))
