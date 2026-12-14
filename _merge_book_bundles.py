# -*- coding: utf-8 -*-
"""دمج باكدجات الكتاب (خض/فاكهة) + باكدج ٥ (سمسم/أرز) في data/amrad.json."""
import io, json, os, re, csv
from PIL import Image

ROOT = os.path.dirname(os.path.abspath(__file__))
BUNDLES = [
    ('/tmp/b8/manifest.csv', ''),
    ('/tmp/b4s/manifest.csv', ''),
    ('/tmp/b5s/manifest.csv', ''),
    ('/tmp/b9/manifest.csv', ''),
    ('/tmp/fb/manifest.csv', ''),
    ('/tmp/sb/manifest.csv', ''),
    ('/tmp/rb/manifest.csv', ''),
    ('/tmp/b_agrobatch4book70010fec/manifest.csv', 'الخض'),
    ('/tmp/b_group_fruit_1f8db6619/package_fruit_1/manifest.csv', 'الفاكهة'),
    ('/tmp/b_group_fruit_2fb2f075b/package_fruit_2/manifest.csv', 'الفاكهة'),
    ('/tmp/b_group_fruit_33652a541/package_fruit_3/manifest.csv', 'الفاكهة'),
    ('/tmp/b_fruit4/package_fruit_4/manifest.csv', 'الفاكهة'),
    ('/tmp/b_fruit5/package_fruit_5/manifest.csv', 'الفاكهة'),
    ('/tmp/b_batch5/manifest.csv', ''),
    ('/tmp/b_veg7/package_veg_7/manifest.csv', 'الخض'),

    ('/tmp/b_veg6/package_veg_6/manifest.csv', 'الخض'),

    ('/tmp/b_veg5/package_veg_5/manifest.csv', 'الخض'),

    ('/tmp/b_veg4/package_veg_4/manifest.csv', 'الخض'),

    ('/tmp/b_wb2/manifest.csv', ''),
    ('/tmp/b_batch6/manifest.csv', ''),
    ('/tmp/b_veg3/package_veg_3/manifest.csv', 'الخض'),

    ('/tmp/b_group_veg_2add69dcb/package_veg_2/manifest.csv', 'الخض'),
    ('/tmp/b_agrotech_cards_01_wheat_barley59cbb778/manifest.csv', ''),

    ('/tmp/b_veg1/package_veg_1/manifest.csv', 'الخض'),

]

d = json.load(io.open(os.path.join(ROOT, 'data', 'amrad.json'), encoding='utf-8'))
idx = {(c['crop'], c['name']): c for s in d['sections'] for c in s['cards']}

SKIP_FILES = {'amrad-olive-p125', 'amrad-onion-06-purple-blotch-2'}

EXCLUDE = {('الشعير', 'البياض الدقيقي'), ('الشعير', 'الصدأ الأصفر'), ('الشعير', 'التبقع البني (تان سبوت)')}

ALIAS = {('الشعير', 'تبقع الأوراق (الرينكوسبوريوم)'): ('الشعير', 'تبقع الرينكوسبوريوم (لفحة الأوراق) في الشعير'),
         ('الشعير', 'الرامولاريا'): ('الشعير', 'تبقع الرامولاريا في الشعير')}

ALIAS.update({
    ('القمح', 'صدأ الساق الأسود'): ('القمح', 'الصدأ الأسود (صدأ الساق)'),
    ('القمح', 'صدأ الورقة (الصدأ البني)'): ('القمح', 'الصدأ البني'),
    ('القمح', 'التفحم السائب'): ('القمح', 'التفحم السائب في القمح'),
    ('القمح', 'البياض الدقيقي'): ('القمح', 'البياض الدقيقى'),
    ('القمح', 'لفحة الرأس الفيوزارمية'): ('القمح', 'لفحة السنبلة الفيوزاريومية (FHB)'),
    ('الشعير', 'التبقع الشبكي'): ('الشعير', 'التبقع الشبكي في الشعير'),
})

