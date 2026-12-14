# -*- coding: utf-8 -*-
"""يحط كروت نقص العناصر الجديدة في amrad.html (شبكة deficiency) وفي صفحة المحصول."""
import io, json, os, re, glob

ROOT = os.path.dirname(os.path.abspath(__file__))
cards = json.load(io.open('/tmp/newcards.json', encoding='utf-8'))


def esc(s):
    return (s or '').replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def block(c, fam, color='#0b2e22'):
    hh = 'h3' if fam == 'fg' else 'h4'
    media = ''
    if c.get('images'):
        btns = ''.join('<button type="button"%s data-full="%s" aria-label="تكبير الصورة"><img src="%s" alt="%s"></button>'
                       % (' class="am-z"' if fam == 'am' else '', i, i, esc(c['name'])) for i in c['images'])
        media = '<div class="%s-media">%s</div>' % (fam, btns)
    srch = '<p class="%s-src">%s</p>' % (fam, esc(c['img_src'])) if c.get('img_src') else ''
    b = []
    b.append('<h2>%s</h2>' % esc(c['name']) if fam == 'fg' else '<h3>%s</h3>' % esc(c['name']))
    b.append('<div class="%s-meta"><span class="%s-b%s" style="background:%s%s">%s</span>'
             '<span class="%s-b k">%s</span></div>'
             % (fam, fam, 'adge crop' if fam == 'fg' else '', color, '' if fam == 'fg' else ';color:#fff', esc(c['crop']), fam, esc(c['kind'])))
    if c.get('en') and fam == 'fg':
        b.append('<p class="fg-en" style="font-size:12px;color:#5a6b62;margin:2px 0 6px">%s</p>' % esc(c['en']))
    if c.get('symptoms'):
        b.append('<%s>الأعراض</%s><p>%s</p>' % (hh, hh, esc(c['symptoms'])))
    if c.get('fruit'):
        b.append('<%s>على الثمرة</%s><p>%s</p>' % (hh, hh, esc(c['fruit'])))
    if c.get('diff'):
        b.append('<%s>الفرق عن الشبيه</%s><p>%s</p>' % (hh, hh, esc(c['diff'])))
    if c.get('control'):
        b.append('<%s>المكافحة</%s><p>%s</p>' % (hh, hh, esc(c['control'])))
    mats = [m for m in (c.get('materials') or []) if isinstance(m, dict)]
    if mats:
        cls = 'fg-table' if fam == 'fg' else 'am-t'
        rows = ''.join('<tr><td>%s</td><td>%s</td><td>%s</td></tr>'
                       % (esc(m.get('name', '')), esc(m.get('content', '')), esc(m.get('use', ''))) for m in mats)
        b.append('<%s>المواد المضافة</%s><table class="%s"><thead><tr><th>الاسم</th><th>المحتوى</th><th>الاستخدام</th></tr></thead><tbody>%s</tbody></table>'
                 % (hh, hh, cls, rows))
    if c.get('note'):
        b.append('<p class="%s-note">%s</p>' % (fam, esc(c['note'])))
    body = '<div class="%s-body">%s</div>' % (fam, ''.join(b))
    if fam == 'fg':
        return '<article class="fg-card" data-name="%s" data-crop="%s">%s%s%s</article>' % (esc(c['name']), esc(c['crop']), media, srch, body)
    return '<article class="am-card" data-name="%s">%s%s%s</article>' % (esc(c['name']), media, srch, body)


# ---------- amrad.html ----------
p = os.path.join(ROOT, 'amrad.html')
h = io.open(p, encoding='utf-8').read()
added = 0
blocks = []
for c in cards:
    if 'data-name="%s"' % c['name'] in h:
        continue
    blocks.append(block(c, 'fg'))
    added += 1
if blocks:
    i = h.find('<div class="am-kind" data-sec="deficiency">')
    grid = h.find('<div class="am-grid">', i)
    end = h.find('</div></div></section>', grid)
    h = h[:end] + ''.join(blocks) + h[end:]
    # تحديث عدّاد العنوان
    n_total = len(re.findall(r'<article class="fg-card"', h[grid:end + len(''.join(blocks))]))
    h = re.sub(r'(<h2 class="am-sech">نقص العناصر <span>\()\d+', r'\g<1>%d' % n_total, h, count=1)
io.open(p, 'w', encoding='utf-8').write(h)
print('amrad.html: deficiency cards added', added)

# ---------- crop pages ----------
crop2page = {}
for f in glob.glob(os.path.join(ROOT, 'amrad-crop-*.html')):
    s = io.open(f, encoding='utf-8').read()
    m = re.search(r'<span class="am-b"[^>]*>([^<]+)</span>', s)
    if m:
        crop2page.setdefault(m.group(1).strip(), f)
    m2 = re.search(r'<span class="am-b"[^>]*style="background:(#[0-9a-fA-F]{3,6})', s)
    if m and m2:
        crop2page.setdefault('__color__' + m.group(1).strip(), m2.group(1))
print('crop pages mapped', len([k for k in crop2page if not k.startswith('__color__')]))
bypage = {}
for c in cards:
    f = crop2page.get(c['crop'])
    if f:
        bypage.setdefault(f, []).append(c)
total_crop = 0
for f, cs in bypage.items():
    s = io.open(f, encoding='utf-8').read()
    newb = []
    for c in cs:
        if 'data-name="%s"' % c['name'] in s:
            continue
        newb.append(block(c, 'am', crop2page.get('__color__' + c['crop'], '#0b2e22')))
    if not newb:
        continue
    m = re.search(r'<h3 class="am-sec-h">نقص العناصر <span>\((\d+)\)</span></h3>', s)
    if m:
        start = m.end()
        nxt = s.find('<h3 class="am-sec-h">', start)
        endmark = s.find('<!-- amrad-crop-', start)
        bound = min([x for x in (nxt, endmark) if x > 0] or [len(s)])
        last = s.rfind('</article>', start, bound)
        if last > 0:
            ins = last + len('</article>')
            s = s[:ins] + ''.join(newb) + s[ins:]
            s = s.replace(m.group(0), '<h3 class="am-sec-h">نقص العناصر <span>(%d)</span></h3>' % (int(m.group(1)) + len(newb)), 1)
            io.open(f, 'w', encoding='utf-8').write(s)
            total_crop += len(newb)
print('crop pages cards added', total_crop, 'in', len(bypage), 'pages')
