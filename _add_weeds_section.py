# -*- coding: utf-8 -*-
"""قسم «حشائش» جوه صفحة المحصول — كروت بنفس ستايل كروت الأمراض.
البيانات: data/weeds-species.json (أنواع + صور + كريدت + مبيدات لكل محصول)
         data/crop-weeds.json (جداول توصيات لجنة المبيدات لكل محصول)
"""
import io, json, os, re, html, sys

def _crop_names():
    out = {}
    try:
        cc = json.load(open('data/crop-content.json', encoding='utf-8'))
        for k, v in cc.items():
            if isinstance(v, dict) and v.get('name_ar'):
                out[k] = v['name_ar']
    except Exception:
        pass
    return out


CROP_AR = _crop_names()

CROPS = {
    'wheat': {'key': 'wheat', 'ar': 'القمح', 'badge': '#946f10'},
    'tomato': {'key': 'tomato', 'ar': 'الطماطم', 'badge': '#946f10'},
}

# ---------------------------------------------------------------- محتوى الكروت
# cycle: دورة الحياة | desc: الوصف والضرر | cultural/manual/mechanical: المكافحة
CONTENT = {
'Rumex dentatus': dict(
 cycle='حولية إلى ثنائية الحول',
 desc='أوراقه السفلية طويلة مفصّصة زي اللسان، وبيطلع منه ساق عليه نورات خضرا بتتحول لبنّي محمر مع البذور. جذره وتدي غليظ داخل في الأرض، فالعزيق السطحي بيقطعه ويرجع ينبت تاني. بينافس القمح على الماء والغذاء، وبيزحم السنابل، وبيظهر أكتر في الأراضي المروية بالغمر وعلى حواف الحقول والمساقي.',
 cultural='تقاوي قمح نظيفة معتمدة، ودورة زراعية مع محصول مختلف (بقوليات أو خضر) تكسر دور الحشيشة، وتسميد وري متوازن يخلّي المحصول ينافس.',
 manual='نقاوة باليد في البؤر الأولى قبل التزهير، وقلع الجذر مع النبات لأن الجزء العلوي لوحده بيرجع.',
 mechanical='حرث عميق قبل الزراعة يطلّع الجذور للسطح، وتكرار الحرث لقتل الإنباتات الأولى، وتنظيف آلات الحصاد قبل الخروج من الحقل.'),
'Melilotus indicus': dict(
 cycle='حولية شتوية',
 desc='بقولي حولي بأوراق ثلاثية وسنابل زهرية صفرا صغيرة بريحة حلوة قوية. بينمو بسرعة في الشتاء وبيطلع أطول من القمح فيزحمه على الضوء، وبذوره صلبة وبتفضل حية في التربة سنين.',
 cultural='تقاوي نظيفة ودورة زراعية، وتنظيف الأراضي المهملة والجسور حوالين الحقل لأنها مصدر بذور للموسم الجاي.',
 manual='القطع أو النقاوة باليد قبل التزهير، لأن بعد التزهير البذور بتتكوّن وتتنشر.',
 mechanical='حرث متكرر للمرقد، وغربلة التقاوي للتخلص من بذور الحندقوق الصغيرة.'),
'Malva parviflora': dict(
 cycle='حولية',
 desc='نبات مفترش بأوراق مستديرة مفصّصة حوافها مسننة وأزهار صغيرة بيضا لبنفسجي. بيفرش على الأرض وبيغطي مساحات كبيرة بين السطور ومسافات الري، وجذره وتدي غليظ بيرجع ينبت لو القطع كان سطحي.',
 cultural='تقاوي نظيفة، وكثافة زراعة مناسبة تخلّي المحصول يغطي الأرض وينافس، ودورة زراعية.',
 manual='إزالة باليد أو بالعزق مع الجذر قبل التزهير.',
 mechanical='عزيق سطحي متكرر وهو صغير، وحرث المرقد قبل الزراعة.'),
'Silybum marianum': dict(
 cycle='حولية إلى ثنائية الحول',
 desc='شوك بأوراق كبيرة لامعة عليها خطوط بيضا واضحة وحوافها شوكية، وأزهاره بنفسجية. بيطلع في الأراضي المهملة وحواف الحقول، وبيزحم القمح وبيصعّب الحصاد بشوكه.',
 cultural='تنظيف حواف الحقول والجسور من النباتات قبل التزهير، لأنها مصدر بذور الموسم الجديد.',
 manual='قطع أو قلع باليد بقفاز قبل تفتّح الأزهار.',
 mechanical='حرث حواف الحقول والمراقد وتقليب التربة قبل الزراعة.'),
'Chenopodium album': dict(
 cycle='حولية',
 desc='نبات سريع النمو بأوراق مثلثة عليها طبقة بيضا دقيقية زي الطحين، وبيطلع سنبلة زهرية كثيفة. بذوره بالملايين وبتفضل حية في التربة سنين، وبيطلع مبكر وبيزحم المحصول في أول الموسم.',
 cultural='تقاوي نظيفة، وسماد بلدي متحلل ناضج (السماد غير المتحلل بينقل بذور)، ودورة زراعية.',
 manual='نقاوة يدوية وهو صغير قبل التزهير.',
 mechanical='مرقد نظيف وحرث متكرر لقتل الإنباتات الأولى.'),
'Polygonum aviculare': dict(
 cycle='حولية',
 desc='نبات زاحف على الأرض بساق رفيعة متفرعة، أوراقه صغيرة بيضاوية وأزهاره صغيرة في آباط الأوراق. بيتحمل الوطء والرعي، وبيفرش في مسافات الري وبيغطي الجور.',
 cultural='الزراعة على سطور تسهّل النقاوة، وضبط مسافات الري وتقليل الأماكن اللي الماء بيقف فيها.',
 manual='نقاوة يدوية قبل التزهير.',
 mechanical='عزيق بين السطور وتكراره بعد كل رية.'),
'Anagallis arvensis': dict(
 cycle='حولية',
 desc='نبات صغير زاحف بأوراق صغيرة متقابلة وأزهار حمرا برتقالية بتفتح في الشمس وتقفل في الجو الغايم. بينمو بين السطور وبيزحم البادرات في أول الموسم.',
 cultural='تقاوي نظيفة وكثافة زراعة مناسبة.',
 manual='نقاوة يدوية، وسهل القلع باليد وهو صغير.',
 mechanical='حرث سطحي وعزيق مبكر.'),
'Capsella bursa-pastoris': dict(
 cycle='حولية',
 desc='نبات صغير وردة أوراقه مفصّصة، وبيطلع ساق عليه قرون مثلثة الشكل زي الكيس. بذوره كتيرة وبتنبت على مدار السنة، وبيزهر بسرعة قبل ما المحصول يخلص.',
 cultural='تقاوي نظيفة ودورة زراعية.',
 manual='نقاوة قبل تكوين القرون.',
 mechanical='حرث وعزيق مبكر.'),
'Avena fatua': dict(
 cycle='حولية',
 desc='نجيلة بتشبه القمح جداً في أول نموها؛ أوراقها من غير أذينات واللسان غشائي، وسنبلتها مفتوحة وحبوبها بتنزل على الأرض لما تنضج. من أخطر حشائش القمح: بتنافس على الماء والغذاء، وبترقّد المحصول، وحبوبها بتخلط مع التقاوي.',
 cultural='تقاوي قمح نظيفة معتمدة (أهم خطوة)، وتأخير الزراعة شوية في الأراضي الموبوءة، ودورة زراعية بمحصول مختلف.',
 manual='نقاوة البؤر الأولى باليد قبل التزهير، وإعدام النباتات المقلوعة بعيد عن الحقل.',
 mechanical='تنظيف آلات الحصاد والدراس بين الحقول، وحرث المرقد قبل الزراعة.'),
'Lolium temulentum': dict(
 cycle='حولية',
 desc='نجيلة سنبلتها مسطحة وبتشبه القمح جداً، وحبوبها كبيرة. خطرها إن حبوبها سامة لو خلطت مع القمح في الدقيق، وبتقلل المحصول وبتنقل فطريات مع البذور.',
 cultural='تقاوي نظيفة معتمدة وغربلة التقاوي، ودورة زراعية.',
 manual='نقاوة يدوية قبل التزهير وإعدام النباتات المقلوعة.',
 mechanical='تنظيف آلات الحصاد والدراس، وغربلة المحصول بعد الحصاد.'),
'Phalaris minor': dict(
 cycle='حولية',
 desc='نجيلة أوراقها ناعمة وسنبلتها أسطوانية كثيفة. بتنمو بسرعة في الشتاء وبتزحم القمح في السطور، وفيها مقاومة لبعض مبيدات النجيليات، فالمكافحة المتكاملة أهم من الرش لوحده.',
 cultural='تقاوي نظيفة، وزراعة في الميعاد بكثافة مناسبة، ودورة زراعية، وتبديل مجموعة المبيدات (مجموعة مختلفة في الميكانيكية) لتقليل المقاومة.',
 manual='نقاوة قبل التزهير.',
 mechanical='حرث المرقد وتنظيف الآلات بين الحقول.'),
'Cynodon dactylon': dict(
 cycle='معمرة',
 desc='نجيل زاحف معمر بساق بتزحف على الأرض وبتطلّع جذور من عقدها، وله ريزومات (سوق أرضية) بتمتد تحت التربة. العزيق بيقطع الريزومات وكل قطعة بتطلّع نبات جديد، فبيزيد بدل ما يقل.',
 cultural='دورة زراعية بمحصول حولي كثيف الظل مع حرث متكرر يقطع الريزومات، وتعريض التربة للشمس في الصيف.',
 manual='قلع الريزومات من البؤر الصغيرة وإخراجها من الحقل.',
 mechanical='حرث عميق متكرر في الصيف مع تعريض الريزومات للشمس، وتنظيف معدات الحرث.'),
'Sonchus oleraceus': dict(
 cycle='حولية',
 desc='نبات بأوراق مفصّصة حوافها شوكية خفيفة، وبيطلّع عصارة لبنية لو اتقطع، وأزهاره صفرا زي الهندباء. بينمو بسرعة بعد الري وبذوره بتطير بالريح، وبيعمل عائل بديل للمن والتربس حوالين الحقل والصوبة.',
 cultural='نظافة الحقل والحواف من الحشائش قبل زراعة الشتلات، وشبك على فتحات الصوبة يقلل دخول البذور.',
 manual='قلع باليد مع الجذر قبل التزهير، لأن القطع لوحده بيرجع ينبت.',
 mechanical='عزق بين السطور وتكراره بعد كل رية، وتنظيف مسافات الري.'),
'Portulaca oleracea': dict(
 cycle='حولية',
 desc='عشب زاحف بأوراق سميكة لحمية صغيرة وسيقان حمرا بتفرش على الأرض، وبيتكاثر بالقطع لأن أي جزء ملامس للتربة بيطلّع جذور. بيغطي سطح التربة وبيسحب الماء والغذاء، وأوراقه السميكة بتخليه يتحمل الجفاف.',
 cultural='تشميس أو تعقيم التربة قبل الزراعة في الصوب الموبوءة، وتغطية التربة بالبلاستيك أو القش، وري منتظم.',
 manual='قلع كامل بالجذر قبل التزهير، وتجميع القطع المقلوعة وإخراجها من الحقل (القطع اللي بتسيبها بترجع تنبت).',
 mechanical='عزق مبكر بين السطور وتكراره، وتنظيف مسافات الري.'),
'Convolvulus arvensis': dict(
 cycle='معمرة',
 desc='نبات متسلق معمر، سيقانه رفيعة بتلتف على الشتلات والدعامات، وأوراقه سهمية وأزهاره بيضا قمعية. جذره وتدي عميق وريزومات بتخلّيه يرجع بعد كل عزقة، وبيشد الشتلات للأرض وبيوقف نموها.',
 cultural='دورة زراعية بمحصول مختلف، وتقليل الحرث العميق اللي بيقطع الجذور وبيضاعفها.',
 manual='إزالة متكررة كل ٢–٣ أسابيع للأجزاء الخضراء لحد ما الجذر يستنزف، وقلع بالجذر في البؤر الصغيرة.',
 mechanical='حرث سطحي متكرر في الصيف بدل الحرث العميق.'),
'Amaranthus retroflexus': dict(
 cycle='حولية',
 desc='نبات قوي بساق سميكة حمرا عند القاعدة وسنبلة زهرية كثيفة، بينمو بسرعة وبيكبر فوق الشتلات وياخد الضوء. بذوره كتيرة جداً وبتفضل حية في التربة سنين.',
 cultural='شتلات نظيفة من مشتل موثوق، وتشميس أو تعقيم التربة قبل الزراعة في الصوب الموبوءة، ودورة زراعية.',
 manual='قلع باليد قبل التزهير، وسهل القلع وهو صغير.',
 mechanical='عزق مبكر بين الخطوط قبل ما النبات يتخشب.'),
'Cuscuta campestris': dict(
 cycle='حولية متطفلة',
 desc='نبات طفيلي من غير أوراق ولا كلوروفيل، بيظهر كخيوط صفرا أو برتقالية بتلتف على سيقان الطماطم وبتدخل ممصاتها جوه الساق وتمتص الغذاء. بيضعّف الشتلة وبيوقف نموها، وبيتنقل مع الشتلات والمعدات والتراب.',
 cultural='شتلات سليمة من مشتل موثوق، ونظافة التربة والمعدات، ومحصول غير عائل في الدورة، ومراقبة الحقل من أول الموسم.',
 manual='إزالة الخيوط والنباتات المصابة وحرقها خارج الحقل فوراً قبل ما الحامول يزهّر وينتج بذور.',
 mechanical='غربلة وتعقيم التربة، وتنظيف المعدات بين الحقول؛ الحش الميكانيكي محدود لأن الحامول بيلتصق بالمحصول.'),
'Orobanche crenata': dict(
 cycle='حولية طفيلية',
 desc='نبات طفيلي من غير أوراق، بيطلّع سيقان بنّية أو بنفسجية من التربة حوالين جذور الطماطم ويمتص غذاءها، فبيسبب ضعف وذبول عام وقلة عقد. بذوره دقيقة جداً وبتفضل في التربة سنين، وبتنبت بس لما تلاقي جذر عائل قريب.',
 cultural='الدورة الزراعية بمحصول غير عائل (قمح أو شعير أو ذرة) أهم خطوة، وأصناف متحملة، وتجنب نقل تراب أو معدات من حقل موبوء.',
 manual='إزالة سيقان الهالوك قبل تفتّح الأزهار وحرقها، وتكرارها كل أسبوع في البؤر.',
 mechanical='حرث ضحل وتنظيف المعدات، وتشميس التربة في الصيف.'),
'Setaria viridis': dict(
 cycle='حولية',
 desc='نجيلة سنبلتها أسطوانية كثيفة عليها شعيرات، بتطلع في الربيع والصيف. سريعة النمو وبتنافس الشتلات في أول الموسم وبتزحم السطور ومسافات الري.',
 cultural='مرقد نظيف قبل الزراعة، وكثافة شتل مناسبة، وري منتظم.',
 manual='نقاوة يدوية للبؤر قبل التزهير.',
 mechanical='عزق بين الخطوط وتنظيف مسافات الري.'),
'Echinochloa crus-galli': dict(
 cycle='حولية',
 desc='نجيلة قوية ساقها مفلطحة عند القاعدة، وبتطلع في الأراضي الرطبة وعلى حواف المساقي. بتنافس الشتلات في أول الموسم وبتاخد الماء والغذاء.',
 cultural='تسوية الأرض وضبط الري لتقليل الأماكن الغرقانة، ومرقد نظيف.',
 manual='نقاوة البؤر قبل التزهير.',
 mechanical='عزق بين السطور وتنظيف المساقي.'),
'Cyperus rotundus': dict(
 cycle='معمرة',
 desc='نبات معمر بساق مثلثة وأوراق لامعة، بيطلع من درنات تحت الأرض. الدرنات بتفضل حية في التربة سنين، والحرث بيقطعها وكل قطعة بتطلّع نبات جديد، فبيزيد مع كل عزقة غلط.',
 cultural='دورة زراعية بمحصول كثيف الظل، وتجنب الحرث العميق في الأرض الموبوءة، وتشميس التربة في الصيف.',
 manual='قلع الدرنات باليد في البؤر الصغيرة وإخراجها من الحقل.',
 mechanical='حرث سطحي متكرر في الصيف مع تعريض الدرنات للشمس، وتنظيف المعدات.'),
'Digitaria sanguinalis': dict(
 cycle='حولية',
 desc='نجيلة بتفرش على الأرض بساق متفرعة من القاعدة، وبتطلّع سنابل على ٣–٦ فروع من نفس النقطة. بتغطي الصفوف بسرعة في الجو الدافي وبتزحم الشتلات.',
 cultural='مرقد نظيف وكثافة شتل مناسبة، وتقليل الأماكن اللي الماء بيقف فيها.',
 manual='نقاوة يدوية قبل التزهير.',
 mechanical='عزق بين الخطوط وتكراره بعد الري.'),
'Eleusine indica': dict(
 cycle='حولية',
 desc='نجيلة قوية ساقها مفلطحة وبتطلع من نقطة واحدة زي النجمة، وبتتحمل الوطء والضغط. من أخطر حشائش الصيف في مسافات الري وحواف الصوب، وبذورها كتيرة.',
 cultural='مرقد نظيف، وتغطية التربة، وري منتظم، وتقليل الأماكن المضغوطة.',
 manual='نقاوة قبل التزهير.',
 mechanical='عزق بين السطور وتنظيف مسافات الري.'),
}