ALIAS.update({
    ('القمح', 'التفحم المغطى (الشائع)'): ('القمح', 'التفحم العادي'),
    ('القمح', 'تبقع الأوراق والسنابل (ستاجونوسبورا)'): ('القمح', 'تبقع الجلومات (سبتوريا نودورم)'),
    ('القمح', 'اللفحة السبتورية (تبقع الأوراق)'): ('القمح', 'التبقع السبتوري (القنابع)'),
    ('القمح', 'التان سبوت (تبقع الأوراق)'): ('القمح', 'التان سبوت (Pyrenophora tritici-repentis)'),
    ('القمح', 'الأرگوت'): ('القمح', 'الأرگوت (Claviceps purpurea)'),
})

ALIAS.update({
    ('الأرز', 'اللفحة (Blast)'): ('الأرز', 'لفحة الأرز (البلاست)'),
    ('الأرز', 'لفحة الرقبة'): ('الأرز', 'لفحة الأرز (البلاست)'),
    ('الأرز', 'لفحة الغمد'): ('الأرز', 'لفحة الغمد في الأرز'),
    ('الأرز', 'التبقع البني'): ('الأرز', 'التبقع البني في الأرز'),
    ('الأرز', 'البكانة (عفن القدم)'): ('الأرز', 'عفن القدم واستطالة البادرات (الباكانا)'),
    ('الأرز', 'اللفحة البكتيرية'): ('الأرز', 'اللفحة البكتيرية في الأرز'),
    ('الأرز', 'التنجرو'): ('الأرز', 'تنجرو الأرز'),
    ('الذرة', 'التبقع الرمادي'): ('الذرة', 'التبقع الرمادي (سيركوسبورا) في الذرة'),
    ('الذرة', 'تفحم الرأس'): ('الذرة', 'تفحم الرأس في الذرة'),
    ('الذرة', 'العفن الفحمي'): ('الذرة', 'عفن الساق الفحمي في الذرة'),
    ('الذرة', 'اللفحة الورقية (تيرسيكم)'): ('الذرة', 'اللفحة الورقية (تيرسيكم) في الذرة'),
    ('الذرة', 'التاج المجنون'): ('الذرة', 'التاج المجنون في الذرة'),
    ('الذرة', 'عفن الساق البكتيري'): ('الذرة', 'عفن الساق البكتيري في الذرة'),
})

ALIAS.update({
    ('العدس', 'الأنثراكنوز'): ('العدس', 'الأنثراكنوز في العدس'),
    ('العدس', 'لفحة الأسكوكيتا'): ('العدس', 'التبقع الأسكوكيتا في العدس'),
    ('العدس', 'العفن الرمادي (البوتريتس)'): ('العدس', 'العفن الرمادي في العدس'),
    ('العدس', 'لفحة الستيمفيليوم'): ('العدس', 'لفحة الستيمفيليوم في العدس'),
    ('العدس', 'التبقع البكتيري'): ('العدس', 'التبقع البكتيري في العدس'),
    ('العدس', 'البياض الدقيقي'): ('العدس', 'البياض الدقيقي في العدس'),
    ('العدس', 'العفن الأبيض (سكليروتينيا)'): ('العدس', 'العفن الأبيض في العدس'),
    ('الحمص', 'لفحة الأسكوكيتا'): ('الحمص', 'لفحة الأسكوكيتا في الحمص'),
    ('عباد الشمس', 'الصدأ في عباد الشمس'): ('دوار الشمس', 'الصدأ في عباد الشمس'),
})

