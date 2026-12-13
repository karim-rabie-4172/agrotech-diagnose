# -*- coding: utf-8 -*-
"""يحط صور المراجع الجديدة على كروت amrad المطابقة لنفس المحصول والمرض.

- قراءة CSV الحزمة (صور-الأمراض-كلها.csv)
- مطابقة اسم المرض العربي/الإنجليزي على كارت amrad (مطابقة تامة أو خريطة يدوية للحالات الواضحة)
- تحويل الصور لـ WebP جودة 80 بعرض أقصى 1600 داخل images/amrad/
- تحديث data/amrad.json (images + img_src) ثم حقن الصور في amrad.html وبلوكات المحاصيل

التشغيل:  python3 _apply_amrad_ref_images.py /tmp/refimg [--dry]
"""
import csv
import glob
import io
import json
import os
import re
import sys

from PIL import Image

ROOT = os.path.dirname(os.path.abspath(__file__))
MAXW = 1600
QUALITY = 80
MAX_PER_CARD = 99

# خريطة يدوية للأسماء اللي مش مطابقة حرفيًا لكنها نفس المرض على نفس المحصول
HAND = {
    ('الحمص', 'عفن الساق والقمة بالسكليروتينيا'): 'عفن الساق بالسكليروتينيا في الحمص',
    ('دوار الشمس', 'فيروسات الموزاييك والتبرقش'): 'فيروسات عباد الشمس (موزاييك/تبرقش)',
    ('قصب السكر', 'العفن الأنناسي (عفن التقاوي)'): 'بوكا بونج في قصب السكر',
    ('قصب السكر', 'الخط الأبيض (Leaf scald)'): 'لفحة الأوراق (الخط الأبيض) في قصب السكر',
    ('القمح', 'التفحم العادي (المغطى)'): 'التفحم اللوائي',
    ('القمح', 'البكتيريا الشريطية (بلاست القمح)'): 'لفحة القمح (بلاست القمح)',
    ('القمح', 'التخطيط السيفالوسبوري (تقصف منحني)'): 'تقصف منحني',
    ('الفول السوداني', 'عفن الطوق وموت البادرات'): 'عفن الطوق في الفول السوداني (أسبرجيللس نايجر)',
    ('الفول السوداني', 'عفن الساق بالسكليروشيوم'): 'عفن الساق في الفول السوداني (سكليروشيوم)',
    ('البصل', 'العفن الطري البكتيري'): 'العفن البكتيري الطري في البصل (Bacterial soft rot)',
    ('القطن', 'الريزوكتونيا (عفن البادرات)'): 'أمراض بادرات القطن (موت البادرات)',
}


def norm(s):
    s = (s or '').lower()
    s = re.sub(r'[\u064B-\u0652\u0640]', '', s)
    s = re.sub(r'[إأآا]', 'ا', s).replace('ى', 'ي').replace('ة', 'ه').replace('٪', '%')
    s = re.sub(r'\([^)]*\)', '', s)
    s = re.sub(r'[^0-9a-z\u0600-\u06FF ]+', ' ', s)
    return re.sub(r'\s+', ' ', s).strip()


def crop_key(crop_ar):
    d = json.load(io.open(os.path.join(ROOT, 'data', 'crop-content.json'), encoding='utf-8'))
    for k, v in d.items():
        if isinstance(v, dict) and (v.get('name_ar') or '') == crop_ar:
            return k
    return re.sub(r'\s+', '-', crop_ar)


def parse_w(desc):
    m = re.match(r'\s*(\d+)\s*[x×]\s*(\d+)', desc or '')
    return int(m.group(1)) if m else 0


def source_line(row):
    book = (row.get('الكتاب') or '').strip()
    who = (row.get('المؤلف/الجهة') or '').strip()
    year = (row.get('السنة') or '').strip()
    ent = who.split('—')[-1].strip() if '—' in who else who
    return 'المصدر: %s — %s %s' % (book, ent, year)