CONTENT['Echinochloa colona'] = dict(
 cycle='حولية',
 desc='نجيلة حولية قريبة من الدنيبة، ساقها مفلطحة وسنبلتها مركبة على فروع، وبتطلع في الأراضي الرطبة وعلى حواف المساقي والأراضي المروية بالغمر. سريعة النمو وبتزحم المحصول في أول الموسم وبتاخد الماء والغذاء.',
 cultural='تسوية الأرض وضبط الري لتقليل الأماكن الغرقانة، ومرقد نظيف، ودورة زراعية.',
 manual='نقاوة البؤر الأولى قبل التزهير.',
 mechanical='عزق بين السطور وتنظيف المساقي وآلات الحرث بين الحقول.')
CONTENT['Cyperus difformis'] = dict(
 cycle='حولية',
 desc='سعدية حولية بتطلع من بذور في التربة الغرقانة، ساقها مثلثة وأوراقها رفيعة، وبتعمل نورة خضرا مدورة على شكل مظلة صغيرة. من أشهر حشائش الأرز في الحقل والمشتل، وبتزحم الشتلات في أول الموسم وبتقلل التفريع.',
 cultural='تقاوي أرز نظيفة، وتجهيز مرقد مستوي وضبط منسوب الماء، ودورة زراعية، وتقليل نقل الطين والمعدات بين الحقول.',
 manual='نقاوة يدوية في المشتل وفي البؤر الأولى قبل التزهير.',
 mechanical='تنظيف المساقي والجسور، وغربلة التقاوي، وتنظيف المعدات بين الحقول.')
