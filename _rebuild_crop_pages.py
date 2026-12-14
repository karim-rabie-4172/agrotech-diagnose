# -*- coding: utf-8 -*-
"""يعيد بناء كروت الأمراض في صفحات المحاصيل الثابتة (amrad-crop-*.html) من data/amrad.json."""
import io, json, os, re, glob

ROOT = os.path.dirname(os.path.abspath(__file__))
SEC_TITLE = {'fungal': 'الأمراض الفطرية', 'bacterial': 'الأمراض البكتيرية', 'viral': 'الأمراض الفيروسية',
             'nematode': 'النيماتودا', 'other': 'أخرى', 'insects': 'الحشرات والآفات', 'deficiency': 'نقص العناصر'}
SEC_ORDER = ['fungal', 'bacterial', 'viral', 'nematode', 'insects', 'other', 'deficiency']


def esc(s):
    return (s or '').replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;').replace('"', '&quot;')


def media(c):
    imgs = [i for i in (c.get('images') or []) if i]
    if not imgs:
        return ''
    credits = c.get('img_srcs') or []
    cred = lambda i: (credits[i] if i < len(credits) and credits[i] else (c.get('img_src') or ''))
    main = ('<div class="am-media"><button type="button" class="am-z" data-full="%s" aria-label="تكبير الصورة">'
            '<img class="am-main" src="%s" alt="%s" loading="lazy" decoding="async"></button></div>'
            % (esc(imgs[0]), esc(imgs[0]), esc(c['name'])))
    if len(imgs) == 1:
        return main
    thumbs = ''.join('<button type="button" class="am-th" data-src="%s" data-full="%s" data-credit="%s" aria-pressed="%s">'
                     '<img src="%s" alt="%s" loading="lazy"></button>'
                     % (esc(i), esc(i), esc(cred(n)), 'true' if n == 0 else 'false', esc(i), esc(c['name']))
                     for n, i in enumerate(imgs))
    return main + '<div class="am-thumbs">%s</div>' % thumbs


def actives_html(c):
    acts = [a for a in (c.get('actives') or []) if isinstance(a, dict)]
    if not acts:
        return '<h4>المواد الفعالة</h4><p class="am-none">%s</p>' % esc(c.get('actives_none') or 'مفيش مستحضر مسجّل في الأدلة.')
    rows = ''.join('<tr><td class="am-act-col">%s</td><td>%s</td><td>%s</td></tr>'
                   % (esc(a.get('actives')), esc(a.get('rate') or '—'), esc(a.get('phi') or '—')) for a in acts)
    return ('<h4>المواد الفعالة</h4><table class="am-t am-t2"><thead><tr><th>المادة الفعالة</th>'
            '<th>المعدل</th><th>فترة الأمان</th></tr></thead><tbody>%s</tbody></table>' % rows)


def article(c, color):
    _cred = (c.get('img_srcs') or [None])[0] or c.get('img_src')
    src = '<p class="am-src">%s</p>' % esc(_cred) if _cred else ''
    parts = ['<article class="am-card" data-name="%s">' % esc(c['name']), media(c), src,
             '<div class="am-body"><h3>%s</h3>' % esc(c['name']),
             '<div class="am-meta"><span class="am-b" style="background:%s;color:#fff">%s</span>'
             '<span class="am-b k">%s</span></div>' % (color, esc(c.get('crop')), esc(c.get('kind')))]
    if c.get('shared'):
        parts.append('<span class="am-b sh">مشترك مع %s</span>' % esc(c['shared']))
    if c.get('symptoms'):
        parts.append('<h4>الأعراض</h4><p>%s</p>' % esc(c['symptoms']).replace('\n', '<br>'))
    if c.get('control'):
        parts.append('<h4>المكافحة</h4><p>%s</p>' % esc(c['control']).replace('\n', '<br>'))
    parts.append(actives_html(c))
    parts.append('</div></article>')
    return ''.join(parts)


def main():
    d = json.load(io.open(os.path.join(ROOT, 'data', 'amrad.json'), encoding='utf-8'))
    idx = json.load(io.open(os.path.join(ROOT, 'data', 'amrad', 'index.json'), encoding='utf-8'))
    key_of = {c['ar']: c['key'] for c in idx['crops']}
    bycrop = {}
    for s in d['sections']:
        for c in s['cards']:
            bycrop.setdefault(c['crop'], []).append(c)

    changed = 0
    for crop, cards in bycrop.items():
        key = key_of.get(crop)
        if not key:
            print('NO KEY', crop)
            continue
        path = os.path.join(ROOT, 'amrad-crop-%s.html' % key)
        if not os.path.exists(path):
            print('NO PAGE', crop, key)
            continue
        h = io.open(path, encoding='utf-8').read()
        m = re.search(r'<span class="am-b" style="background:(#[0-9a-fA-F]{3,6})', h)
        color = m.group(1) if m else '#0b2e22'
        start_marker = '<!-- amrad-crop-%s:start -->' % key
        end_marker = '<!-- amrad-crop-%s:end -->' % key
        i, j = h.find(start_marker), h.find(end_marker)
        if i < 0 or j < 0:
            print('NO BLOCK', crop, key)
            continue
        block = h[i:j]
        # keep everything up to the first section heading (search box + intro), rebuild the grids
        k = block.find('<h3 class="am-sec-h">')
        head = block if k < 0 else block[:k]
        secs = []
        for sec in SEC_ORDER:
            group = [c for c in cards if c.get('sec') == sec]
            if not group:
                continue
            secs.append('<h3 class="am-sec-h">%s <span>(%d)</span></h3><div class="am-grid">%s</div>'
                        % (SEC_TITLE[sec], len(group), ''.join(article(c, color) for c in group)))
        new_block = head + ''.join(secs) + '\n'
        h2 = h[:i] + new_block + h[j:]
        if h2 != h:
            io.open(path, 'w', encoding='utf-8').write(h2)
            changed += 1
    print('pages rebuilt', changed)


if __name__ == '__main__':
    main()