ALIAS.update({
    ('عباد الشمس', 'العفن الفحمي (تعفن الجذور والتاج)'): ('دوار الشمس', 'العفن الفحمي في عباد الشمس (تفحم الساق)'),
    ('عباد الشمس', 'الصدأ'): ('دوار الشمس', 'الصدأ في عباد الشمس'),
    ('عباد الشمس', 'عفن القرص (ريزوبس)'): ('دوار الشمس', 'عفن الرأس بالريزوبس في عباد الشمس'),
    ('السمسم', 'تبقع الأوراق (سيركوسبورا)'): ('السمسم', 'التبقع الأبيض في السمسم (سيركوسبورا)'),
    ('السمسم', 'الذبول (فيوزاريوم)'): ('السمسم', 'الذبول الفيوزاريومي في السمسم'),
    ('السمسم', 'البياض الدقيقي'): ('السمسم', 'البياض الدقيقي في السمسم'),
    ('السمسم', 'التبقع البكتيري'): ('السمسم', 'التبقع البكتيري في السمسم'),
    ('بنجر السكر', 'تبقع الأوراق السيركوسبوري'): ('بنجر السكر', 'تبقع الأوراق (سركسبورا)'),
    ('قصب السكر', 'العفن الأحمر'): ('قصب السكر', 'العفن الأحمر في قصب السكر'),
    ('قصب السكر', 'التفحم'): ('قصب السكر', 'التفحم السوطي في قصب السكر'),
    ('قصب السكر', 'الذبول (سيفالوسبوريوم)'): ('قصب السكر', 'الذبول (سرطان الساق) في قصب السكر'),
    ('قصب السكر', 'الموزاييك'): ('قصب السكر', 'موزاييك قصب السكر'),
    ('فول الصويا', 'الذبول (فيوزاريوم)'): ('فول الصويا', 'الذبول الفيوزاريومي في فول الصويا'),
    ('فول الصويا', 'موزاييك فول الصويا (فيروس)'): ('فول الصويا', 'موزاييك فول الصويا (فيروس)'),
    ('فول الصويا', 'تبقع الأوراق (سيركوسبورا سوجينا)'): ('فول الصويا', 'تبقع عين الضفدع في فول الصويا'),
})

added = 0
for man, book in BUNDLES:
    base = os.path.dirname(man)
    for r in csv.DictReader(io.open(man, encoding='utf-8-sig')):
        f = (r.get('file') or r.get('filename') or '').strip()
        p = f if os.path.isabs(f) else os.path.join(base, f)
        if not os.path.exists(p):
            p = os.path.join(base, 'images', os.path.basename(f))
        crop = r['crop_ar'].strip()
        dis = r['disease_ar'].strip()
        if os.path.splitext(os.path.basename(f))[0] in SKIP_FILES:
            print('SKIP-FILE', crop, dis, os.path.basename(f)); continue
        if (crop, dis) in EXCLUDE:
            print('SKIP', crop, dis); continue
        card = idx.get(ALIAS.get((crop, dis), (crop, dis)))
        if not card:
            print('NO CARD', crop, dis); continue
        if book:
            m = re.search(r'صفحة\s*(\d+)', r.get('credit', '') + ' ' + r.get('source_page', ''))
            page = m.group(1) if m else '?'
            src = 'المصدر: أمراض النبات · %s — ص%s' % (book, page)
        else:
            cr = r.get('credit', '').strip()
            if cr.startswith('صورة: '):
                cr = cr[len('صورة: '):]
            cr = cr[len('المصدر:'):].strip() if cr.startswith('المصدر:') else cr
            src = 'المصدر: ' + cr
        name = os.path.splitext(os.path.basename(f))[0].lower().replace(' ', '-')
        out = 'images/amrad/%s.webp' % name
        im = Image.open(p).convert('RGB')
        if im.width > 800:
            im = im.resize((800, int(im.height * 800 / im.width)), Image.LANCZOS)
        im.save(os.path.join(ROOT, out), 'WEBP', quality=75, method=4)
        imgs = card.setdefault('images', [])
        if out not in imgs:
            imgs.append(out)
            added += 1
        cur = (card.get('img_src') or '').strip()
        if src not in cur:
            card['img_src'] = (cur + ' + ' + src) if cur else src

json.dump(d, io.open(os.path.join(ROOT, 'data', 'amrad.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
cs = [c for s in d['sections'] for c in s['cards']]
print('added', added, '| cards with images', sum(1 for c in cs if c.get('images')), '/', len(cs))