CONTENT['Sorghum halepense'] = dict(
 cycle='معمرة',
 desc='نجيلة معمرة قوية بريزومات (سوق أرضية) بتمتد تحت التربة، وسنبلتها مفتوحة كبيرة، وبتطلع أطول من كتير من المحاصيل. الحرث بيقطع الريزومات وكل قطعة بتطلّع نبات جديد، فبتزيد بدل ما تقل.',
 cultural='دورة زراعية بمحصول حولي مع حرث متكرر يقطع الريزومات، وتعريض التربة للشمس في الصيف، وتجنب الحرث العميق في الأرض الموبوءة.',
 manual='قلع الريزومات من البؤر الصغيرة وإخراجها من الحقل.',
 mechanical='حرث سطحي متكرر في الصيف مع تعريض الريزومات للشمس، وتنظيف المعدات بين الحقول.')

# ------------------------------------------------------- أسماء المواد الفعالة
COMP = {
 'pinoxaden': ('بينوكسادين', 'grass_post'),
 'clodinafop propargyl': ('كلودينافوب-بروبارجيل', 'grass_post'),
 'tralkoxydim': ('ترالوكسيديم', 'grass_post'),
 'fenoxaprop p ethyl': ('فينوكسابروب-بي-إيثيل', 'grass_post'),
 'fenoxaprop p butyl': ('فينوكسابروب-بي-بيوتيل', 'grass_post'),
 'quizalofop p ethyl': ('كويزالوفوب-بي-إيثيل', 'grass_post'),
 'propaquizafop': ('بروباكويزافوب', 'grass_post'),
 'haloxyfop p methyl': ('هالوكسيفوب-بي-ميثيل', 'grass_post'),
 'fluazifop p butyl': ('فلوزايفوب-بي-بيوتيل', 'grass_post'),
 'clethodim': ('كلثوديم', 'grass_post'),
 'florasulam': ('فلوراسولام', 'bl_post'),
 'flumetsulam': ('فلوميتسولام', 'bl_post'),
 'pyroxysulam': ('بيروكسيسولام', 'bl_post'),
 'pyroxsulam': ('بيروكسيسولام', 'bl_post'),
 'tribenuron methyl': ('تريبينورون ميثيل', 'bl_post'),
 'bromoxynil octanoate': ('بروموكسينيل أوكتانوات', 'bl_post'),
 'mcpa sodium': ('إم سي بي إيه صوديوم', 'bl_post'),
 'mcpa isooctyl': ('إم سي بي إيه أيزو أوكتيل', 'bl_post'),
 'dicamba': ('ديكامبا', 'bl_post'),
 'halauxifen methyl': ('هالوكسيفين ميثيل', 'bl_post'),
 'mesosulfuron methyl': ('ميزوسلفورون ميثيل', 'bl_post'),
 'iodosulfuron methyl sodium': ('أيودوسلفورون ميثيل صوديوم', 'bl_post'),
 'metsulfuron methyl': ('ميتسلفورون ميثيل', 'bl_post'),
 'sulfosulfuron': ('سلفوسلفورون', 'bl_post'),
 'carfentrazone ethyl': ('كارفنترازون إيثيل', 'bl_post'),
 'mefenpyr diethyl saferer': ('ميفينبير-داي إيثيل (مادة آمنة)', 'other'),
 'diflufenican': ('ديفلوفينيكان', 'soil_early'),
 'flufenacet': ('فلوفيناسيت', 'soil'),
 'pyroxasulfone': ('بيروكساسلفون', 'soil'),
 'pendimethalin': ('بندي ميثالين', 'soil'),
 'aclonifen': ('أكلونيفين', 'soil'),
 'metribuzin': ('ميتربيوزين', 'soil_early'),
 'prosulfocarb': ('بروسولفوكارب', 'soil'),
 's metolachlor': ('إس-ميتولاكور', 'soil'),
 'rimsulfuron': ('ريمسلفورون', 'bl_post'),
}


