# -*- coding: utf-8 -*-
"""يحط جدول توصيات ٢٠٢٦ (بأرقام صفحات) في كارت كل مرض، ويحفظ الجدول القديم
تحت «الجداول السابقة (محفوظة للمراجعة)» — مفيش صف بيتشال."""
import io, json, os, re, glob, sys

ROOT = os.path.dirname(os.path.abspath(__file__))

CSS = ('<style class="rb-css">'
       '.rb-t{width:100%;border-collapse:collapse;background:transparent;border:0;margin:8px 0 4px}'
       '.rb-t th{background:rgba(255,255,255,.08);color:#CBD8CC;font-size:12.5px;padding:9px 8px;'
       'border-bottom:1px solid rgba(255,255,255,.14);font-weight:700;text-align:right}'
       '.rb-t td{color:#EAF0E8;font-size:13.5px;padding:9px 8px;border-bottom:1px solid rgba(255,255,255,.10);'
       'vertical-align:top;text-align:right}'
       '.rb-t td.rb-a{color:#5EEA8A;font-weight:900}'
       '.rb-t td.rb-trade{font-weight:800;color:#fff}'
       '.rb-count{display:inline-block;background:rgba(255,255,255,.10);color:#F4F0E4;border-radius:999px;'
       'padding:4px 12px;font-size:12.5px;font-weight:700;margin:0 0 8px}'
       '.rb-exp{display:block;width:100%;margin:6px 0 10px;padding:10px;border-radius:12px;border:1px solid rgba(255,255,255,.22);'
       'background:rgba(255,255,255,.08);color:#EAF0E8;font:inherit;font-size:13px;font-weight:800;cursor:pointer}'
       '.rb-old{margin:12px 0 0;border-top:1px dashed rgba(255,255,255,.18);padding-top:10px}'
       '.rb-old>summary{cursor:pointer;color:#9FB3A4;font-size:12.5px;font-weight:700;list-style:none}'
       '.rb-old>summary::-webkit-details-marker{display:none}'
       '.rb-old[open]>summary{color:#CBD8CC}'
       '@media(max-width:760px){.rb-t thead{display:none}'
       '.rb-t,.rb-t tbody,.rb-t tr,.rb-t td{display:block;width:100%}'
       '.rb-t tr{border:1px solid rgba(255,255,255,.14);border-radius:14px;margin:0 0 10px;padding:10px 12px}'
       '.rb-t td{border:0;padding:6px 0;font-size:14.5px;line-height:1.7}'
       '.rb-t td:before{content:attr(data-l);display:block;color:#93A497;font-size:11.5px;font-weight:400;line-height:1.4}'
       '.rb-t td.rb-trade{font-size:17px;color:#fff;padding:0 0 8px;border-bottom:1px solid rgba(255,255,255,.10);margin-bottom:6px}'
       '.rb-t td.rb-trade:before{content:none}}'
       '</style>')


NA = 'غير مذكور في الكتاب'


def esc(s):
    return (s or '').replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;').replace('"', '&quot;')


def block(card):
    rb = card.get('rebuild') or {}
    rows, pages = rb.get('rows') or [], rb.get('pages') or rb.get('page')
    if not rows:
        return ''
    trs = []
    LIMIT = 8
    for n, r in enumerate(rows):
        phi = r.get('phi')
        phi = ('%s يوم' % phi) if str(phi).isdigit() else (phi or NA)
        rate = (r.get('rate') or '').strip() or NA
        trade = (r.get('trade') or '').strip()
        trade = NA if trade in ('', '—') else trade
        reg = str(r.get('reg_no') or '').strip() or NA
        act = (r.get('actives_ar') or r.get('actives') or '').strip()
        act = NA if act in ('', '—') else act
        trs.append('<tr%s><td class="rb-a" data-l="المادة الفعالة">%s</td>'
                   '<td class="rb-trade" data-l="المستحضر">%s</td><td data-l="التركيبة">%s</td>'
                   '<td data-l="المعدل">%s</td><td data-l="فترة الأمان">%s</td>'
                   '<td data-l="رقم التسجيل">%s</td></tr>'
                   % (' class="rb-more" style="display:none"' if n >= LIMIT else '',
                      esc(act), esc(trade),
                      esc(r.get('form') or NA), esc(rate), esc(phi), esc(reg)))
    exp = ''
    if len(rows) > LIMIT:
        exp = ('<button type="button" class="rb-exp" onclick="var t=this.previousElementSibling;'
               't.querySelectorAll(\'tr.rb-more\').forEach(function(r){r.style.display=\'\'});this.remove()">'
               'عرض كل الـ%d مستحضر</button>' % len(rows))
    return ('<h4>المواد الفعالة — توصيات لجنة المبيدات ٢٠٢٦</h4>'
            '<span class="rb-count">%d مستحضر — منقولة من جدول الكتاب بالحرف (ص %s)</span>'
            '<table class="rb-t"><thead><tr><th>المادة الفعالة</th><th>المستحضر</th><th>التركيبة</th>'
            '<th>المعدل</th><th>فترة الأمان</th><th>رقم التسجيل</th></tr></thead><tbody>%s</tbody></table>'
            '%s'
            '<p class="am-note">كل صف في الجدول ده منقول من جدول صفحة %s في «التوصيات المعتمدة لمكافحة الآفات '
            'الزراعية ٢٠٢٦» (لجنة المبيدات). نسب التركيز والمعدلات زي ما هي مطبوعة، ومفيش صف اتشال. فترة الأمان '
            'اللي الكتاب سايبها فاضية مكتوب جنبها «غير مذكور في الصفحة».</p>'
            % (len(rows), pages, ''.join(trs), exp, pages))


