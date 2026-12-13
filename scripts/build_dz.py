# -*- coding: utf-8 -*-
"""بناء قسم «أمراض المحاصيل من المراجع» لموقع اجرو تيك.
يقرأ اللوحات المقصوصة من /downloads/cut/imgs، يحوّلها webp، يبني data/dz.json،
ثم يبني diseases.html وdiseases-2.html بنفس هوية الموقع.
"""
import os, re, json, glob, shutil
from PIL import Image

SRC = '/downloads/cut/imgs'
OUT = '/downloads/dz'
IMG = OUT + '/images/dz'
os.makedirs(IMG, exist_ok=True)
os.makedirs(OUT + '/data', exist_ok=True)

BOOKS = {
 'wheat-diseases-guide': ('أمراض القمح — SDSU', 'Wheat Diseases Identification Pocket Guide (SDSU Extension 03-2000-2018)'),
 'nmsu-diseases': ('الأمراض الشائعة — NMSU', 'Common Plant Diseases (New Mexico State University)'),
 'purdue-plant-problem': ('مصطلحات الأعراض — Purdue', 'Symptoms and Signs for Plant Problem Diagnosis (Purdue BP-164-W)'),
 'rice-icar-crri': ('أمراض الأرز — ICAR-CRRI', 'Diagnostic Guide for Rice Diseases (ICAR-NRRI)'),
 'maize-cimmyt': ('أمراض الذرة — CIMMYT', 'Maize Diseases: A Guide for Field Identification (CIMMYT)'),
 'potato-OMAF': ('أمراض البطاطس — OMAF', 'Potato Field Guide: Insects, Diseases and Defects (OMAF, Publication 823)'),
 'pestsmart-ebook': ('أعراض التشخيص — CABI', 'PestSmart Diagnostic Field Guide (CABI 2018, CC BY-NC)'),
 'kentucky-diagnosing': ('تشخيص المشاكل — Kentucky', 'Diagnosing Plant Problems (University of Kentucky ID-194)'),
 'illinois-managing-diseases': ('أمراض المحاصيل الحقلية — Illinois', 'Managing Diseases (University of Illinois Extension)'),
}

EN = {
 'التبقع-البني-تان-سبوت':'Tan spot','البياض-الدقيقي':'Powdery mildew','صدأ-الأوراق':'Leaf rust',
 'الصدأ-المخطط':'Stripe rust','صدأ-الساق':'Stem rust','تبقع-ستاجونوسبورا':'Stagonospora leaf and glume blotch',
 'عفن-الجذور-الشائع':'Common root rot','عفن-القدم-الفيوزاريومي':'Fusarium foot and crown rot',
 'تيك-أول':'Take-all','لفحة-السنابل-سكاب':'Fusarium head blight (scab)','التفحم-السائب':'Loose smut',
 'التفحم-الشائع':'Common bunt','الإرجوت':'Ergot','التخطيط-البكتيري':'Bacterial leaf streak',
 'موزايك-التخطيط-WSMV':'Wheat streak mosaic virus','التقزم-الأصفر-BYDV':'Barley yellow dwarf virus',
 'اللفحة-بلاست':'Rice blast','تبقع-بني':'Brown spot','لفحة-الغمد':'Sheath blight','عفن-الغمد':'Sheath rot',
 'التفحم-الكاذب':'False smut','البكانا-عفن-القدم':'Bakanae / foot rot','لفحة-البادرات':'Seedling blight',
 'اللفحة-البكتيرية':'Bacterial leaf blight','تنجرو-الأرز':'Rice tungro',
 'اللفحة-الإبرية':'Needle cast','لفحة-الفوموبسيس':'Phomopsis blight','الذبول-الوعائي':'Vascular wilt',
 'لفحة-النار-البكتيرية':'Fire blight','التبقع-البكتيري':'Bacterial leaf spot',
 'فيروس-تجعد-البنجر':'Beet curly top virus','موزايك-البرسيم':'Alfalfa mosaic virus',
 'لفحة-متأخرة':'Late blight','لفحة-مبكرة':'Early blight','ريزوكتونيا-قشرة-سوداء':'Rhizoctonia (black scurf)',
 'القشرة-الفضية':'Silver scurf','الجرب-الشائع':'Common scab','الجرب-المسحوقي':'Powdery scab',
 'العفن-الوردي':'Pink rot','التسريب-بيثيوم':'Pythium leak','العفن-الأبيض':'White mold',
 'العفن-الرمادي-بوتريتس':'Grey mold (Botrytis)','النقطة-السوداء':'Black dot','ذبول-الفرتيسيليوم':'Verticillium wilt',
 'العفن-الحلقي-البكتيري':'Bacterial ring rot','تبقع-الجلد':'Skin spot','عفن-الفوما':'Phoma rot',
 'العين-الوردية':'Pink eye','الفيرويد-الدرنة-المغزلية':'Potato spindle tuber viroid',
 'القمة-البنفسجية-أستر-يلوز':'Purple top / aster yellows','مكنسة-الساحرة':'Witches broom',
 'نيماتودا-تعقد-الجذور':'Root-knot nematode','نيماتودا-تقرح-الجذور':'Root lesion nematode',
 'تجعد-الأوراق-والنخر-الشبكي':'Leafroll and net necrosis','فيروسات-الموزايك-PVY':'Mosaic viruses / PVY',
 'عفن-الطرف':'End rot','التبقع-البني-الألترناري':'Alternaria brown spot','عفن-الساق-الهوائي':'Aerial stem rot',
}