# مواد فعالة إضافية (محاصيل تانية: أرز، بنجر، ذرة، فول صويا، بطاطا…)
MORE = {
 'glyphosate isopropylammonium': ('جليفوسات', 'nonselect'), 'glyphosate ammonium': ('جليفوسات', 'nonselect'),
 'glyphosate potassium': ('جليفوسات', 'nonselect'), 'glyphosate monopotassium salt': ('جليفوسات', 'nonselect'),
 'glyphosate potassium salt': ('جليفوسات', 'nonselect'),
 'glyphosate diammonium': ('جليفوسات', 'nonselect'),
 'glufosinate ammonium': ('جلوفوسينات أمونيوم', 'nonselect'),
 'diquat dibromide': ('دايكوات داي بروميد', 'nonselect'),
 'bentazone': ('بنتازون', 'bl_post'), 'oxyfluorfen': ('أوكسيفلورفين', 'soil'),
 'thiobencarb': ('ثيوبينكارب', 'soil'), 'nicosulfuron': ('نيكوسلفورون', 'grass_post'),
 'bispyribac sodium': ('بيسيبيراك صوديوم', 'grass_post'),
 'desmedipham': ('ديسميديفام', 'bl_post'), 'ethofumesate': ('إيثوفوميسيت', 'soil_early'),
 'phenmedipham': ('فينمديفام', 'bl_post'), 'imazapic': ('إيمازابيك', 'bl_post'),
 'penoxsulam': ('بينوكسولام', 'grass_post'), 'penoxulam': ('بينوكسولام', 'grass_post'),
 'cyhalofop butyl': ('سيهالوفوب-بيوتيل', 'grass_post'),
 'pyraflufen ethyl': ('بيرافلوفين إيثيل', 'bl_post'), 'butralin': ('بوترالين', 'soil'),
 'halosulfuron methyl': ('هالوسلفورون ميثيل', 'bl_post'),
 'pyrazosulfuron ethyl': ('بيرازوسلفورون إيثيل', 'bl_post'),
 'fluroxypyr': ('فلوروكسيبير', 'bl_post'), 'fluroxypyr meptyl': ('فلوروكسيبير-ميبتيل', 'bl_post'),
 'fluoxypyr': ('فلوروكسيبير', 'bl_post'), 'fluoxypyr meptyl': ('فلوروكسيبير-ميبتيل', 'bl_post'),
 'quinclorac': ('كينكلوراك', 'grass_post'), 'metamitron': ('ميتاميترون', 'soil_early'),
 'clomazone': ('كلومازون', 'soil'), 'quizalofop p tefuryl': ('كويزالوفوب-بي-تيفوريل', 'grass_post'),
 'imazethapyr': ('إيمازيثابير', 'bl_post'), 's metolachlor': ('إس-ميتولاكور', 'soil'),
 'terbuthylazine': ('تيربوثيلازين', 'soil_early'), 'fomesafen': ('فوميسافين', 'bl_post'),
 'mesotrione': ('ميزوتريون', 'bl_post'), 'mesotrine': ('ميزوتريون', 'bl_post'),
 'bensulfuron methyl': ('بنسلفورون ميثيل', 'bl_post'), 'fenoxasulfone': ('فينوكساسلفون', 'grass_post'),
 'lenacil': ('ليناسيل', 'soil_early'), 'propyzamide': ('بروبيزاميد', 'soil'),
 'indaziflam': ('إندازيفلام', 'soil'), 'isoxaflutole': ('إيزوكسافلوتول', 'soil'),
 'thiencarbazone methyl': ('ثينكاربازون ميثيل', 'soil'), 'cyprosulfamide saferer': ('سايبروسلفاميد (مادة آمنة)', 'other'),
 'foramsulfuron': ('فورامسلفورون', 'grass_post'), 'clopyralid': ('كلوبيراليد', 'bl_post'),
 'thifensulfuron methyl': ('ثيفينسلفورون ميثيل', 'bl_post'), 'imazamox': ('إيمازاموكس', 'bl_post'),
 'florpyrauxifen benzyl': ('فلوربيراوكسيفين بنزيل', 'bl_post'),
 'triclopyr butotyl': ('ترايكلوبير بيوتوتيل', 'bl_post'), 'triclopyr': ('ترايكلوبير', 'bl_post'),
 'propanil': ('بروبانيل', 'grass_post'), 'pretilachlor': ('بريتيلاكور', 'soil'),
 'chlorimuron methyl': ('كلوريمورون ميثيل', 'bl_post'), 'cycloxydim': ('سيكلوكسيديم', 'grass_post'),
 'amicarbazone': ('أميكاربازون', 'soil_early'), 'clodinafop butyl': ('كلودينافوب-بيوتيل', 'grass_post'),
 'flumetsulom': ('فلوميتسولام', 'bl_post'), 'pyroxysulfone': ('بيروكساسلفون', 'soil'),
}
COMP.update(MORE)

