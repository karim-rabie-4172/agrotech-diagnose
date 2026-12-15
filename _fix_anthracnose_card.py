#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""إصلاح كارت «أنثراكنوز الطماطم» (نص من UC IPM + مستحضرات من كتاب اللجنة ٢٠٢٦)
+ تصحيح لافتات نوع المرض في كروت المحاصيل (كانت «مرض الفطرية» بدل «مرض فطري»)."""
import io, json, re

ROOT = '/tmp/agro'
SYM = ('المرض بيصيب الثمار الناضجة والمفرطة في النضج بالأساس: بقع غائرة دائرية قطرها حوالي ١ سم، '
       'ومع الوقت لون البقعة بيبقى بني فاتح وعليها نقط سودا صغيرة هي الأجسام الحجرية (microsclerotia). '
       'في الجو الندي بتطلع على سطح البقعة كتل جراثيم وردية بلون السالمون. الثمار الخضرا ممكن تتصاب، '
       'بس الأعراض مش بتبان غير لما الثمرة تنضج. الفطر كمان بيصيب السيقان والأوراق والجذور: إصابة الجذور '
       'اسمها العفن الأسود للجذور (black dot root rot)، وتقرحاتها بنية وعليها نفس النقط السودا، وقشرة الجذر '
       'بتتعفن، وبتظهر مع بداية نضج الثمار. الفطر ضعيف الإصابة، بيضرب الثمار الناضجة وجذور النباتات الكبيرة، '
       'وبيتراكم في الأرض اللي بتتزرع طماطم كل سنة.')

CTRL = ('دورة زراعية مع محصول غير عائلي (مش باذنجانيات) سنة بعد سنة على الأقل. إزالة بقايا المحصول المصاب '
        'ودفنها بدل تركها في الحقل. تجنب الري بالرش أو الري العلوي من أول ما الثمار تبدأ تنضج، والتنقيط أفضل. '
        'حصاد الثمار الناضجة أول بأول وعدم تركها على النبات لحد ما تتجاوز النضج. زراعة بمسافات مناسبة وتهوية '
        'جيدة، والتخلص من الحشائش والعوائل حوالين الحقل، وتنظيف أدوات الخدمة بين الخطوط.')

SRC = ('المصدر: UC IPM — Pest Management Guidelines: Tomato, Anthracnose — '
       'ipm.ucanr.edu/agriculture/tomato/anthracnose/')

# (المستحضر, المادة الفعالة, المعدل, فترة الأمان, الصفحة, المسجّل عليه في الكتاب)
ACTS = [
    ('دمثيل', 'أزوكسيستروبين + كلوروثالونيل', '250 سم3/100 لتر ماء', 7, 87, 'اللفحة المتأخرة'),
    ('ترايدكس', 'مانكوزيب', '250 جم/100 لتر ماء', 14, 84, 'اللفحة المبكرة'),
    ('دايثني إم', 'مانكوزيب', '250 جم/100 لتر ماء', 10, 87, 'اللفحة المتأخرة'),
    ('أسكيا', 'مانكوزيب', '250 جم/100 لتر ماء', 10, 86, 'اللفحة المبكرة'),
    ('نيوكوبر', 'أوكسي كلوريد النحاس', '250 جم/100 لتر ماء', 3, 85, 'اللفحة المبكرة'),
    ('كوسيد 2000', 'هيدروكسيد النحاس', '180 جم/100 لتر ماء', 6, 85, 'اللفحة المبكرة'),
    ('أتامون', 'أزوكسيستروبين + ديفينوكونازول', '75 سم3/100 لتر ماء', 14, 88, 'اللفحة المتأخرة'),
    ('برنتو', 'أزوكسيستروبين + تيبوكونازول', '400 سم3/فدان', 3, 82, 'البياض الدقيقي'),
]

BOOK_NOTE = ('من كتاب لجنة المبيدات ٢٠٢٦ — دي المستحضرات الفطرية المسجّلة على الطماطم اللي بتضرب نفس مجموعة '
             'أعفان الثمار واللفحات (الصفحة والمرض المسجّل عليه في الكتاب جنب كل مستحضر). الكتاب مافيهوش صف '
             'باسم «أنثراكنوز الطماطم» نفسه، فراجع الملصق ورقم التسجيل على محصولك قبل الرش.')

AR = '٠١٢٣٤٥٦٧٨٩'


def ar(n):
    return ''.join(AR[int(c)] if c.isdigit() else c for c in str(n))


def table():
    rows = ''.join(
        '<tr><td>%s</td><td>%s</td><td>%s يوم</td></tr>' % (t, a, ar(p)) for t, a, r, p, pg, d in ACTS
    )
    return ('<table class="am-t"><thead><tr><th>المستحضر</th><th>المادة الفعالة</th><th>فترة الأمان</th></tr>'
            '</thead><tbody>' + rows + '</tbody></table>')


def fix_badges():
    m = {'مرض الفطرية': 'مرض فطري', 'مرض البكتيرية': 'مرض بكتيري',
         'مرض الفيروسية': 'مرض فيروسي', 'النيماتودا': 'نيماتودا', 'أخرى': 'غير مصنّف'}
    import glob
    n = 0
    for f in glob.glob(ROOT + '/amrad-crop-*.html'):
        s = io.open(f, encoding='utf-8').read()
        o = s
        for bad, good in m.items():
            s = s.replace('class="am-b k">%s<' % bad, 'class="am-b k">%s<' % good)
        if s != o:
            io.open(f, 'w', encoding='utf-8').write(s)
            n += 1
    print('badges fixed in', n, 'files')


def patch_fragment():
    f = ROOT + '/amrad-crop-tomato.html'
    s = io.open(f, encoding='utf-8').read()
    i = s.find('<article class="am-card" data-name="أنثراكنوز الطماطم"')
    if i < 0:
        print('card not found'); return
    j = s.find('</article>', i) + len('</article>')
    head = s[i:s.find('<div class="am-body">', i)]
    body = ('<div class="am-body"><h3>أنثراكنوز الطماطم</h3>'
            '<div class="am-meta"><span class="am-b" style="background:#d32f2f;color:#fff">الطماطم</span>'
            '<span class="am-b k">مرض فطري</span></div>'
            '<h4>الأعراض</h4><p>%s</p><p class="am-note">%s</p>'
            '<h4>المكافحة</h4><p>%s</p>'
            '<h4>المواد الفعالة</h4>%s<p class="am-note">%s</p></div></article>'
            % (SYM, SRC, CTRL, table(), BOOK_NOTE))
    s = s[:i] + head + body + s[j:]
    io.open(f, 'w', encoding='utf-8').write(s)
    print('fragment patched')


def patch_data():
    p = ROOT + '/data/amrad.json'
    d = json.load(io.open(p, encoding='utf-8'))
    hit = 0
    for sec in d['sections']:
        for c in sec['cards']:
            if c['crop'] == 'الطماطم' and c['name'] == 'أنثراكنوز الطماطم':
                c['symptoms'] = SYM
                c['control'] = CTRL
                c['kind'] = 'مرض فطري'
                c['actives'] = [{'trade': t, 'actives': a, 'rate': r + ' — أمان %s يوم' % ar(p),
                                 'phi': ar(p) + ' يوم'} for t, a, r, p, pg, dd in ACTS]
                c['note'] = BOOK_NOTE
                c['src'] = SRC
                hit += 1
    json.dump(d, io.open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('amrad.json cards patched', hit)

    p2 = ROOT + '/data/crop-content.json'
    d2 = json.load(io.open(p2, encoding='utf-8'))
    for e in d2['tomato']['entries']:
        if e.get('id') == 'انثراكنوز-الطماطم':
            e['symptoms'] = SYM
            e['symptoms_source'] = 'UC IPM — Pest Management Guidelines: Tomato, Anthracnose: https://ipm.ucanr.edu/agriculture/tomato/anthracnose/'
            e['control']['cultural'] = CTRL
            e['control']['chemical'] = (
                'مفيش صف باسم «أنثراكنوز الطماطم» في كتاب لجنة المبيدات ٢٠٢٦، والمستحضرات الفطرية المسجّلة '
                'على الطماطم اللي بتضرب نفس مجموعة أعفان الثمار واللفحات هي: ' +
                ' / '.join('%s (%s) — %s — أمان %s يوم — ص %s — مسجّل ضد «%s»' % (t, a, r, ar(p), pg, dd)
                           for t, a, r, p, pg, dd in ACTS) +
                '. راجع الملصق ورقم التسجيل على محصولك قبل الرش.')
            print('crop-content entry patched')
    json.dump(d2, io.open(p2, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


def harden_injector():
    p = ROOT + '/_inject_amrad_images.py'
    s = io.open(p, encoding='utf-8').read()
    if 'BADGE_FIX' in s:
        return
    marker = "def main("
    fix = ('BADGE_FIX = {"مرض الفطرية": "مرض فطري", "مرض البكتيرية": "مرض بكتيري",\n'
           '             "مرض الفيروسية": "مرض فيروسي", "النيماتودا": "نيماتودا", "أخرى": "غير مصنّف"}\n\n\n'
           'def fix_badges(s):\n'
           '    for bad, good in BADGE_FIX.items():\n'
           '        s = s.replace(\'class="am-b k">%s<\' % bad, \'class="am-b k">%s<\' % good)\n'
           '    return s\n\n\n')
    if marker in s:
        s = s.replace(marker, fix + marker, 1)
        # apply inside main's write
        s = re.sub(r'(h = io\.open\(([^)]*), encoding=\'utf-8\'\)\.read\(\)\n)', r'\1        h = fix_badges(h)\n', s, count=3)
        io.open(p, 'w', encoding='utf-8').write(s)
        print('injector hardened')


if __name__ == '__main__':
    fix_badges()
    patch_fragment()
    patch_data()
    harden_injector()
