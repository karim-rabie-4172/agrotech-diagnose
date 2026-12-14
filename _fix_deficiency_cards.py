# -*- coding: utf-8 -*-
"""يعيد بناء كروت نقص العناصر (المحصولية) بالحقول الكاملة: على الثمرة، الفرق عن الشبيه، جدول المواد المضافة، وسطر مصدر واحد."""
import io, json, os, re, glob

ROOT = os.path.dirname(os.path.abspath(__file__))
d = json.load(io.open(os.path.join(ROOT, 'data', 'amrad.json'), encoding='utf-8'))
sec = [s for s in d['sections'] if 'نقص' in (s.get('title') or '')][0]
target = {c['name']: c for c in sec['cards'] if c['crop'] != 'كل المحاصيل'}

CARD = re.compile(r'(<article class="(fg-card|am-card)" data-name="([^"]+)"[^>]*>)(.*?)</article>', re.S)


def esc(s):
    return (s or '').replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def build(kind, c, inner):
    fam = 'fg' if kind == 'fg-card' else 'am'
    hh = 'h3' if fam == 'fg' else 'h4'
    media = re.search(r'<div class="%s-media">.*?</div>' % fam, inner, re.S)
    srcs = re.findall(r'<p class="%s-src">(.*?)</p>' % fam, inner, re.S)
    meta = re.search(r'<div class="%s-meta">.*?</div>' % fam, inner, re.S)
    out = []
    if media:
        out.append(media.group(0))
    if srcs:
        out.append('<p class="%s-src">%s</p>' % (fam, srcs[0]))
    b = []
    b.append('<h2>%s</h2>' % esc(c['name']) if fam == 'fg' else '<h3>%s</h3>' % esc(c['name']))
    if meta:
        b.append(meta.group(0))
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
    out.append('<div class="%s-body">%s</div>' % (fam, ''.join(b)))
    return ''.join(out)


files = ['amrad.html'] + sorted(os.path.basename(p) for p in glob.glob(os.path.join(ROOT, 'amrad-crop-*.html')))
total = 0
for fn in files:
    p = os.path.join(ROOT, fn)
    h = io.open(p, encoding='utf-8').read()
    cnt = [0]

    def rep(m):
        open_tag, kind, name, inner = m.group(1), m.group(2), m.group(3), m.group(4)
        c = target.get(name)
        if not c:
            return m.group(0)
        cnt[0] += 1
        return open_tag + build(kind, c, inner) + '</article>'

    h2 = CARD.sub(rep, h)
    if h2 != h:
        io.open(p, 'w', encoding='utf-8').write(h2)
        print(fn, 'cards rebuilt', cnt[0])
        total += cnt[0]
print('total rebuilt', total, 'of', len(target))