# توقيت الرش من كتاب اللجنة (2017، نفس اللجنة) للأسماء اللي وردت فيه
STAGE_WHEAT = {
 'tribenuron methyl': 'طور ٢–٤ أوراق للقمح',
 'bromoxynil octanoate': 'طور ٣–٥ أوراق للقمح',
 'clodinafop propargyl': 'خلال شهر بعد رية المحاياة',
 'pinoxaden': 'خلال ١٥ يوم بعد رية المحاياة',
 'fenoxaprop p ethyl': 'طور ٢–٤ أوراق للقمح',
 'mesosulfuron methyl': 'طور ٢–٤ أوراق للقمح',
 'iodosulfuron methyl sodium': 'طور ٢–٤ أوراق للقمح',
}

def norm(s):
    s = s.lower().replace('%', ' ').replace('.', ' ').replace('-', ' ').replace('(', ' ').replace(')', ' ')
    s = re.sub(r'\d+([.,]\d+)?', ' ', s)
    s = re.sub(r'\s+', ' ', s).strip()
    return s

def split_active(active):
    parts = [p for p in re.split(r'\+', active)]
    out = []
    for p in parts:
        n = norm(p)
        if not n:
            continue
        if n in COMP:
            out.append((n,) + COMP[n])
        else:
            # محاولة تقريبية
            cand = [k for k in COMP if k in n or n in k]
            if cand:
                k = sorted(cand, key=len)[-1]
                out.append((k,) + COMP[k])
            else:
                out.append((n, p.strip(), 'other'))
    return out

def method_for(active, crop):
    comps = split_active(active)
    kinds = {c[2] for c in comps}
    has_grass = 'grass_post' in kinds
    has_bl = 'bl_post' in kinds
    if has_grass or has_bl:
        m = 'رش ورقي بعد الإنبات'
    elif 'nonselect' in kinds:
        m = 'رش ورقي غير انتقائي على الحشائش — حسب ملصق المستحضر'
    elif 'soil_early' in kinds:
        m = 'قبل الإنبات أو رش مبكر بعده'
    elif 'soil' in kinds:
        m = 'معاملة تربة قبل الإنبات'
    else:
        m = 'حسب ملصق المستحضر'
    if crop == 'wheat':
        for c in comps:
            if c[0] in STAGE_WHEAT:
                m += ' — ' + STAGE_WHEAT[c[0]]
                break
    return m

def active_ar(active):
    comps = split_active(active)
    names = []
    for c in comps:
        if c[2] != 'other' and c[1] not in names:
            names.append(c[1])
    if not names:
        return active
    return ' + '.join(names)

# ------------------------------------------------------------------- أدوات HTML
def esc(s):
    return html.escape(s, quote=False)

def num(n):
    return str(n)

# --------------------------------------------------------------- بناء الجداول
def build_group_table(cat_rows, crop, label):
    rows = []
    order = []
    for r in cat_rows:
        if True:
            key = (r['active'], r['rate'])
            if key not in rows:
                rows.append(key)
                order.append({'active': r['active'], 'rate': r['rate'], 'trades': [r['trade']], 'page': r.get('page')})
            else:
                i = rows.index(key)
                if r['trade'] not in order[i]['trades']:
                    order[i]['trades'].append(r['trade'])
    body = []
    for r in order:
        trades = '<br>'.join('• ' + esc(t) for t in r['trades'])
        body.append(
            '<tr><td><span class="am-tr">%s</span><span class="am-act">%s</span></td><td>%s</td><td>%s</td></tr>' % (
                trades, esc(active_ar(r['active'])), esc(r['rate']), esc(method_for(r['active'], crop))))
    pages = sorted({r['page'] for r in order if r.get('page')})
    pagetxt = ('ص ' + '، '.join(str(p) for p in pages)) if pages else ''
    tbl = ('<table class="am-t am-t4"><thead><tr><th>المستحضر / المادة الفعالة</th><th>المعدل</th>'
           '<th>طريقة الاستخدام</th></tr></thead><tbody>%s</tbody></table>') % ''.join(body)
    note = ('<p class="am-note">من توصيات لجنة المبيدات ٢٠٢٦ — %s%s. '
            'المستحضرات مسجّلة على مجموعة الحشائش دي مش على الحشيشة بعينها، والطور والتوقيت على ملصق المستحضر.</p>'
            % (label, (' (' + pagetxt + ')') if pagetxt else ''))
    return tbl + note

