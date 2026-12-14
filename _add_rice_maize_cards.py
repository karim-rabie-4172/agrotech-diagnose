# -*- coding: utf-8 -*-
"""كروت ذرة جديدة (تيرسيكم + تاج مجنون + عفن الساق البكتيري) قبل دمج باكدج الأرز/الذرة."""
import io, json, os

ROOT = os.path.dirname(os.path.abspath(__file__))
d = json.load(io.open(os.path.join(ROOT, 'data', 'amrad.json'), encoding='utf-8'))
names = {(c['crop'], c['name']) for s in d['sections'] for c in s['cards']}

NEW = [
    dict(name='اللفحة الورقية (تيرسيكم) في الذرة', crop='الذرة', sec='fungal', kind='مرض فطري',
         en='Northern corn leaf blight (Exserohilum turcicum)',
         symptoms=('بقع طويلة بيضاوية (شكل السيجار) رمادية-خضرا بتتحول بني فاتح، بتبدأ على الأوراق السفلية '
                   'وبتكبر وبتلتحم مع بعضها فبتجفف مساحات كبيرة من الورقة. البقع القديمة بتبقى بنية ميتة '
                   'وبتبان عليها حلقات باهتة. المرض بيشتد في الجو الرطب المعتدل الحرارة وفي الزراعات الكثيفة، '
                   'واللقاح بيبقى في بقايا المحصول.'),
         control=('هجن مقاومة أو متحملة، دورة زراعية وتقليب بقايا المحصول لتحلل أسرع، تجنب الزراعة الكثيفة '
                  'والري بالرش آخر النهار، ومتابعة الأوراق السفلية من بداية التزهير، ورش فطري مسجّل على الذرة '
                  'في الأصناف الحساسة عند أول الأعراض.'),
         actives=[], note='الكتاب مافيهوش صف مستحضر مسجّل بالاسم على الذرة لهذا المرض — راجع الملصق ورقم التسجيل قبل الرش.',
         src='المصدر: Pests and Diseases of Rice, Maize and Potato – A Pictorial Guide for Field Identification (NPPC Bhutan) — ص44'),
    dict(name='التاج المجنون في الذرة', crop='الذرة', sec='fungal', kind='مرض فطري',
         en='Crazy top (Sclerophthora macrospora)',
         symptoms=('نباتات قصيرة والنورة بتتفرع لسيور ورقية كتير بدل الكوز الطبيعي، والأوراق بتتلاصق وبتاخد لون '
                   'أخضر فاتح أو أصفر، وممكن يظهر نمو زغبي على السطح السفلي. النبات المصاب بيفضل قصير ومش بيكوّن كوز سليم. '
                   'بيظهر في الأراضي المنخفضة اللي بتتغرق والري الغزير.'),
         control=('صرف الحقول وتجنب الأراضي المنخفضة اللي بيتجمع فيها الماء، وتقليل الري الغزير في الشتلات الصغيرة، '
                  'وإزالة النباتات المصابة. الوقاية بالصرف أهم من أي رش.'),
         actives=[], note='مفيش مستحضر مسجّل — الوقاية بالصرف وتجنب الغدق.',
         src='المصدر: Diseases of Field Crops and Their Management (TNAU) — ص61'),
    dict(name='عفن الساق البكتيري في الذرة', crop='الذرة', sec='fungal', kind='مرض بكتيري',
         en='Bacterial stalk rot of maize (Erwinia / Dickeya)',
         symptoms=('ذبول مفاجئ وسريع للنبات، الأوراق بتصفر وبتجف من القمة لتحت، وفي الساق تعفن طري كريه الرايحة '
                   'في السلاميات السفلية قريب من سطح التربة، والنبات ممكن ينكسر من عندها. بيظهر بعد أمطار غزيرة '
                   'أو ري غزير في جو حار، وغالباً بعد جرح الساق.'),
         control=('تجنب الإفراط في الري والتسميد النيتروجيني الزائد، صرف جيد للحقل، تجنب جرح الساق أثناء الخدمة، '
                  'إزالة النباتات المصابة من الحقل، ودورة زراعية مع محصول غير عائل.'),
         actives=[], note='مفيش مستحضر مسجّل للعفن البكتيري — الوقاية بالري والصرف.',
         src='المصدر: Diseases of Field Crops and Their Management (TNAU) — ص68'),
]

fungal = next(s for s in d['sections'] if s['key'] == 'fungal')
added = 0
for c in NEW:
    if (c['crop'], c['name']) in names:
        continue
    c.update({'shared': '', 'reason': '', 'images': [], 'img_src': ''})
    fungal['cards'].append(c)
    added += 1
json.dump(d, io.open(os.path.join(ROOT, 'data', 'amrad.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('cards added', added, '| total', sum(len(s['cards']) for s in d['sections']))