def end_of_div(s, start):
    depth = 0
    for m in re.finditer(r'<div\b|</div>', s[start:]):
        if m.group(0) == '<div':
            depth += 1
        else:
            depth -= 1
            if depth == 0:
                return start + m.end()
    return -1


def patch(path, cards):
    """يحط جدول الكتاب قبل الجدول القديم ويسمّي القديم «جداول سابقة» — إدخال بس، مفيش أي حذف."""
    s = io.open(path, encoding='utf-8').read()
    # نظافة: نشيل أي بلوك اتحط قبل كده ونرجّع العنوان القديم
    s = re.sub(r'<h4>المواد الفعالة — توصيات لجنة المبيدات ٢٠٢٦</h4>.*?</p>', '', s, flags=re.S)
    s = s.replace('<h4 class="rb-oldh">المواد الفعالة — جداول سابقة (محفوظة زي ما هي للمراجعة)</h4>',
                  '<h4>المواد الفعالة</h4>')
    orig = s
    done = []
    for c in cards:
        name = c.get('name') or ''
        nb = block(c)
        if not nb:
            continue
        i = s.find('data-name="%s"' % name)
        if i < 0:
            continue
        h = s.find('<h4>المواد الفعالة</h4>', i)
        if h < 0:
            continue
        new = nb + '<h4 class="rb-oldh">المواد الفعالة — جداول سابقة (محفوظة زي ما هي للمراجعة)</h4>'
        s = s[:h] + new + s[h + len('<h4>المواد الفعالة</h4>'):]
        done.append(name)
    if s != orig:
        if 'class="rb-css"' not in s:
            s = s.replace('</head>', CSS + '</head>', 1)
        if '.rb-oldh{' not in s:
            s = s.replace('</head>', '<style class="rb-css">.rb-oldh{color:#9FB3A4!important;font-size:13px!important;'
                          'margin-top:14px!important;border-top:1px dashed rgba(255,255,255,.18);padding-top:10px}</style></head>', 1)
        io.open(path, 'w', encoding='utf-8').write(s)
    return done


def main():
    d = json.load(io.open(os.path.join(ROOT, 'data', 'amrad.json'), encoding='utf-8'))
    by_crop = {}
    for sec in d.get('sections') or []:
        for c in sec.get('cards') or []:
            if (c.get('rebuild') or {}).get('rows'):
                by_crop.setdefault(c.get('crop') or '', []).append(c)
    idx = json.load(io.open(os.path.join(ROOT, 'data', 'crops.json'), encoding='utf-8'))
    key_of = {c.get('name'): c.get('key') for c in idx if c.get('name') and c.get('key')}
    total = 0
    for crop, cards in by_crop.items():
        k = key_of.get(crop)
        if not k:
            continue
        for page in ('crop-%s.html' % k, 'amrad-crop-%s.html' % k):
            p = os.path.join(ROOT, page)
            if not os.path.exists(p):
                continue
            got = patch(p, cards)
            if got:
                total += len(got)
                print(page, len(got))
    print('cards patched', total)


if __name__ == '__main__':
    main()
