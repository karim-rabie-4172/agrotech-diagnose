#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يحوّل كروت الحزم الجديدة لبيانات + صفحات الموقع (نص بدون صور — حقوق الصور غير موضحة)."""
import io, json, re, sys

ROOT = '/tmp/agro'
APPLY = '--apply' in sys.argv
SEC_TITLE = {'deficiency': 'نقص العناصر', 'fungal': 'الأمراض الفطرية', 'bacterial': 'الأمراض البكتيرية',
             'viral': 'الأمراض الفيروسية', 'nematode': 'النيماتودا', 'other': 'أخرى'}
CROP2KEY = {'الخيار': 'cucumber', 'بنجر السكر': 'sugarbeet', 'الأرز': 'rice', 'العنب': 'grape', 'الموالح': 'citrus', 'الموز': 'banana', 'البطاطس': 'potato', 'البصل': 'onion', 'الجزر': 'carrot', 'القمح': 'wheat', 'قصب السكر': 'sugarcane',
            'الحمص': 'chickpea', 'الفول السوداني': 'peanut', 'فول الصويا': 'soybean', 'الطماطم': 'tomato', 'القطن': 'cotton', 'الذرة': 'maize',
            'القرع العسلي': 'pumpkin', 'بطيخ اللب': 'seedmelon', 'الفراولة': 'strawberry', 'الفول السوداني': 'peanut'}


def esc(s):
    return (s or '').replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def art(card, color):
    act = (card.get('actives_text') or '').strip()
    if act and not re.search(r'لا ت|غير مذكورة|غير متاح|لا يذكر|مش مذكور', act):
        act_html = '<h4>المواد الفعالة</h4><p class="am-note">%s</p>' % esc(act)
    elif act:
        act_html = '<p class="am-none">مفيش مستحضر مسجّل في الأدلة.</p><p class="am-note">%s</p>' % esc(act)
    else:
        act_html = '<p class="am-none">مفيش مستحضر مسجّل في الأدلة.</p>'
    extra = ''
    if card.get('fruit'):
        extra += '<h4>على الثمرة</h4><p>%s</p>' % esc(card['fruit'])
    if card.get('diff'):
        extra += '<h4>الفرق عن الشبيه</h4><p>%s</p>' % esc(card['diff'])
    mats = [m for m in (card.get('materials') or []) if isinstance(m, dict)]
    if mats:
        rows = ''.join('<tr><td>%s</td><td>%s</td><td>%s</td></tr>'
                       % (esc(m.get('name', '')), esc(m.get('content', '')), esc(m.get('use', ''))) for m in mats)
        extra += ('<h4>المواد المضافة</h4><table class="am-t"><thead><tr><th>الاسم</th><th>المحتوى</th>'
                  '<th>الاستخدام</th></tr></thead><tbody>%s</tbody></table>' % rows)
    return ('<article class="am-card" data-name="%s"><div class="am-body"><h3>%s</h3>'
            '<div class="am-meta"><span class="am-b" style="background:%s;color:#fff">%s</span>'
            '<span class="am-b k">%s</span></div><h4>الأعراض</h4><p>%s</p>%s'
            '<h4>المكافحة</h4><p>%s</p>%s</div></article>'
            % (esc(card['name']), esc(card['name']), color, esc(card['crop']), esc(card['kind']),
               esc(card['symptoms']), extra, esc(card['control']), act_html))


cards = json.load(io.open('/tmp/newcards.json', encoding='utf-8'))
data = json.load(io.open(f'{ROOT}/data/amrad.json', encoding='utf-8'))

added = 0
by_crop = {}
for card in cards:
    key = CROP2KEY.get(card['crop'])
    if not key:
        print('NO PAGE for', card['crop']); continue
    path = f'{ROOT}/amrad-crop-{key}.html'
    h = io.open(path, encoding='utf-8').read()
    if f'data-name="{card["name"]}"' in h:
        print('already in page', key, card['name']); continue
    cm = re.search(r'<span class="am-b" style="background:(#[0-9a-fA-F]{3,6})', h)
    color = cm.group(1) if cm else '#0b2e22'
    block = art(card, color)
    title = SEC_TITLE[card['sec']]
    hdr = re.search(r'<h3 class="am-sec-h">%s <span>\(\d+\)</span></h3>' % re.escape(title), h)
    if hdr:
        start = hdr.end()
        nxt = h.find('<h3 class="am-sec-h">', start)
        endmark = h.find(f'<!-- amrad-crop-{key}:end -->', start)
        bound = min([x for x in (nxt, endmark) if x > 0] or [len(h)])
        last = h.rfind('</article>', start, bound)
        if last > 0:
            ins = last + len('</article>')
            h = h[:ins] + block + h[ins:]
        else:
            h = h[:start] + block + h[start:]
    else:
        endmark = h.find(f'<!-- amrad-crop-{key}:end -->')
        newsec = '<h3 class="am-sec-h">%s <span>(1)</span></h3><div class="am-grid">%s</div>\n' % (title, block)
        h = h[:endmark] + newsec + h[endmark:]
    # recount sections
    def recount(m):
        head = m.group(1); start = m.end()
        nxt = h.find('<h3 class="am-sec-h">', start)
        endmark2 = h.find(f'<!-- amrad-crop-{key}:end -->', start)
        bound = min([x for x in (nxt, endmark2) if x > 0] or [len(h)])
        cnt = len(re.findall(r'<article class="am-card"', h[start:bound]))
        return '<h3 class="am-sec-h">%s <span>(%d)</span></h3>' % (head, cnt)
    h = re.sub(r'<h3 class="am-sec-h">([^<]*) <span>\(\d+\)</span></h3>', recount, h)
    io.open(path, 'w', encoding='utf-8').write(h) if APPLY else None
    # json
    sec = next(s for s in data['sections'] if s['key'] == card['sec'])
    sec['cards'].append({'name': card['name'], 'crop': card['crop'], 'sec': card['sec'],
                         'kind': card['kind'], 'shared': '', 'reason': '', 'en': card['en'],
                         'symptoms': card['symptoms'], 'control': card['control'],
                         'actives': [], 'note': card.get('actives_text', ''),
                         'images': [], 'img_src': ''})
    added += 1
    by_crop.setdefault(card['crop'], []).append(card['name'])

if APPLY:
    json.dump(data, io.open(f'{ROOT}/data/amrad.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('cards added:', added, '(apply)' if APPLY else '(dry run)')
for k, v in by_crop.items():
    print(f'  {k}: {len(v)}')
