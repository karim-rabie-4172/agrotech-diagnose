# -*- coding: utf-8 -*-
import io, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import importlib.util
spec = importlib.util.spec_from_file_location('bsp', os.path.join(os.path.dirname(os.path.abspath(__file__)), '_build_service_pages.py'))
bsp = importlib.util.module_from_spec(spec); spec.loader.exec_module(bsp)

ROOT = os.path.dirname(os.path.abspath(__file__))
crops = json.load(io.open(os.path.join(ROOT, 'data/crops.json'), encoding='utf-8'))
key2ar = {c['key']: c.get('name') for c in crops if c.get('key')}
var = json.load(io.open(os.path.join(ROOT, 'data/crop-varieties.json'), encoding='utf-8'))

def cards(items):
    out = ['<div class="cg" style="margin-top:18px">']
    for t, d, h, c in items:
        out.append('<div class="cc"><span class="ci" style="background:%s">•</span><h3>%s</h3><p>%s</p>'
                   '<a class="cbtn" href="%s">افتح</a></div>' % (c, t, d, h))
    out.append('</div>')
    return ''.join(out)

def crops_grid(keys):
    out = ['<div class="cg" style="margin-top:16px">']
    for k in keys:
        ar = key2ar.get(k)
        if not ar:
            continue
        out.append('<div class="cc"><h3>%s</h3><a class="cbtn" href="crop-%s.html">صفحة المحصول</a></div>' % (ar, k))
    out.append('</div>')
    return ''.join(out)

NOTE = ('<p class="note">اللي على الموقع من الكتاب أو من ملفات المهندس كريم. أي رقم مش موجود في المصدر '
        'مكتوب جنبه «غير مذكور» — مفيش أرقام من عندنا.</p>')

def write(fn, title, desc, h1, kick, lead, img, body):
    io.open(os.path.join(ROOT, fn), 'w', encoding='utf-8').write(
        bsp.page(title, desc, h1, bsp.CRUMB, body, img=img, kick=kick, lead=lead))

# 1) الخدمات
write('services.html', 'خدمات أجرو تيك جروب — تشخيص ومكافحة وبرامج | أجرو تيك',
      'خدمات أجرو تيك: تشخيص أمراض وآفات، برامج مكافحة، ري، تقاوي وأصناف، خضروات ورقية، أعشاب، زراعة عضوية وزراعة ذكية.',
      'الخدمات', 'من التشخيص للبرنامج', 'كل خدمة على الموقع في مكان واحد: تشخيص، برنامج مكافحة، وبرامج الرش لكل محصول.',
      'products.webp',
      cards([
        ('مكافحة الآفات', 'تشخيص العَرَض وبناء برنامج مكافحة بمستحضرات مسجّلة بمعدلاتها.', 'pest-control.html', '#E8F5EC;color:#1E7B45'),
        ('تشخيص الأمراض', 'بطاقات أمراض بالصور لكل محصول، والأعراض والفرق بين الأمراض المتشابهة.', 'amrad.html', '#FDF1E4;color:#B25C10'),
        ('شخّص من صورة', 'ارفع صورة العَرَض وهات أقرب ٣ تشخيصات بالمواد الفعالة.', 'camera.html', '#E8F1FA;color:#1B6FB8'),
        ('برامج الرش', 'برنامج لكل محصول ولكل آفة، بالتوقيت والمعدل وفترة الأمان.', 'programs.html', '#F0EDF8;color:#5B3FA8'),
        ('الري', 'حسابات المحلول والوحدات وعسرة الماء، ونظم الري.', 'irrigation.html', '#E7F4F7;color:#1B6C86'),
        ('التقاوي والأصناف', 'الأصناف المزروعة في مصر ومواعيد الزراعة.', 'seeds.html', '#FBF3E0;color:#8A5A12'),
        ('الخضروات الورقية', 'محاصيل الأوراق في مكان واحد.', 'leafy-vegetables.html', '#EDF6E6;color:#3F7A1E'),
        ('الأعشاب', 'أعشاب وتوابل بصفحات محصول كاملة.', 'herbs.html', '#F2F0E4;color:#6B6420'),
        ('الزراعة العضوية', 'المكافحة الحيوية والأعداء الطبيعية والبدائل.', 'organic.html', '#EAF6EC;color:#1E7B45'),
        ('الزراعة الذكية', 'توقعات الجو، تنبيهات الرش، والتشخيص بالصورة.', 'smart-agriculture.html', '#E9EEFA;color:#2B4C9B'),
      ]) + NOTE)

