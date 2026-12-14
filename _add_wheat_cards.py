# -*- coding: utf-8 -*-
"""كروت قمح جديدة (تان سبوت + أرگوت) + روابط الأسماء اللي اتأكدت."""
import io, json, os

ROOT = os.path.dirname(os.path.abspath(__file__))
d = json.load(io.open(os.path.join(ROOT, 'data', 'amrad.json'), encoding='utf-8'))
names = {(c['crop'], c['name']) for s in d['sections'] for c in s['cards']}

NEW = [
 dict(name='التان سبوت (Pyrenophora tritici-repentis)', crop='القمح', sec='fungal', kind='مرض فطري',
      en='Tan spot (Pyrenophora tritici-repentis)',
      symptoms=('بقع بنية صغيرة على الأوراق بتكبر وبتتحول لبقع تيان (بني فاتح) ميتة بحواف صفرا، '
                'وممكن يبان في مركز الإصابة نقطة سودا بحجم رأس الدبوس، والهالة الصفرا بتدي البقعة شكل معيّن '
                '(diamond). البقع بتندمج وتعمل مساحات كبيرة ميتة. على الحبوب ممكن يظهر «ردغة حمرا» (red smudge). '
                'الفطر بيبقى في بقايا المحصول والنجليات البرية. الفرق عن سبتوريا الأوراق: التان سبوت بقعه بحواف صفرا واضحة '
                'وأكثر زوايا من بقع الستاجونوسبورا.'),
      control=('أصناف قمح متحملة، دورة زراعية مع محصول غير عائل (مش قمح ولا نجليات زي wheatgrass وbromegrass والراي)، '
               'تشجيع تحلل بقايا المحصول لتقليل اللقاح، ورش مبيد فطري مسجّل على القمح بعد المسح ومراجعة صنف الحقل والطقس والتوقعات.'),
      actives=[], note='الكتاب مافيهوش صف مسجّل باسم «التان سبوت» على القمح — راجع الملصق ورقم التسجيل لأي مستحضر فطري مسجّل على القمح قبل الرش.',
      src='المصدر: Crop Protection Network — Tan spot of wheat — cropprotectionnetwork.org/encyclopedia/tan-spot-of-wheat'),
 dict(name='الأرگوت (Claviceps purpurea)', crop='القمح', sec='fungal', kind='مرض فطري',
      en='Ergot (Claviceps purpurea)',
      symptoms=('في أول الإصابة بعض الحبوب بتعدي بمرحلة «الندوة العسلية»: المبيض يتضخم ويطلع منه سائل أصفر لزج مليان جراثيم '
                'بيجذب الحشرات. بعدها المبيض بيتحول لأجسام فطرية صلبة غامقة (سكليروشيا) بطول حوالي ١.٢–١.٩ سم بتنمو مكان الحبة، '
                'ومن جوا أبيض أو كريمي أو رمادي. أحسن وقت للمسح آخر الموسم وقت التزهير والنضج. السكليروشيا سامة للإنسان والحيوان.'),
      control=('أصناف مقاومة، وتجنب زراعة السلالات عقيمة الذكر في أراضي فيها تاريخ إصابة. عدم استخدام تقاوى مزرعة (bin-run) '
               'والتأكد إن التقاوي مش ملوثة بالسكليروشيا؛ ومعاملة التقاوي الفطرية ممكن تقلل حيوية السكليروشيا لو الزراعة بتقاوي ملوثة مفيش منها بد. '
               'دورة زراعية مع عائل غير نجيلي، ودفن بقايا المحصول أعمق من ٣.٨ سم (١.٥ بوصة).'),
      actives=[], note='الأرگوت مكافحته بالتقاوي النظيفة والدورة الزراعية — مفيش مستحضر رش مسجّل عليه بالاسم في الكتاب.',
      src='المصدر: Crop Protection Network — Ergot of wheat — cropprotectionnetwork.org/encyclopedia/ergot-of-wheat'),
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
