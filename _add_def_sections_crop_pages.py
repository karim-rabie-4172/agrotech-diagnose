# -*- coding: utf-8 -*-
"""يضيف قسم «نقص العناصر» لصفحات المحاصيل اللي مفيهاش القسم، ويحط كروت الباكدج."""
import io, json, os, re, glob

ROOT = os.path.dirname(os.path.abspath(__file__))
cards = json.load(io.open('/tmp/newcards.json', encoding='utf-8'))
import importlib.util
spec = importlib.util.spec_from_file_location('ins', os.path.join(ROOT, '_insert_deficiency_cards.py'))

def esc(s):
    return (s or '').replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')

def block(c, color):
    fam = 'am'
    hh = 'h4'
    media = ''
    if c.get('images'):
        btns = ''.join('<button type="button" class="am-z" data-full="%s" aria-label="تكبير الصورة"><img src="%s" alt="%s"></button>'
                       % (i, i, esc(c['name'])) for i in c['images'])
        media = '<div class="am-media">%s</div>' % btns
    srch = '<p class="am-src">%s</p>' % esc(c['img_src']) if c.get('img_src') else ''
    b = ['<h3>%s</h3>' % esc(c['name']),
         '<div class="am-meta"><span class="am-b" style="background:%s;color:#fff">%s</span><span class="am-b k">%s</span></div>'
         % (color, esc(c['crop']), esc(c['kind']))]
    if c.get('symptoms'):
        b.append('<h4>الأعراض</h4><p>%s</p>' % esc(c['symptoms']))
    if c.get('fruit'):
        b.append('<h4>على الثمرة</h4><p>%s</p>' % esc(c['fruit']))
    if c.get('diff'):
        b.append('<h4>الفرق عن الشبيه</h4><p>%s</p>' % esc(c['diff']))
    if c.get('control'):
        b.append('<h4>المكافحة</h4><p>%s</p>' % esc(c['control']))
    mats = [m for m in (c.get('materials') or []) if isinstance(m, dict)]
    if mats:
        rows = ''.join('<tr><td>%s</td><td>%s</td><td>%s</td></tr>'
                       % (esc(m.get('name', '')), esc(m.get('content', '')), esc(m.get('use', ''))) for m in mats)
        b.append('<h4>المواد المضافة</h4><table class="am-t"><thead><tr><th>الاسم</th><th>المحتوى</th><th>الاستخدام</th></tr></thead><tbody>%s</tbody></table>' % rows)
    if c.get('note'):
        b.append('<p class="am-note">%s</p>' % esc(c['note']))
    return '<article class="am-card" data-name="%s">%s%s<div class="am-body">%s</div></article>' % (esc(c['name']), media, srch, ''.join(b))

pages = {}
for f in glob.glob(os.path.join(ROOT, 'amrad-crop-*.html')):
    s = io.open(f, encoding='utf-8').read()
    m = re.search(r'<span class="am-b"[^>]*>([^<]+)</span>', s)
    if not m:
        continue
    crop = m.group(1).strip()
    c2 = re.search(r'<span class="am-b"[^>]*style="background:(#[0-9a-fA-F]{3,6})', s)
    pages[crop] = (f, c2.group(1) if c2 else '#0b2e22')

bycrop = {}
for c in cards:
    bycrop.setdefault(c['crop'], []).append(c)

added = 0
for crop, cs in bycrop.items():
    if crop not in pages:
        continue
    f, color = pages[crop]
    s = io.open(f, encoding='utf-8').read()
    newb = [block(c, color) for c in cs if 'data-name="%s"' % c['name'] not in s]
    if not newb:
        continue
    m = re.search(r'<h3 class="am-sec-h">نقص العناصر <span>\((\d+)\)</span></h3><div class="am-grid">', s)
    if m:
        # القسم موجود: نحط في آخره
        start = m.end()
        nxt = s.find('<h3 class="am-sec-h">', start)
        bound = nxt if nxt > 0 else s.find('<!-- amrad-crop-', start)
        if bound < 0:
            bound = len(s)
        last = s.rfind('</article>', start, bound)
        ins = last + len('</article>')
        s = s[:ins] + ''.join(newb) + s[ins:]
        s = s.replace(m.group(0), '<h3 class="am-sec-h">نقص العناصر <span>(%d)</span></h3><div class="am-grid">' % (int(m.group(1)) + len(newb)), 1)
    else:
        key = os.path.basename(f)[len('amrad-crop-'):-len('.html')]
        marker = '<!-- amrad-crop-%s:end -->' % key
        sect = ('<h3 class="am-sec-h">نقص العناصر <span>(%d)</span></h3><div class="am-grid">%s</div>'
                % (len(newb), ''.join(newb)))
        if marker in s:
            s = s.replace(marker, sect + '\n' + marker, 1)
        else:
            s = s + sect
    io.open(f, 'w', encoding='utf-8').write(s)
    added += len(newb)
    print('page', crop, '+', len(newb))
print('total crop-page cards', added)
