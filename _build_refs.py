#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""قسم «المراجع العلمية» في books.html من الاستشهادات المسجلة في بيانات الموقع."""
import io, json, re
from collections import Counter

d = json.load(io.open('data/crop-content.json', encoding='utf-8'))

BOOK_WORDS = ('Guide', 'guide', 'Bulletin', 'Manual', 'Compendium', 'Field', 'Production',
              'Scouting', 'Identification', 'Diagnosis', 'دليل', 'كتاب', 'مرجع', 'لوحات')
SKIP = ('مصدر غير مسجل', 'أرشيف صور الموقع', 'Wikimedia Commons', 'IPM Images', 'Bugwood',
        'PlantVillage', 'Plantix', 'https:', 'كريم ربيع', 'غير مذكور', 'غير مسجل')


DETAIL_START = ('لوحات', 'صورة', 'صور', 'فصل', 'الجزء', 'ص ')


def split_src(s):
    parts = re.split(r'\s+—\s+', s, maxsplit=1)
    if len(parts) == 2:
        left, right = parts[0].strip(), parts[1].strip()
        # لو الجزء اليمين تفصيل (لوحات/صورة/فصل) يبقى الشمال هو عنوان الكتاب
        if right.startswith(DETAIL_START):
            return '', left
        return left, right
    return '', s.strip()


cnt = Counter()
full_text = {}
page = {}
for ck, cv in d.items():
    if not isinstance(cv, dict):
        continue
    for e in (cv.get('entries') or []):
        s = str(e.get('img_source') or '').strip()
        if not s or any(k in s for k in SKIP):
            continue
        pub, title = split_src(s)
        base = re.split(r'\s+—\s+|\s+لوحات\s+|\s+\(', title)[0].strip()
        key = (pub + '|' + base) if pub else base
        key = re.sub(r'\s+', ' ', key)
        if not any(w in base for w in BOOK_WORDS):
            continue
        cnt[key] += 1
        if key not in full_text:
            full_text[key] = s
        pg = str(e.get('img_page') or '').strip()
        if pg.startswith('http') and key not in page:
            page[key] = pg

refs = cnt.most_common(40)
print('references found:', len(refs))
for k, n in refs[:20]:
    print('%3d | %s' % (n, k[:130]))

rows = []
rows.append('<div class="rf"><b>التوصيات المعتمدة لمكافحة الآفات الزراعية في جمهورية مصر العربية — طبعة ٢٠٢٦</b>'
            '<p>لجنة مبيدات الآفات الزراعية — وزارة الزراعة واستصلاح الأراضي، جمهورية مصر العربية</p>'
            '<p class="meta">إصدار رسمي مجاني · طبعة ٢٠٢٦ · ٤١٧ صفحة · ده المرجع اللي كل جداول المبيدات '
            'والمواد الفعالة والمعدلات وفترات الأمان على الموقع مبنية عليه</p>'
            '<a class="dl" href="downloads/altawsiyat-2026.pdf" download>تحميل الكتاب (٢٣.٩ ميجا)</a> '
            '<a class="dl" style="background:#e7efe7;color:#0b2e22" href="http://www.apc.gov.eg/Files/Releases/Recomm26.pdf" '
            'target="_blank" rel="noopener">النسخة الرسمية الأصلية (٩٢.٨ ميجا)</a>'
            '<a class="dl" style="background:#f1efe7;color:#0b2e22" href="book2026.html">فهرس البيانات</a></div>')

for k, n in refs:
    pub, _t = split_src(full_text[k])
    title = re.split(r'\s+—\s+|\s+لوحات\s+|\s+\(', _t)[0].strip()
    link = page.get(k, '')
    btn = ('<a class="dl" href="%s" target="_blank" rel="noopener">صفحة المرجع</a>' % link) if link \
        else '<span class="nolink">مرجع خارجي — مش مرفوع على الموقع</span>'
    rows.append('<div class="rf"><b>%s</b>%s<p class="meta">مستخدم في %d مدخل على الموقع</p>%s</div>'
                % (title, ('<p>%s</p>' % pub) if pub else '', n, btn))

SECTION = ('<h2 class="gh" id="refs">المراجع العلمية <span>%d مرجع</span></h2>'
           '<p class="lead" style="margin-top:-4px">المراجع اللي محتوى الموقع مبني عليها، بأسمائها وجهاتها وسنتها زي ما هي مسجّلة في ملفات الموقع. '
           'الملخصات اللي عندنا ملفات ليها موجودة فوق في «ملخصات الكتب».</p>'
           '<div class="grid refs">%s</div>') % (len(rows), ''.join(rows))

io.open('/tmp/refs_section.html', 'w', encoding='utf-8').write(SECTION)
print('section bytes:', len(SECTION))
