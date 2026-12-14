# -*- coding: utf-8 -*-
"""_fill_amrad_actives.py — يحط جدول المواد الفعالة في كروت الأمراض.

الاستخدام:
    python3 _fill_amrad_actives.py amrad-actives-batch1.json
    python3 _fill_amrad_actives.py amrad-actives-batch1.json --dry

الملف اللي بياخده: [{crop, name, sec, rows:[{trade, actives, rate, phi, reg_on}], note}]

بيعدّل:
  1) data/amrad.json                      (كل الكروت)
  2) data/amrad/<key>.json                (كروت كل محصول)
  3) amrad-crop-<key>.html                (جدول المواد الفعالة في الكارت الثابت)

الأعمدة: المستحضر | المادة الفعالة | المعدل | فترة الأمان | مسجّل على
«مسجّل على» بتتكتب «المحصول نفسه» لما المستحضر مسجّل على محصول الكارت.
"""
import json, os, re, sys, html

ROOT = os.path.dirname(os.path.abspath(__file__))
AR = '\u0600-\u06FF'
E = lambda s: html.escape(str(s or ''), quote=False)


def load(p):
    with open(p, encoding='utf-8') as f:
        return json.load(f)


def save(p, data):
    # الملفات الأصلية مضغوطة في سطر واحد — بنحافظ على نفس الشكل
    with open(p, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, separators=(',', ':'))


def reg_text(reg_on, crop):
    if not reg_on:
        return 'المحصول نفسه'
    if len(reg_on) == 1:
        return reg_on[0]
    txt = '، '.join(reg_on[:3])
    if len(reg_on) > 3:
        txt += ' وغيرها'
    return txt


def table_html(rows, crop):
    if not rows:
        return '<p class="am-none">مفيش مستحضر مسجّل في الأدلة.</p>'
    out = ['<table class="am-t"><thead><tr><th>المادة الفعالة</th><th>المعدل</th>'
           '<th>فترة الأمان</th></tr></thead><tbody>']
    for r in rows:
        out.append('<tr><td>%s</td><td>%s</td><td>%s</td></tr>' % (
            E(r.get('actives')), E(r.get('rate') or '—'), E(r.get('phi') or 'حسب المستحضر')))
    out.append('</tbody></table>')
    return ''.join(out)


CSS5 = ('<style id="am-t5">'
        '%s .am-t th:nth-child(1),%s .am-t td:nth-child(1){width:46%%}'
        '%s .am-t th:nth-child(2),%s .am-t td:nth-child(2){width:34%%}'
        '%s .am-t th:nth-child(3),%s .am-t td:nth-child(3){width:20%%}'
        '%s .am-t td:nth-child(1){color:#14503a;font-weight:800}'
        '</style>')


def patch_html(page, key, cards):
    """cards: {name: patch}"""
    changed = 0
    parts = page.split('<article class="am-card"')
    for i in range(1, len(parts)):
        seg = parts[i]
        m = re.search(r'data-name="([^"]*)"', seg[:200])
        if not m:
            continue
        name = html.unescape(m.group(1))
        p = cards.get(name)
        if not p:
            continue
        new_tbl = table_html(p.get('rows') or [], p.get('crop') or '')
        # بدّل الجدول أو «مفيش مستحضر» اللي بعد <h4>المواد الفعالة</h4>
        seg2, n = re.subn(r'(<h4>المواد الفعالة</h4>)(<table class="am-t">.*?</table>|<p class="am-none">.*?</p>)',
                          lambda mm: mm.group(1) + new_tbl, seg, count=1, flags=re.S)
        if not n:
            continue
        note = p.get('note') or ''
        if note and E(note) not in seg2:
            seg2 = seg2.replace(new_tbl, new_tbl + '<p class="am-note"><b>%s</b></p>' % E(note), 1)
        parts[i] = seg2
        changed += 1
    page = '<article class="am-card"'.join(parts)
    sel = '#amrad-crop-%s' % key
    css = CSS5 % ((sel,) * 7)
    # الملفات دي أجزاء (fragment) فيها <style> واحد — بنحط القواعد في آخره عشان تكسب
    if 'id="am-t5"' in page:
        page = re.sub(r'<style id="am-t5">.*?</style>', css, page, flags=re.S)
    elif '</style>' in page:
        page = page.replace('</style>', css + '</style>', 1)
    else:
        page = css + page
    return page, changed


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return
    patch = load(sys.argv[1])
    dry = '--dry' in sys.argv
    idx = load(os.path.join(ROOT, 'data/amrad/index.json'))
    key_of = {c['ar']: c['key'] for c in idx['crops']}

    # 1) data/amrad.json
    amrad = load(os.path.join(ROOT, 'data/amrad.json'))
    by_key = {}
    for x in patch:
        by_key.setdefault((x['crop'], x['name']), x)
    hits = 0
    for sec in amrad['sections']:
        for card in sec['cards']:
            p = by_key.get((card['crop'], card['name']))
            if not p:
                continue
            card['actives'] = p.get('rows') or []
            if p.get('note'):
                old = card.get('note') or ''
                if p['note'] not in old:
                    card['note'] = (old + ' · ' if old else '') + p['note']
            hits += 1
    if not dry:
        save(os.path.join(ROOT, 'data/amrad.json'), amrad)
    print('data/amrad.json: كروت اتحدّثت', hits, '/', len(patch))

    # 2) data/amrad/<key>.json + 3) صفحات المحصول
    per_crop = {}
    for x in patch:
        per_crop.setdefault(x['crop'], {})[x['name']] = x
    for crop, cards in per_crop.items():
        key = key_of.get(crop)
        if not key:
            print('  ! محصول مش في الفهرس:', crop)
            continue
        fp = os.path.join(ROOT, 'data/amrad/%s.json' % key)
        if os.path.exists(fp):
            data = load(fp)
            n = 0
            for card in data:
                p = cards.get(card['name'])
                if not p:
                    continue
                card['actives'] = p.get('rows') or []
                if p.get('note'):
                    old = card.get('note') or ''
                    if p['note'] not in old:
                        card['note'] = (old + ' · ' if old else '') + p['note']
                n += 1
            if not dry:
                save(fp, data)
            print('  data/amrad/%s.json: %d كارت' % (key, n))
        hp = os.path.join(ROOT, 'amrad-crop-%s.html' % key)
        if os.path.exists(hp):
            page = open(hp, encoding='utf-8').read()
            page2, n = patch_html(page, key, cards)
            if not dry:
                open(hp, 'w', encoding='utf-8').write(page2)
            print('  amrad-crop-%s.html: %d كارت' % (key, n))


if __name__ == '__main__':
    main()