def card_html(sp, crop, groups_html):
    c = CONTENT.get(sp['latin'])
    if not c:
        c = dict(cycle='', desc='', cultural='', manual='', mechanical='')
    credit = sp.get('credit') or ''
    lic = sp.get('license') or ''
    src = 'المصدر: Wikimedia Commons — %s%s' % (credit, (' — ' + lic) if lic else '')
    _ar = CROP_AR.get(crop) or (CROPS.get(crop, {}) or {}).get('ar') or crop
    meta = ['<span class="am-b" style="background:#946f10;color:#fff">%s</span>' % esc(_ar),
            '<span class="am-b k">حشيشة</span>',
            '<span class="am-b">%s</span>' % esc(sp['cat'])]
    if c['cycle']:
        meta.append('<span class="am-b">%s</span>' % esc(c['cycle']))
    return (
        '<article class="am-card" id="w-%s" data-name="%s %s %s">'
        '<div class="am-media"><button type="button" class="am-z" data-full="%s" aria-label="تكبير الصورة">'
        '<img class="am-main" src="%s" alt="%s" loading="lazy" decoding="async" width="1000" height="750"></button></div>'
        '<p class="am-src">%s</p>'
        '<div class="am-body"><h3>%s</h3>'
        '<p class="am-latin"><i>%s</i> — %s</p>'
        '<div class="am-meta">%s</div>'
        '<h4>الوصف والضرر</h4><p>%s</p>'
        '<h4>المكافحة</h4><ul class="am-ctl">'
        '<li><b>زراعية</b>%s</li><li><b>يدوية</b>%s</li><li><b>ميكانيكية</b>%s</li></ul>'
        '%s'
        '</div></article>'
    ) % (sp['id'], esc(sp['ar']), esc(sp['latin']), esc(sp['en']),
         sp['img'], sp['img'], esc(sp['ar']), esc(src),
         esc(sp['ar']), esc(sp['latin']), esc(sp['en']), ''.join(meta),
         esc(c['desc']), esc(c['cultural']), esc(c['manual']), esc(c['mechanical']),
         ('<h4>المبيدات المسجّلة</h4>' + groups_html) if groups_html else '')

# ---------------------------------------------------------------- بناء القسم
def build_section(crop):
    sp_file = json.load(open('data/weeds-species.json', encoding='utf-8'))
    species = {s['ar']: s for s in sp_file['species']}
    cw = json.load(open('data/crop-weeds.json', encoding='utf-8'))[crop]
    catrows = {}
    for g in cw['groups']:
        for c in g['cats']:
            catrows.setdefault(c['cat'], []).extend(c['rows'])
    ar_crop = CROP_AR.get(crop) or (CROPS.get(crop, {}) or {}).get('ar') or crop

    def pick(cat):
        want = {'عريضة الأوراق': ['الحشائش الحولية عريضة الأوراق', 'الحشائش الحولية عريضة الأوراق والنجيلية'],
                'نجيلية': ['الحشائش الحولية النجيلية', 'الحشائش النجيلية الحولية والمعمرة',
                           'الحشائش الحولية عريضة الأوراق والنجيلية'],
                'سعدية': ['السعد', 'الحشائش الحولية عريضة الأوراق والنجيلية'],
                'متطفلة': []}.get(cat, [])
        for w in want:
            if w in catrows:
                return w
        keys = {'عريضة الأوراق': ['عريضة'], 'نجيلية': ['نجيلية', 'دنينة', 'دنبية', 'ركبة', 'زمير', 'صامة'],
                'سعدية': ['السعد', 'سعد'], 'متطفلة': []}.get(cat, [])
        best, bn = None, 0
        for name, rows in catrows.items():
            if any(k in name for k in keys) and len(rows) > bn:
                best, bn = name, len(rows)
        if best is None:
            for name, rows in catrows.items():
                if len(rows) > bn:
                    best, bn = name, len(rows)
        return best
    MIXED = ['الحشائش الحولية عريضة الأوراق والنجيلية', 'الحشائش النجيلية الحولية والمعمرة']

    cards = []
    for s in cw['species']:
        sp = species.get(s['ar'])
        if not sp:
            continue
        prim = pick(s['cat'])
        gh = ''
        if not catrows:
            gh = ''
        elif prim and prim in catrows:
            gh += build_group_table(catrows[prim], crop, 'مسجّلة على «%s» في %s' % (prim, ar_crop))
        else:
            gh += ('<p class="am-none">كتاب اللجنة مش بيسجّل مستحضرات مخصوصة للحشيشة دي في %s. '
                   'المكافحة زراعية ويدوية أساساً، وأي مبيد لازم يتأكد تسجيله على المحصول من الملصق.</p>' % ar_crop)
        extras = [g for g in MIXED if g in catrows and g != prim] if s['cat'] in ('عريضة الأوراق', 'نجيلية', 'سعدية') else []
        for ex in extras:
            if ex in catrows:
                inner = build_group_table(catrows[ex], crop, 'مسجّلة على «%s» في %s' % (ex, ar_crop))
                gh += ('<details class="am-more"><summary>مستحضرات مشتركة — %s (%d مستحضر)</summary><div>%s</div></details>'
                       % (esc(ex), len(catrows[ex]), inner))
        cards.append((s['cat'], card_html(sp, crop, gh)))

    # تجميع حسب النوع
    order = ['عريضة الأوراق', 'نجيلية', 'سعدية', 'متطفلة']
    blocks = []
    for cat in order:
        sel = [c for c in cards if c[0] == cat]
        if not sel:
            continue
        title = {'عريضة الأوراق': 'حشائش عريضة الأوراق',
                 'نجيلية': 'حشائش نجيلية',
                 'سعدية': 'حشائش سعدية',
                 'متطفلة': 'حشائش متطفلة'}[cat]
        blocks.append('<h3 class="am-sec-h">%s <span>(%d)</span></h3><div class="am-grid">%s</div>'
                      % (title, len(sel), ''.join(c[1] for c in sel)))
    n = len(cards)
    head = (
        '<section class="t-sec" id="weeds-%s"><div class="w">'
        '<details class="t-fold" id="weeds-crop-%s"><summary><span class="num" style="background:#3d6b2f;color:#fff">حشائش</span>'
        ' حشائش %s — %d نوع بصور وأعراض ومكافحة ومبيدات مسجّلة</summary><div class="t-fold-in">'
        '<p class="def-cnote">كل كارت: صورة الحشيشة، الاسم العربي والإنجليزي والعلمي، نوعها ودورة حياتها، ضررها في المحصول، '
        'المكافحة الزراعية واليدوية والميكانيكية، والمستحضرات المسجّلة في توصيات لجنة المبيدات ٢٠٢٦ بمعدلاتها وطريقة استخدامها. '
        'اضغط على الصورة تكبّرها.'
        + ('' if catrows else ' <b>كتاب اللجنة ٢٠٢٦ مش بيسجّل مبيدات حشائش على المحصول ده</b>، '
           'فالمكافحة هنا زراعية ويدوية وميكانيكية، وأي مستحضر لازم يتأكد تسجيله على المحصول من الملصق.')
        + '</p>'
    ) % (crop, crop, ar_crop, n)
    return head + ''.join(blocks) + '</div></details></div></section>', n

