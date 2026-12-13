# -*- coding: utf-8 -*-
"""يبني صفحات الأمراض الرقيقة (باذنجان، خس، خيار، كوسة) من كروت amrad.

لكل صفحة: بياخد كارت المرض المطابق من data/amrad.json ويضيف اللي ناقص في الصفحة:
- صورة المرض + سطر المصدر (لو الكارت فيه صورة)
- جدول المواد الفعالة بالمعدلات (لو الكارت فيه مواد فعالة)
- نص الأعراض/المكافحة الأطول (لو نص الكارت أطول من اللي في الصفحة)

الصفحة نفسها (الهيدر، الستايل، الفوتر، بلوك «قبل ما ترش») بتفضل زي ما هي.

التشغيل:  python3 _build_amrad_disease_pages.py [--dry]
"""
import html
import io
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
CROP_AR = {'eggplant': 'الباذنجان', 'lettuce': 'الخس', 'cucumber': 'الخيار', 'zucchini': 'الكوسة'}

# صفحة -> اسم الكارت في data/amrad.json (بالنص زي ما هو في الداتا)
MAP = {
    # باذنجان
    'disease-eggplant-1.html': 'موت البادرات',
    'disease-eggplant-2.html': 'ذبول الفرتيسيليوم',
    'disease-eggplant-3.html': 'الذبول الفيوزاريومي',
    'disease-eggplant-4.html': 'عفن الثمار الفوموبسيسي',
    'disease-eggplant-5.html': 'اللفحة المبكرة',
    'disease-eggplant-6.html': 'البياض الدقيقي',
    'disease-eggplant-7.html': 'العفن الرمادي',
    'disease-eggplant-8.html': 'أعفان الجذور',
    'disease-eggplant-9.html': 'الذبول البكتيري',
    'disease-eggplant-10.html': 'فيروس موزايك الخيار',
    # خس
    'disease-lettuce-1.html': 'موت البادرات',
    'disease-lettuce-2.html': 'البياض الزغبي',
    'disease-lettuce-3.html': 'العفن الرمادي',
    'disease-lettuce-4.html': 'التصلب الأبيض (العفن الأبيض)',
    'disease-lettuce-5.html': 'أعفان الجذور',
    'disease-lettuce-6.html': 'اللفحة السفلية (عفن الورق السفلي)',
    'disease-lettuce-7.html': 'التبقع الورقي',
    'disease-lettuce-8.html': 'العفن البكتيري الطري',
    'disease-lettuce-9.html': 'فيروس موزاييك الخس',
    # خيار
    'disease-cucumber-4.html': 'لفحة الساق الصمغية',
    'disease-cucumber-5.html': 'الأنثراكنوز',
    'disease-cucumber-6.html': 'العفن الرمادي على الخيار',
    'disease-cucumber-7.html': 'التبقع الزاوي في الخيار',
    'disease-cucumber-8.html': 'الذبول الفيوزاريومي',
    'disease-cucumber-10.html': 'فيروس التبرقش الأخضر في الخيار (CGMMV)',
    # كوسة
    'disease-zucchini-1.html': 'موت البادرات',
    'disease-zucchini-2.html': 'البياض الدقيقي',
    'disease-zucchini-3.html': 'البياض الزغبي',
    'disease-zucchini-4.html': 'اللفحة الصمغية للساق',
    'disease-zucchini-5.html': 'الأنثراكنوز',
    'disease-zucchini-6.html': 'العفن الطري',
    'disease-zucchini-7.html': 'التصلب الأبيض (العفن الأبيض)',
    'disease-zucchini-8.html': 'أعفان الجذور',
    'disease-zucchini-9.html': 'فيروس موزايك الخيار',
}


def norm(s):
    s = s or ''
    s = re.sub(r'[\u064B-\u0652\u0640]', '', s)
    s = re.sub(r'[إأآا]', 'ا', s).replace('ى', 'ي').replace('ة', 'ه')
    s = re.sub(r'\s+', ' ', s).strip()
    return s


def load_cards():
    d = json.load(io.open(os.path.join(ROOT, 'data', 'amrad.json'), encoding='utf-8'))
    cards = []
    for sec in d.get('sections', []):
        cards += sec.get('cards', [])
    return cards


def card_index(cards):
    idx = {}
    for c in cards:
        idx[(c.get('crop'), norm(c.get('name')))] = c
    return idx


def section_re(h2):
    return re.compile(r'(<section class="s"><h2>' + re.escape(h2) + r'</h2><div class="card">)(.*?)(</div></section>)', re.S)


def card_text(s, h2):
    m = section_re(h2).search(s)
    return re.sub(r'<[^>]+>', ' ', m.group(2)) if m else ''


def paras(text):
    """يقسّم النص لفقرات على الجُمل الطويلة، ويرجّع HTML."""
    text = (text or '').strip()
    if not text:
        return ''
    parts = [p.strip() for p in re.split(r'(?<=[.!؟])\s+', text) if p.strip()]
    if len(parts) == 1:
        return '<p>%s</p>' % html.escape(text)
    return ''.join('<p>%s</p>' % html.escape(p) for p in parts)


