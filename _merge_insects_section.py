# -*- coding: utf-8 -*-
"""دمج قسم «الحشرات والآفات» في الموقع: داتا + صور + تاب + بلوكات كروت لكل محصول."""
import io, json, os, re, shutil

ROOT = os.path.dirname(os.path.abspath(__file__))
SRC = '/tmp/ins/agro-insects'
CROP_FIX = {'الذرة الشامية': 'الذرة'}

ins = json.load(io.open(os.path.join(SRC, 'data-amrad-insects.json'), encoding='utf-8'))
sec = ins['sections'][0]
for c in sec['cards']:
    c['crop'] = CROP_FIX.get(c['crop'], c['crop'])

d = json.load(io.open(os.path.join(ROOT, 'data', 'amrad.json'), encoding='utf-8'))
if not any(s.get('key') == 'insects' for s in d['sections']):
    d['sections'].append(sec)
    json.dump(d, io.open(os.path.join(ROOT, 'data', 'amrad.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('section added:', sec['key'], len(sec['cards']), 'cards')
else:
    print('section already present')

os.makedirs(os.path.join(ROOT, 'images', 'amrad'), exist_ok=True)
n = 0
for f in os.listdir(os.path.join(SRC, 'images', 'amrad')):
    shutil.copy2(os.path.join(SRC, 'images', 'amrad', f), os.path.join(ROOT, 'images', 'amrad', f))
    n += 1
print('images copied', n)

h = io.open(os.path.join(ROOT, 'amrad.html'), encoding='utf-8').read()


def esc(s):
    return (s or '').replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def card_html(c, color):
    media = ''
    ims = [i for i in (c.get('images') or []) if i]
    if ims:
        btns = ''.join('<button type="button" data-full="%s" aria-label="تكبير الصورة"><img src="%s" alt="%s"></button>'
                       % (i, i, esc(c['name'])) for i in ims)
        media = '<div class="fg-media">%s</div>' % btns
    src = '<p class="fg-src">%s</p>' % esc(c.get('img_src')) if c.get('img_src') else ''
    rows = ''
    for a in (c.get('actives') or []):
        rows += '<tr><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>' % (
            esc(a.get('trade')), esc(a.get('actives')), esc(a.get('rate')), esc(a.get('phi') or '—'))
    tbl = ('<table class="fg-table"><thead><tr><th>المستحضر</th><th>المادة الفعالة</th><th>المعدل</th><th>فترة الأمان</th></tr></thead>'
           '<tbody>%s</tbody></table>' % rows) if rows else '<p class="fg-none">مفيش مستحضر مسجّل في الأدلة.</p>'
    also = ('<p class="fg-note">بيضرب كذلك: %s</p>' % esc('، '.join(c['crops_also']))) if c.get('crops_also') else ''
    return ('<article class="fg-card" data-name="%s" data-crop="%s">%s%s<div class="fg-body"><h2>%s</h2>'
            '<div class="fg-meta"><span class="fg-badge crop" style="background:%s">%s</span>'
            '<span class="fg-badge kind">%s</span></div>'
            '<p class="fg-en" style="font-size:12px;color:#5a6b62;margin:2px 0 6px">%s</p>'
            '<h3>الأعراض</h3><p>%s</p><h3>الحشرة</h3><p>%s</p><h3>المكافحة</h3><p>%s</p>'
            '<h3>المواد الفعالة</h3>%s%s<p class="fg-note">%s</p></div></article>'
            % (esc(c['name']), esc(c['crop']), media, src, esc(c['name']), color, esc(c['crop']),
               esc(c.get('kind') or 'حشرة'), esc(c.get('en') or ''), esc(c.get('symptoms')),
               esc(c.get('insect')), esc(c.get('control')), tbl, also, esc(c.get('note'))))


by_crop = {}
for c in sec['cards']:
    by_crop.setdefault(c['crop'], []).append(c)

added = 0
for crop, cards in by_crop.items():
    st = '<section class="am-crop-sec" data-crop="%s"' % crop
    si = h.find(st)
    if si < 0:
        print('NO SECTION', crop, len(cards)); continue
    ni = h.find('<section class="am-crop-sec"', si + 10)
    end = h.rfind('</section>', si, ni if ni > 0 else len(h))
    if end < 0:
        print('NO END', crop); continue
    body = h[si:end]
    if 'data-sec="insects"' in body:
        print('already has insects group', crop); continue
    cm = re.search(r'background:(#[0-9a-fA-F]{3,6})', body)
    color = cm.group(1) if cm else '#0b2e22'
    blocks = ''.join(card_html(c, color) for c in cards)
    grp = ('<div class="am-kind" data-sec="insects"><h2 class="am-sech">الحشرات والآفات <span>(%d</span></h2>'
           '<div class="am-grid">%s</div></div>' % (len(cards), blocks))
    h = h[:end] + grp + h[end:]
    added += len(cards)
    print('added', crop, len(cards))

# تاب جديد
if 'data-sec="insects"' not in h.split('</div>')[0]:
    mt = re.search(r'(<button class="am-tab" role="tab" data-sec="other"[^>]*>.*?</button>)', h, re.S)
    if mt:
        tab = '<button class="am-tab" role="tab" data-sec="insects" aria-selected="false"><b>حشرات وآفات</b><span>%d</span></button>' % len(sec['cards'])
        h = h[:mt.end(1)] + tab + h[mt.end(1):]
        print('tab added')

# تحديث أعداد التابات من الداتا
counts = {}
for s in d['sections']:
    counts[s.get('key')] = counts.get(s.get('key'), 0) + len(s['cards'])
for k, v in counts.items():
    h = re.sub(r'(data-sec="%s"[^>]*>.*?<span>)\d+(</span>)' % re.escape(k), lambda m: m.group(1) + str(v) + m.group(2), h, count=1, flags=re.S)

io.open(os.path.join(ROOT, 'amrad.html'), 'w', encoding='utf-8').write(h)
print('cards placed', added)