# 2) الري
write('irrigation.html', 'الري وحسابات المحاليل — أجرو تيك جروب',
      'حسابات الري ومحلول الرش: الوحدات، عسرة الماء، الخلط، وبرامج التسميد داخل صفحات المحاصيل.',
      'الري', 'الحساب قبل الرشة', 'نظام الري بيحدد طريقة التسميد وبرنامج المكافحة. الصفحة دي بتوصّلك لحسابات الري والمحاليل على الموقع.',
      'products.webp',
      cards([
        ('حاسبة محلول الرش', 'احسب كمية المستحضر على حجم الماء اللي عندك.', 'spray-calc.html', '#E7F4F7;color:#1B6C86'),
        ('الخزان والخلط', 'حسابات الخزان وقواعد الخلط بين المستحضرات.', 'mix.html', '#E7F4F7;color:#1B6C86'),
        ('عسرة الماء', 'الماء العسِر بيقلل فاعلية ناس كتير من المستحضرات — اعرف ماءك.', 'water-hardness.html', '#E7F4F7;color:#1B6C86'),
        ('تحويل الوحدات', 'فدان/هكتار، لتر/جالون، سم/بوصة.', 'convert.html', '#E7F4F7;color:#1B6C86'),
        ('برامج التسميد', 'برنامج التسميد لكل محصول جوّه صفحة المحصول.', 'crops.html', '#E8F5EC;color:#1E7B45'),
        ('متبقيات التصدير', 'فترة الأمان قبل الحصاد حسب المستحضر.', 'residues.html', '#FDECEC;color:#B23A3A'),
      ]) + NOTE)

# 3) التقاوي والأصناف
vkeys = [k for k in var.keys() if k in key2ar]
write('seeds.html', 'التقاوي والأصناف المزروعة في مصر — أجرو تيك',
      'أصناف المحاصيل المزروعة في مصر ومواعيد الزراعة لكل محصول.',
      'التقاوي والأصناف', 'الصنف قبل الموسم', 'لكل محصول أصناف مزروعة في مصر ومواعيد زراعة — الصفحة دي بتجمعهم.',
      'library.webp',
      cards([
        ('مواعيد الزراعة', 'ميعاد الزراعة لكل محصول في العروات المختلفة.', 'planting.html', '#FBF3E0;color:#8A5A12'),
        ('خريطة الموسم', 'إيه اللي بيتزرع وإمتى، شهر بشهر.', 'season.html', '#FBF3E0;color:#8A5A12'),
        ('دليل المحاصيل', 'كل محصول بصفحته: الأصناف، الزراعة، الأمراض، البرنامج.', 'crops.html', '#E8F5EC;color:#1E7B45'),
      ]) + '<h2 style="margin-top:22px">محاصيل عندها أصناف على الموقع (%d)</h2>' % len(vkeys) + crops_grid(vkeys) + NOTE)

# 4) الخضروات الورقية
leafy = ['lettuce', 'spinach', 'arugula', 'chard', 'celery', 'coriander', 'dill', 'parsley']
write('leafy-vegetables.html', 'الخضروات الورقية — أجرو تيك جروب',
      'صفحات الخضروات الورقية: الخس، السبانخ، الجرجير، السلق، الكرفس، الكزبرة، الشبت، البقدونس.',
      'الخضروات الورقية', 'محاصيل الأوراق', 'محاصيل بتتحصد ورقها: لكل واحدة صفحة محصول بالأصناف والزراعة والأمراض والبرنامج.',
      'library.webp',
      '<h2>المحاصيل</h2>' + crops_grid(leafy) + NOTE)