CSS = """<style id="weeds-css">
#weeds-crop-{c} .am-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:12px;margin:0 0 16px}
#weeds-crop-{c} .am-card{background:#fff;border:1px solid #e3e0d3;border-radius:14px;overflow:hidden;display:flex;flex-direction:column}
#weeds-crop-{c} .am-media{display:flex;gap:3px;background:#0b2e22}
#weeds-crop-{c} .am-media button{flex:1 1 0;min-width:0;height:190px;padding:0;border:0;background:#eef0e8;cursor:zoom-in;overflow:hidden}
#weeds-crop-{c} .am-media img{display:block;width:100%;height:190px;object-fit:contain}
#weeds-crop-{c} .am-body{padding:10px 12px 14px}
#weeds-crop-{c} .am-body h3{font-size:16.5px;margin:0 0 3px;color:#0b2e22;line-height:1.35}
#weeds-crop-{c} .am-latin{font-size:12px;color:#5c6b62;font-weight:800;margin:0 0 7px;direction:ltr;text-align:right;unicode-bidi:isolate}
#weeds-crop-{c} .am-meta{display:flex;gap:5px;flex-wrap:wrap;margin-bottom:8px}
#weeds-crop-{c} .am-b{font-size:11.5px;font-weight:900;padding:2px 9px;border-radius:999px;background:#eef3ee;color:#14503a}
#weeds-crop-{c} .am-b.k{background:#0b2e22;color:#fff}
#weeds-crop-{c} .am-body h4{font-size:12.5px;margin:10px 0 3px;color:#14503a}
#weeds-crop-{c} .am-body p{font-size:13.5px;line-height:1.7;margin:0;color:#1f2a24}
#weeds-crop-{c} .am-ctl{list-style:none;padding:0;margin:0}
#weeds-crop-{c} .am-ctl li{font-size:13.5px;line-height:1.7;margin:0 0 6px;color:#1f2a24}
#weeds-crop-{c} .am-ctl b{display:inline-block;background:#eef3ee;color:#14503a;border-radius:999px;padding:1px 9px;font-size:11.5px;margin-inline-end:6px;font-weight:900}
#weeds-crop-{c} .am-t{width:100%;border-collapse:collapse;font-size:11.5px;margin-top:2px;table-layout:fixed}
#weeds-crop-{c} .am-t th,#weeds-crop-{c} .am-t td{border:1px solid #e6e3d6;padding:4px 6px;text-align:right;word-break:break-word;overflow-wrap:anywhere;vertical-align:top}
#weeds-crop-{c} .am-t th{background:#f6f4ea;font-weight:900;color:#14503a}
#weeds-crop-{c} .am-t4 th:nth-child(1),#weeds-crop-{c} .am-t4 td:nth-child(1){width:44%}
#weeds-crop-{c} .am-t4 th:nth-child(2),#weeds-crop-{c} .am-t4 td:nth-child(2){width:24%}
#weeds-crop-{c} .am-t4 th:nth-child(3),#weeds-crop-{c} .am-t4 td:nth-child(3){width:32%}
#weeds-crop-{c} .am-act{color:#5c6b62;font-weight:700;font-size:11px}
#weeds-crop-{c} .am-note{color:#4a5b53;font-size:11.5px;line-height:1.65;margin:6px 0 0}
#weeds-crop-{c} .am-none{color:#7a4a12;font-weight:800;font-size:12.5px;line-height:1.7;background:#fdf6e6;border-right:3px solid #c8a24a;padding:6px 8px;border-radius:6px}
#weeds-crop-{c} .am-more{margin:8px 0 0;border:1px dashed #cfd8d1;border-radius:10px;padding:6px 9px;background:#fbfbf6}
#weeds-crop-{c} .am-more summary{font-size:12.5px;font-weight:900;color:#14503a;cursor:pointer}
#weeds-crop-{c} .am-more>div{margin-top:6px}
#weeds-crop-{c} .am-src{font-size:11px;color:#6b7a71;font-weight:700;margin:6px 9px 0;overflow-wrap:anywhere}
#weeds-crop-{c} .am-sec-h{font-size:15px;margin:14px 0 8px;color:#0b2e22}
#weeds-crop-{c} .am-sec-h span{color:#6b7a70;font-weight:700;font-size:13px}
@media(max-width:520px){#weeds-crop-{c} .am-grid{grid-template-columns:1fr}#weeds-crop-{c} .am-media button,#weeds-crop-{c} .am-media img{height:170px}}
</style>"""

