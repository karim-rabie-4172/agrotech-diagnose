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


RB_CSS = ('<style>.am-card table.rb-t{width:100%;border-collapse:collapse;background:transparent;border:0}'
          '.am-card table.rb-t th{background:rgba(255,255,255,.07);color:#CBD8CC;font-size:12.5px;padding:9px 8px;'
          'border-bottom:1px solid rgba(255,255,255,.12);font-weight:700;text-align:right}'
          '.am-card table.rb-t td{color:#EAF0E8;font-size:13.5px;padding:9px 8px;'
          'border-bottom:1px solid rgba(255,255,255,.10);vertical-align:top;text-align:right}'
          '.am-card table.rb-t td.am-act-col{color:#5EEA8A;font-weight:900}'
          '.am-card table.rb-t td.rb-trade{font-weight:800;color:#fff}'
          '.am-card .rb-count{display:inline-block;background:rgba(255,255,255,.10);color:#F4F0E4;border-radius:999px;'
          'padding:4px 12px;font-size:12.5px;font-weight:700;margin:0 0 10px}'
          '@media(max-width:760px){.am-card table.rb-t thead{display:none}'
          '.am-card table.rb-t,.am-card table.rb-t tbody,.am-card table.rb-t tr,.am-card table.rb-t td{display:block;width:100%}'
          '.am-card table.rb-t tr{border:1px solid rgba(255,255,255,.14);border-radius:14px;margin:0 0 10px;padding:10px 12px}'
          '.am-card table.rb-t td{border:0;padding:6px 0;font-size:14.5px;line-height:1.7}'
          '.am-card table.rb-t td:before{content:attr(data-l);display:block;color:#93A497;font-size:11.5px;font-weight:400;line-height:1.4}'
          '.am-card table.rb-t td.rb-trade{font-size:17px;color:#fff;padding:0 0 8px;'
          'border-bottom:1px solid rgba(255,255,255,.10);margin-bottom:6px}'
          '.am-card table.rb-t td.rb-trade:before{content:none}}</style>')


def rebuild_html(c):
    """جدول معاد بناؤه من كتاب التوصيات — ٦ أعمدة زي الكتاب، نسب التركيز والمادة الفعالة كاملة."""
    rb = c.get('rebuild') or {}
    rows, page = rb.get('rows') or [], rb.get('page')
    plabel = rb.get('pages') or page
    if not rows:
        return ''
    trs = []
    for r in rows:
        phi = r.get('phi') or '—'
        phi = ('%s يوم' % phi) if str(phi).isdigit() else phi
        comp = ('%s %s' % (r.get('form') or '', r.get('conc') or '')).strip()
        trs.append('<tr><td class="am-act-col" data-l="المادة الفعالة">%s</td>'
                   '<td class="rb-trade" data-l="المستحضر">%s</td><td data-l="التركيبة">%s</td>'
                   '<td data-l="المعدل">%s</td><td data-l="فترة الأمان">%s</td><td data-l="رقم التسجيل">%s</td></tr>'
                   % (esc(r.get('actives_ar') or r.get('actives')), esc(r.get('trade')), esc(comp),
                      esc(r.get('rate')), esc(phi), esc(r.get('reg_no') or '—')))
    return ('<!--rb:start-->' + RB_CSS + '<h4>المواد الفعالة</h4>'
            '<span class="rb-count">%d مستحضر — منقولة من جدول الكتاب بالحرف (ص %s)</span>'
            '<table class="rb-t"><thead><tr><th>المادة الفعالة</th><th>المستحضر</th><th>التركيبة</th>'
            '<th>المعدل</th><th>فترة الأمان</th><th>رقم التسجيل</th></tr></thead><tbody>%s</tbody></table>'
            '<p class="am-note">كل صف في الجدول ده منقول من جدول صفحة %s في «التوصيات المعتمدة لمكافحة الآفات '
            'الزراعية ٢٠٢٦» (لجنة المبيدات). نسب التركيز مكتوبة زي ما هي مطبوعة، ومفيش صف اتشال. فترة الأمان اللي '
            'الكتاب سايبها فاضية مكتوب جنبها «غير مذكور في الصفحة».</p><!--rb:end-->'
            % (len(rows), plabel, ''.join(trs), plabel))


def actives_html(c):
    if (c.get('rebuild') or {}).get('rows'):
        return rebuild_html(c)
    acts = [a for a in (c.get('actives') or []) if isinstance(a, dict)]
    if not acts:
        return '<h4>المواد الفعالة</h4><p class="am-none">%s</p>' % esc(c.get('actives_none') or 'مفيش مستحضر مسجّل في الأدلة.')
    rows = ''.join('<tr><td class="am-act-col">%s</td><td>%s</td><td>%s</td></tr>'
                   % (esc(a.get('actives')), esc(a.get('rate') or '—'), esc(a.get('phi') or '—')) for a in acts)
    return ('<h4>المواد الفعالة</h4><table class="am-t am-t2"><thead><tr><th>المادة الفعالة</th>'
            '<th>المعدل</th><th>فترة الأمان</th></tr></thead><tbody>%s</tbody></table>' % rows)


def article(c, color, idx=0):
    _cred = (c.get('img_srcs') or [None])[0] or c.get('img_src')
    src = '<p class="am-src">%s</p>' % esc(_cred) if _cred else ''
    parts = ['<article class="am-card" id="c-%s-%d" data-name="%s">' % (esc(c.get('sec') or 'x'), idx, esc(c['name'])), media(c), src,
             '<div class="am-body"><h3>%s</h3>' % esc(c['name']),
             '<div class="am-meta"><span class="am-b" style="background:%s;color:#fff">%s</span>'
             '<span class="am-b k">%s</span></div>' % (color, esc(c.get('crop')), esc(c.get('kind')))]
    if c.get('shared'):
        parts.append('<span class="am-b sh">مشترك مع %s</span>' % esc(c['shared']))
    if (c.get('cause') or '').strip():
        parts.append('<h4>المسبب</h4><p>%s</p>' % esc(c['cause']).replace('\n', '<br>'))
    if c.get('symptoms'):
        parts.append('<h4>الأعراض</h4><p>%s</p>' % esc(c['symptoms']).replace('\n', '<br>'))
    if (c.get('conditions') or '').strip():
        parts.append('<h4>ظروف الإصابة</h4><p>%s</p>' % esc(c['conditions']).replace('\n', '<br>'))
    if c.get('control'):
        parts.append('<h4>المكافحة</h4><p>%s</p>' % esc(c['control']).replace('\n', '<br>'))
    for _s in (c.get('sources') or []):
        _u = (_s.get('url') or '').strip()
        _uni = (_s.get('university') or '').strip()
        if not _u:
            continue
        parts.append('<p class="am-src">المصدر: %s — <a href="%s" dir="ltr" rel="nofollow">%s</a></p>'
                     % (esc(_uni), esc(_u), esc(_u)))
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
        _m = re.search(r'(أمراض\s+[^—]{1,40}?\s*—\s*)(\d+)(\s*مرض)', head)
        if _m and int(_m.group(2)) != len(cards):
            head = head[:_m.start(2)] + str(len(cards)) + head[_m.end(2):]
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