def kind_of(name, book):
    if book == 'purdue-plant-problem':
        return 'مصطلح تشخيصي'
    n = name
    if 'فيروس' in n or 'موزايك' in n or 'تنجرو' in n or 'فيرويد' in n or 'التقزم' in n or 'التخطيط' in n and 'بكتيري' not in n:
        return 'فيروسي'
    if 'بكتيري' in n or 'بكتيرية' in n:
        return 'بكتيري'
    if 'نيماتودا' in n:
        return 'نيماتودا'
    if 'حشرة' in n or 'أكاروس' in n:
        return 'حشرة وأكاروس'
    return 'فطري'

def convert(src_path, dst_path, max_w=1400, max_kb=250):
    im = Image.open(src_path).convert('RGB')
    if im.width > max_w:
        im = im.resize((max_w, int(im.height * max_w / im.width)), Image.LANCZOS)
    q = 82
    while True:
        im.save(dst_path, 'WEBP', quality=q, method=6)
        if os.path.getsize(dst_path) <= max_kb * 1024 or q <= 45:
            break
        q -= 7
    return os.path.getsize(dst_path)

cards = []
seen = set()
for f in sorted(glob.glob(SRC + '/*.jpg')):
    base = os.path.basename(f)
    m = re.match(r'^(.*?)-(.*?)-(wheat-diseases-guide|nmsu-diseases|purdue-plant-problem|rice-icar-crri|maize-cimmyt|potato-OMAF|pestsmart-ebook|kentucky-diagnosing|illinois-managing-diseases)-ص(\d+)\.jpg$', base)
    if not m:
        continue
    ar, crop, book, page = m.group(1), m.group(2), m.group(3), int(m.group(4))
    key = (ar, book, page)
    if key in seen:
        continue
    seen.add(key)
    slug = re.sub(r'[^A-Za-z0-9]+', '-', '%s-%s-%d' % (book, ar.encode('ascii', 'ignore').decode() or 'dz', page))[:40]
    idx = len(cards) + 1
    fn = 'dz-%03d.webp' % idx
    size = convert(f, os.path.join(IMG, fn))
    cards.append({
        'id': 'dz-%03d' % idx, 'img': 'images/dz/' + fn, 'ar': ar.replace('-', ' '),
        'en': EN.get(ar, ''), 'crop': crop.replace('-', ' '),
        'kind': kind_of(ar, book), 'book': BOOKS[book][0], 'book_en': BOOKS[book][1], 'page': page,
        'src_file': base, 'kb': round(size / 1024),
    })

json.dump({'note': 'لوحات أمراض مقصوصة من كتب مراجع، مع المصدر ورقم الصفحة.',
           'count': len(cards), 'books': sorted({c['book'] for c in cards}),
           'crops': sorted({c['crop'] for c in cards}),
           'kinds': sorted({c['kind'] for c in cards}), 'cards': cards},
          open(OUT + '/data/dz.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('cards', len(cards), 'total MB', round(sum(c['kb'] for c in cards) / 1024, 1))