# 5) الأعشاب
herbs = ['caraway', 'coriander', 'dill', 'fenugreek', 'parsley']
write('herbs.html', 'الأعشاب والتوابل — أجرو تيك جروب',
      'صفحات الأعشاب والتوابل: الكراوية، الكزبرة، الشبت، الحلبة، البقدونس.',
      'الأعشاب والتوابل', 'محاصيل في تاب لوحدها', 'الأعشاب ليها صفحات محصول زي أي محصول تاني: الزراعة والأمراض والبرنامج.',
      'library.webp',
      '<h2>المحاصيل</h2>' + crops_grid(herbs) + NOTE)

# 6) الزراعة العضوية
write('organic.html', 'الزراعة العضوية والمكافحة الحيوية — أجرو تيك',
      'المكافحة الحيوية والأعداء الطبيعية والبدائل البيولوجية في الزراعة العضوية.',
      'الزراعة العضوية', 'المكافحة الحيوية', 'المكافحة العضوية مبنية على الأعداء الطبيعية والمستحضرات الحيوية — الصفحة دي بتجمع اللي على الموقع.',
      'articles.webp',
      cards([
        ('المكافحة الحيوية', 'الفطريات والبكتيريا المفيدة والاستخدام الحقلي.', 'biocontrol.html', '#EAF6EC;color:#1E7B45'),
        ('الأعداء الطبيعية', 'المفترسات والمتطفلات وإزاي تحافظ عليها.', 'enemies.html', '#EAF6EC;color:#1E7B45'),
        ('خريطة المستحضرات الحيوية', 'أنواع المستحضرات الحيوية ومجال كل واحد.', 'article-biopesticides-map.html', '#EAF6EC;color:#1E7B45'),
        ('Trichoderma', 'الفطر اللي بيحمي الجذور — الاستخدام والخلط.', 'article-trichoderma.html', '#EAF6EC;color:#1E7B45'),
        ('Bacillus thuringiensis', 'Bt لليرقات — على إيه وبيشتغل إزاي.', 'article-bacillus-thuringiensis.html', '#EAF6EC;color:#1E7B45'),
        ('الأحماض العضوية', 'دورها في البرامج الحيوية.', 'article-organic-acids.html', '#EAF6EC;color:#1E7B45'),
      ]) + NOTE)

# 7) الزراعة الذكية
write('smart-agriculture.html', 'الزراعة الذكية — توقعات وتنبيهات وتشخيص بالصورة | أجرو تيك',
      'أدوات الزراعة الذكية: توقعات الجو، تنبيهات الرش، التشخيص بالصورة، وتقويم العمليات.',
      'الزراعة الذكية', 'قرار في الوقت المناسب', 'أدوات على الموقع بتاخد بيانات الجو والصورة والتقويم وتساعدك تقرر إمتى ترش وإمتى تستنى.',
      'articles.webp',
      cards([
        ('توقعات الجو', 'حالة الجو للفترة الجاية قبل ما تحدد رشة.', 'forecast.html', '#E9EEFA;color:#2B4C9B'),
        ('جو الرش', 'الرياح والحرارة والرطوبة: هل الوقت مناسب للرش؟', 'spray-weather.html', '#E9EEFA;color:#2B4C9B'),
        ('تنبيهات', 'تنبيهات الرش والتذكيرات.', 'alerts.html', '#E9EEFA;color:#2B4C9B'),
        ('شخّص من صورة', 'صورة العَرَض → أقرب تشخيصات بالمواد الفعالة.', 'camera.html', '#E8F1FA;color:#1B6FB8'),
        ('تقويم العمليات', 'مواعيد العمليات الزراعية على مدار السنة.', 'calendar.html', '#E9EEFA;color:#2B4C9B'),
        ('نسخة تعمل من غير نت', 'الموقع بيشتغل كتطبيق على الموبايل.', 'offline.html', '#EEF1EA;color:#1E4620'),
      ]) + NOTE)
print('pages written')