CATS_CSS = """<style id="crop-cats-css">
.t-cats{margin:14px 3px 2px;border-top:1.5px dashed var(--t-line);padding-top:12px}
.t-cats-head{margin:0 0 9px}
.t-cats-head b{font-size:15px;color:var(--t-dark);font-weight:900}
.t-cats-head span{display:block;font-size:12px;color:var(--t-muted);font-weight:700;margin-top:3px}
.t-cats-row{display:flex;gap:8px;flex-wrap:wrap}
.t-cats-row button{display:inline-flex;align-items:center;gap:7px;min-height:46px;padding:9px 16px;border-radius:999px;background:#fff;border:1.5px solid var(--t-line);color:var(--t-dark);font:inherit;font-size:14px;font-weight:900;cursor:pointer;line-height:1.3}
.t-cats-row button i{font-style:normal;font-size:12px;font-weight:900;background:#eef3ee;color:#14503a;border-radius:999px;padding:2px 8px;min-width:24px;text-align:center}
.t-cats-row button[aria-pressed="true"]{background:var(--t-dark);border-color:var(--t-dark);color:#fff5ee}
.t-cats-row button[aria-pressed="true"] i{background:#f7f3e6;color:#0b2e22}
.t-cats-row button:disabled{opacity:.45;cursor:default}
.t-cats-row button:active{transform:scale(.985)}
.t-cats-status{font-size:12.5px;font-weight:800;color:var(--t-muted);margin:10px 0 0;display:none}
.t-cats-status.on{display:block}
</style>"""

CHIPS_JS = """<script id="crop-cats-js">(function(){
 var KEY='%(crop)s', AM='amrad-crop-'+KEY, WD='weeds-crop-'+KEY;
 var MAP={fungal:'فطر',bacterial:'بكتير',viral:'فيروس',insect:'حشر',acarose:'أكاروس',nematode:'نيماتودا',weed:'حشيش'};
 function kindOf(card){var b=card.querySelector('.am-b.k');return b?b.textContent:'';}
 function allCards(){return Array.prototype.slice.call(document.querySelectorAll('#'+AM+' .am-card, #'+WD+' .am-card'));}
 function show(el,on){el.style.display=on?'':'none';}
 function fixHeads(){
  [AM,WD].forEach(function(id){
   var root=document.getElementById(id); if(!root) return;
   root.querySelectorAll('.am-sec-h').forEach(function(h){
    var g=h.nextElementSibling; if(!g||!g.classList.contains('am-grid')) return;
    var vis=0, cs=g.querySelectorAll('.am-card');
    for(var i=0;i<cs.length;i++){if(cs[i].style.display!=='none') vis++;}
    show(h,vis>0); show(g,vis>0);
   });
  });
 }
 function reset(){
  allCards().forEach(function(c){show(c,true);});
  [AM,WD].forEach(function(id){
   var root=document.getElementById(id); if(!root) return;
   root.querySelectorAll('.am-sec-h, .am-grid').forEach(function(x){show(x,true);});
  });
  var st=document.getElementById('crop-cats-status'); if(st) st.classList.remove('on');
 }
 function setState(k){
  var am=document.getElementById(AM), wd=document.getElementById(WD), shown=0;
  var cards=allCards();
  cards.forEach(function(c){
   var kt=kindOf(c), on=(kt.indexOf(MAP[k])>-1);
   show(c,on); if(on) shown++;
  });
  fixHeads();
  if(k==='weed'){ if(wd)wd.open=true; if(am)am.open=false; if(wd)wd.scrollIntoView({block:'start'}); }
  else { if(am)am.open=true; if(wd)wd.open=false;
         var first=null, cs=document.querySelectorAll('#'+AM+' .am-card');
         for(var i=0;i<cs.length;i++){if(cs[i].style.display!=='none'){first=cs[i];break;}}
         if(first) first.scrollIntoView({block:'start'});
  }
  var st=document.getElementById('crop-cats-status');
  if(st){ st.textContent='بتشوف '+shown+' كارت من '+cards.length+' — اضغط «الكل» ترجع تشوف الكل'; st.classList.add('on'); }
 }
 document.addEventListener('click',function(e){
  var b=e.target.closest?e.target.closest('#crop-cats-row button'):null;
  if(!b||b.disabled) return;
  var k=b.getAttribute('data-k');
  document.querySelectorAll('#crop-cats-row button').forEach(function(x){x.setAttribute('aria-pressed', x===b?'true':'false');});
  if(k==='all'){ reset(); return; }
  setState(k);
 });
})();</script>"""

def main():
    """يكتب بلوك «حشائش» + شرائح الأقسام لكل محصول عنده بيانات."""
    weeds = json.load(open('data/crop-weeds.json', encoding='utf-8'))
    keys = list(json.load(open('data/crop-content.json', encoding='utf-8')))
    for crop in sorted(set(keys) | set(weeds)):
        if not os.path.exists('crop-%s.html' % crop):
            continue
        n = 0
        if crop in weeds and weeds[crop].get('species'):
            section, n = build_section(crop)
            frag = (CSS.replace('{c}', crop) + '\n' + section + '\n' + CHIPS_JS % {'crop': crop} + '\n')
            io.open('weeds-crop-%s.html' % crop, 'w', encoding='utf-8').write(frag)
        cnt = {}
        page = ''
        try:
            page = io.open('crop-%s.html' % crop, encoding='utf-8').read()
        except Exception:
            pass
        for w in ('فطر', 'حشرة', 'أكاروس', 'نيماتودا', 'فيروس', 'بكتير'):
            cnt[w] = len(re.findall(r'<span class="am-b k">[^<]*%s[^<]*</span>' % w, page))
        cnt['حشيش'] = n
        io.open('weeds-chips-%s.html' % crop, 'w', encoding='utf-8').write(chips_html(crop, cnt))
        print('%-12s %2d نوع' % (crop, n))


def chips_html(crop, counts):
    items = [('all', 'الكل', None),
             ('fungal', 'فطري', counts.get('فطر')),
             ('insect', 'حشري', counts.get('حشرة')),
             ('acarose', 'أكاروسي', counts.get('أكاروس')),
             ('nematode', 'نيماتودي', counts.get('نيماتودا')),
             ('viral', 'فيروسي', counts.get('فيروس')),
             ('bacterial', 'بكتيري', counts.get('بكتير')),
             ('weed', 'حشائش', counts.get('حشيش'))]
    out = [CATS_CSS,
           '<div class="t-cats"><div class="t-cats-head"><b>أقسام المحصول</b>'
           '<span>اضغط القسم تشوف اللي فيه</span></div><div class="t-cats-row" id="crop-cats-row">']
    for k, label, c in items:
        dis = ' disabled' if (c == 0) else ''
        badge = '' if c is None else '<i>%s</i>' % c
        pressed = ' aria-pressed="true"' if k == 'all' else ' aria-pressed="false"'
        out.append('<button type="button" data-k="%s"%s%s>%s%s</button>' % (k, pressed, dis, label, badge))
    out.append('</div><p class="t-cats-status" id="crop-cats-status"></p></div>')
    return ''.join(out)


if __name__ == '__main__':
    main()