def main():
    src_dir = sys.argv[1] if len(sys.argv) > 1 else '/tmp/refimg'
    dry = '--dry' in sys.argv
    rows = list(csv.DictReader(io.open(os.path.join(src_dir, 'صور-الأمراض-كلها.csv'), encoding='utf-8-sig')))

    data_path = os.path.join(ROOT, 'data', 'amrad.json')
    data = json.load(io.open(data_path, encoding='utf-8'))
    cards = []
    for sec in data.get('sections', []):
        cards += sec.get('cards', [])
    by_crop = {}
    for c in cards:
        by_crop.setdefault(c.get('crop'), []).append(c)

    plan = {}   # id(card) -> list of rows
    unmatched = []
    for r in rows:
        crop = r['المحصول']
        ar = (r.get('المرض (عربي)') or '').strip()
        cands = by_crop.get(crop, [])
        hit = None
        target = HAND.get((crop, ar))
        if target:
            hit = next((c for c in cands if c.get('name') == target), None)
        if not hit:
            for c in cands:
                if norm(c.get('name')) == norm(ar):
                    hit = c
                    break
        if not hit:
            for c in cands:
                n1, n2 = norm(c.get('name')), norm(ar)
                if n1 and n2 and (n1 in n2 or n2 in n1):
                    hit = c
                    break
        if not hit:
            unmatched.append((crop, ar))
            continue
        w = parse_w(r.get('أبعاد الصورة'))
        f = os.path.join(src_dir, crop, r['الملف'])
        if not os.path.exists(f):
            unmatched.append((crop, ar + ' [ملف ناقص]'))
            continue
        if False:  # كريم: اقبل كل صور الحزمة زي ما هي
            continue
        plan.setdefault(id(hit), []).append((w, f, r))

    # اختيار أفضل الصور لكل كارت
    chosen = {}
    for cid, items in plan.items():
        items.sort(key=lambda t: -t[0])
        top = [t for t in items if t[0] >= 700] or items
        chosen[cid] = top[:MAX_PER_CARD]

    total_imgs = sum(len(v) for v in chosen.values())
    print('cards to update:', len(chosen), '| images:', total_imgs, '| unmatched diseases:', len(set(unmatched)))

    if dry:
        return

    card_by_id = {id(c): c for c in cards}
    os.makedirs(os.path.join(ROOT, 'images', 'amrad'), exist_ok=True)
    made = {}
    for seq, (cid, items) in enumerate(chosen.items(), 1):
        card = card_by_id[cid]
        key = crop_key(card.get('crop'))
        paths = []
        for i, (w, f, r) in enumerate(items, 1):
            out = 'images/amrad/amrad-ref-%s-%02d-%d.webp' % (key, seq, i)
            im = Image.open(f).convert('RGB')
            if im.width > MAXW:
                im = im.resize((MAXW, round(im.height * MAXW / im.width)), Image.LANCZOS)
            im.save(os.path.join(ROOT, out), 'WEBP', quality=QUALITY, method=6)
            paths.append(out)
        card['images'] = paths
        card['img_src'] = source_line(items[0][2])
        card['illus'] = ''
        made[card.get('name')] = (paths, card['img_src'])

    json.dump(data, io.open(data_path, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('json updated; cards:', len(made))

    # حقن في amrad.html
    def inject(html, media_cls, btn_cls, src_cls, body_cls):
        n = 0
        for name, (paths, src) in made.items():
            m = re.search(r'(<article class="[^"]*" data-name="%s"[^>]*>)' % re.escape(name), html)
            if not m:
                continue
            seg_start = m.end()
            seg_end = html.find('</article>', seg_start)
            seg = html[seg_start:seg_end]
            media = ''.join(
                '<button type="button"%s data-full="%s" aria-label="تكبير الصورة"><img src="%s" alt="%s"></button>'
                % (' class="am-z"' if btn_cls else '', p, p, name) for p in paths)
            if media_cls in seg:
                # ضيف الصور الجديدة على الموجود
                newseg = seg.replace('</div>', '</div>', 1)
                i = seg.find('</div>')  # نهاية أول media div
                newseg = seg[:i] + media + seg[i:]
                html = html[:seg_start] + newseg + html[seg_end:]
                n += 1
                continue
            block = ('<div class="%s">%s</div><p class="%s">%s</p>' % (media_cls, media, src_cls, src))
            newseg = seg.replace('<div class="%s">' % body_cls, block + '<div class="%s">' % body_cls, 1)
            html = html[:seg_start] + newseg + html[seg_end:]
            n += 1
        return html, n

    p = os.path.join(ROOT, 'amrad.html')
    s = io.open(p, encoding='utf-8').read()
    s2, n1 = inject(s, 'fg-media', False, 'fg-src', 'fg-body')
    io.open(p, 'w', encoding='utf-8').write(s2)
    print('amrad.html cards updated:', n1)

    n2 = 0
    for f in glob.glob(os.path.join(ROOT, 'amrad-crop-*.html')):
        s = io.open(f, encoding='utf-8').read()
        s2, n = inject(s, 'am-media', True, 'am-src', 'am-body')
        if n:
            io.open(f, 'w', encoding='utf-8').write(s2)
            n2 += n
    print('crop blocks updated:', n2)


if __name__ == '__main__':
    main()