def figure_block(card, page_crop):
    imgs = [i for i in (card.get('images') or []) if i and os.path.exists(os.path.join(ROOT, i))]
    if not imgs:
        return ''
    # لو الكارت بيقول إن الصورة من محصول تاني، منحطهاش على صفحة المحصول ده
    illus = card.get('illus') or ''
    m = re.search(r'من\s+(.+)$', illus)
    if m:
        other = m.group(1).strip()
        if other and other not in page_crop and page_crop not in other:
            return ''
    src = html.escape(card.get('img_src') or '')
    note = html.escape(card.get('illus') or '')
    alt = html.escape(card.get('name') or '')
    cells = ''.join(
        '<a href="%s" target="_blank" rel="noopener" style="flex:1;min-width:0">'
        '<img src="%s" alt="%s" loading="lazy" style="display:block;width:100%%;height:230px;object-fit:contain;background:#fff;border:1.5px solid var(--line);border-radius:14px"></a>'
        % (html.escape(i), html.escape(i), alt) for i in imgs[:3])
    cap = ' · '.join([x for x in (src, note) if x])
    return ('<section class="s"><h2>صورة المرض</h2><div style="display:flex;gap:8px;flex-wrap:wrap">%s</div>'
            '%s</section>' % (cells, ('<p class="muted" style="margin-top:8px">%s</p>' % cap) if cap else ''))


def actives_block(card):
    acts = card.get('actives') or []
    if not acts:
        return ''
    rows = ''.join(
        '<tr><td>%s</td><td>%s</td><td>%s</td></tr>' % (
            html.escape(str(a.get('trade') or '—')),
            html.escape(str(a.get('actives') or '—')),
            html.escape(str(a.get('rate') or '—')))
        for a in acts if isinstance(a, dict))
    return ('<section class="s"><h2>المواد الفعالة المسجّلة بالمعدل</h2>'
            '<div style="overflow:auto"><table class="t"><thead><tr><th>المستحضر</th><th>المادة الفعالة</th>'
            '<th>المعدل المسجّل</th></tr></thead><tbody>%s</tbody></table></div>'
            '<p class="muted" style="margin-top:8px">الأسماء والمعدلات من توصيات لجنة المبيدات ٢٠٢٦ — راجع ملصق العبوة قبل الرش.</p></section>' % rows)


def build_one(fname, card):
    path = os.path.join(ROOT, fname)
    s = io.open(path, encoding='utf-8').read()
    before = s

    # 1) نص الأعراض/المكافحة من الكارت (المصدر الأحدث) — بنستبدل بس لو النص مختلف فعلاً
    for h2, key in (('الأعراض اللي تشوفها', 'symptoms'), ('الوقاية من البيانات', 'control')):
        new = (card.get(key) or '').strip()
        old = card_text(s, h2).strip()
        # بنستبدل بس لو نص الصفحة ناقص/مقطوع أو الكارت أطول بفارق واضح
        broken = old.rstrip().endswith(('،', ',', 'و', 'أو')) or len(old) < 80
        if new and (broken or len(new) > len(old) + 80):
            s = section_re(h2).sub(lambda m: m.group(1) + paras(new) + m.group(3), s, count=1)

    # 2) صورة + سطر مصدر — بس لو الصورة للمحصول نفسه (قاعدة كريم: صور الأعراض متتشاركش بين المحاصيل)
    if '<h2>صورة المرض</h2>' not in s:
        fig = figure_block(card, CROP_AR[fname.split('-')[1]])
        if fig:
            s = s.replace('<section class="s"><h2>الأعراض اللي تشوفها</h2>', fig + '<section class="s"><h2>الأعراض اللي تشوفها</h2>', 1)

    # 3) جدول المواد الفعالة — بيتضاف كسكشن زيادة، ومبيمسحش كلام «المستحضرات المسجّلة» اللي في الصفحة
    # لو الصفحة نفسها بتقول مفيش مستحضر مسجّل على المرض ده، مبنضيفش جدول من كارت ممكن يكون لمشكلة تانية
    says_none = 'مفيش مستحضر مسجّل' in s
    if '<h2>المواد الفعالة المسجّلة بالمعدل</h2>' not in s and not says_none:
        acts = actives_block(card)
        if acts:
            s = s.replace('<section class="s"><h2>قبل ما ترش</h2>', acts + '<section class="s"><h2>قبل ما ترش</h2>', 1)

    if s != before:
        io.open(path, 'w', encoding='utf-8').write(s)
    return s != before


def main():
    dry = '--dry' in sys.argv
    cards = load_cards()
    idx = card_index(cards)
    done, skipped = [], []
    for fname, cname in MAP.items():
        crop = CROP_AR[fname.split('-')[1]]
        card = idx.get((crop, norm(cname)))
        if not card:
            skipped.append((fname, 'كارت مش موجود: %s' % cname))
            continue
        if dry:
            done.append(fname)
            continue
        changed = build_one(fname, card)
        done.append(fname)
        print(('عدّلت ' if changed else 'مفيش تغيير ') + fname)
    print('pages:', len(done), '| skipped:', skipped)


if __name__ == '__main__':
    main()
