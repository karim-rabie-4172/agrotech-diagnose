# -*- coding: utf-8 -*-
"""يعيد بناء كروت الأمراض في صفحات المحاصيل الثابتة (amrad-crop-*.html) من data/amrad.json."""
import io, json, os, re, glob

ROOT = os.path.dirname(os.path.abspath(__file__))
SEC_TITLE = {'fungal': 'الأمراض الفطرية', 'bacterial': 'الأمراض البكتيرية', 'viral': 'الأمراض الفيروسية',
             'nematode': 'النيماتودا', 'other': 'أخرى', 'insects': 'الحشرات والآفات', 'deficiency': 'نقص العناصر'}
SEC_ORDER = ['fungal', 'bacterial', 'viral', 'nematode', 'insects', 'other', 'deficiency']


def esc(s):
    return (s or '').replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;').replace('"', '&quot;')


def img_w(rel):
    try:
        from PIL import Image
        with Image.open(os.path.join(ROOT, rel)) as im:
            return int(im.size[0])
    except Exception:
        return 0


def media(c):
    imgs = [i for i in (c.get('images') or []) if i]
    if not imgs:
        return ''
    credits = c.get('img_srcs') or []
    cred = lambda i: (credits[i] if i < len(credits) and credits[i] else (c.get('img_src') or ''))
    w = img_w(imgs[0])
    if w > 0 and 0 in (c.get('img_native') or []):
        # صورة صغيرة: تتعرض بحجمها الطبيعي تقريبًا في نص الكارت بدل ما تتكبر لعرضه
        bw = min(max(w, 120), 300)
        dstyle = ' style="max-width:%dpx;margin:0 auto;border-radius:12px;overflow:hidden;background:#f4f1e6"' % bw
        bstyle = ' style="height:auto"'
        istyle = ' style="width:100%;height:auto"'
    else:
        dstyle = bstyle = istyle = ''
    main = ('<div class="am-media"%s><button type="button" class="am-z" data-full="%s" aria-label="تكبير الصورة"%s>'
            '<img class="am-main" src="%s" alt="%s" loading="lazy" decoding="async"%s></button></div>'
            % (dstyle, esc(imgs[0]), bstyle, esc(imgs[0]), esc(c['name']), istyle))
    if len(imgs) == 1:
        return main
    thumbs = ''.join('<button type="button" class="am-th" data-src="%s" data-full="%s" data-credit="%s" aria-pressed="%s">'
                     '<img src="%s" alt="%s" loading="lazy"></button>'
                     % (esc(i), esc(i), esc(cred(n)), 'true' if n == 0 else 'false', esc(i), esc(c['name']))
                     for n, i in enumerate(imgs))
    return main + '<div class="am-thumbs">%s</div>' % thumbs


def actives_html(c):
    acts = [a for a in (c.get('actives') or []) if isinstance(a, dict)]
    others = [a for a in (c.get('actives_other') or []) if isinstance(a, dict)]
    out = ['<h4>المواد الفعالة المسجلة على المحصول ده</h4>']
    if not acts:
        out.append('<p class="am-none">%s</p>' % esc(c.get('actives_none') or 'مفيش مستحضر مسجّل في الأدلة.'))
    else:
        rows = ''.join('<tr><td class="am-act-col">%s</td><td>%s</td><td>%s</td></tr>'
                       % (esc(a.get('actives')), esc(a.get('rate') or '—'), esc(a.get('phi') or '—')) for a in acts)
        out.append('<table class="am-t am-t2"><thead><tr><th>المادة الفعالة</th>'
                   '<th>المعدل</th><th>فترة الأمان</th></tr></thead><tbody>%s</tbody></table>' % rows)
    if others:
        rows = ''.join('<tr><td class="am-act-col">%s</td><td>%s</td><td>%s</td><td>%s</td></tr>'
                       % (esc(a.get('actives')), esc(a.get('rate') or '—'), esc(a.get('phi') or '—'),
                          esc(a.get('reg_on') or '—')) for a in others)
        out.append('<h4 class="am-other-h">مواد فعالة مسجلة على محاصيل أخرى لنفس المرض</h4>'
                   '<table class="am-t am-t2 am-t-other"><thead><tr><th>المادة الفعالة</th><th>المعدل</th>'
                   '<th>فترة الأمان</th><th>مسجلة على</th></tr></thead><tbody>%s</tbody></table>' % rows)
        out.append('<p class="am-note am-other-n">التسجيل في مصر بيكون للمحصول + المرض، فراجع ملصق المستحضر قبل الاستخدام على محصولك.</p>')
    return ''.join(out)


def article(c, color, idx=0):
    _cred = (c.get('img_srcs') or [None])[0] or c.get('img_src')
    src = '<p class="am-src">%s</p>' % esc(_cred) if _cred else ''
    parts = ['<article class="am-card" id="c-%s-%d" data-name="%s">' % (esc(c.get('sec') or 'x'), idx, esc(c['name'])), media(c), src,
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
    _nt = (c.get('note') or '').strip()
    if _nt and not _nt.startswith('مفيش مستحضر مسجّل في الأدلة'):
        parts.append('<p class="am-note">%s</p>' % esc(_nt).replace('\n', '<br>'))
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
        if 'id="am-hash-open"' not in head:
            head += ('<script id="am-hash-open">(function(){function go(){var m=(location.hash||"").replace("#","");'
                     'if(!m)return;var el=document.getElementById(m);if(!el)return;'
                     'var d=document.getElementById("amrad-crop-%s");if(d)d.open=true;'
                     'el.scrollIntoView({block:"start"});el.classList.add("am-hit");'
                     'document.querySelectorAll(".am-card.am-hit").forEach(function(c){if(c!==el)c.classList.remove("am-hit")});}'
                     'window.addEventListener("load",function(){setTimeout(go,120)});window.addEventListener("hashchange",go);})();</script>'
                     '<style>.am-card.am-hit{outline:3px solid #2f6b3a;outline-offset:3px}</style>') % key
        secs = []
        for sec in SEC_ORDER:
            group = [c for c in cards if c.get('sec') == sec]
            if not group:
                continue
            secs.append('<h3 class="am-sec-h">%s <span>(%d)</span></h3><div class="am-grid">%s</div>'
                        % (SEC_TITLE[sec], len(group), ''.join(article(c, color, i) for i, c in enumerate(group))))
        new_block = head + ''.join(secs) + '\n'
        h2 = h[:i] + new_block + h[j:]
        if h2 != h:
            io.open(path, 'w', encoding='utf-8').write(h2)
            changed += 1
    print('pages rebuilt', changed)


if __name__ == '__main__':
    main()
