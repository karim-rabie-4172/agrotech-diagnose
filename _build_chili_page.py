# -*- coding: utf-8 -*-
"""يبني crop-chili.html من هيكل صفحة الفلفل (هيدر/فوتر/سكريبتات) + محتوى الشطة الموثّق من VERCON."""
import io, re, shutil, os

ROOT = '/tmp/agro'
BASE = os.path.join(ROOT, 'crop-pepper.html')
OUT = os.path.join(ROOT, 'crop-chili.html')
HERO_IMG = 'images/heroes/chili.jpg'

# 1) صورة الغلاف (Wikimedia Commons — Forest & Kim Starr، CC BY 3.0 US)
src_img = '/tmp/chimgs/c2.jpg'
if os.path.exists(src_img):
    shutil.copyfile(src_img, os.path.join(ROOT, HERO_IMG))

s = io.open(BASE, encoding='utf-8').read()

# 2) الهيد/العنوان
s = s.replace('<title>أمراض الفلفل بالصور | المستحضر المسجّل والمعدل — اجرو تيك</title>',
              '<title>الشطة — الزراعة والمكافحة الزراعية | اجرو تيك</title>')
s = re.sub(r'(<meta name="description" content=")[^"]*(")', r'\1زراعة الشطة والعروات والتسميد والمكافحة الزراعية من إرشاد مركز البحوث الزراعية — وقسم المستحضرات مستني توصيات لجنة المبيدات ٢٠٢٥.\2', s, count=1)
s = re.sub(r'(<link rel="canonical" href=")[^"]*(")', r'\1https://agrotech-diagnose.pages.dev/crop-chili.html\2', s, count=1)

# 2b) وسوم المشاركة والـ JSON-LD
s = re.sub(r'<meta property="og:title" content="[^"]*">',
           '<meta property="og:title" content="الشطة — الزراعة والمكافحة الزراعية">', s, count=1)
s = re.sub(r'<meta property="og:description" content="[^"]*">',
           '<meta property="og:description" content="زراعة الشطة: العروات، المشتل، المسافات، التسميد، وأهم الأمراض من إرشاد مركز البحوث الزراعية. قسم المستحضرات مستني توصيات ٢٠٢٥.">', s, count=1)
s = s.replace('https://agrotech-diagnose.pages.dev/crop-pepper.html', 'https://agrotech-diagnose.pages.dev/crop-chili.html')
s = s.replace('"headline":"أمراض الفلفل بالصور — الأعراض وبرنامج الرش"',
              '"headline":"الشطة — الزراعة والمكافحة الزراعية"')
s = re.sub(r'"description":"أمراض الفلفل بالصور:[^"]*"',
           '"description":"الشطة: العروات والمشتل والمسافات والتسميد وأهم الأمراض من إرشاد مركز البحوث الزراعية، وقسم المستحضرات مستني توصيات لجنة المبيدات ٢٠٢٥."', s, count=1)
s = s.replace('"about":{"@type":"Thing","name":"الفلفل"}', '"about":{"@type":"Thing","name":"الشطة"}')
s = s.replace('{"@type":"ListItem","position":3,"name":"الفلفل","item":"https://agrotech-diagnose.pages.dev/crop-chili.html"}',
              '{"@type":"ListItem","position":3,"name":"الشطة","item":"https://agrotech-diagnose.pages.dev/crop-chili.html"}')

# 3) الهيرو
h = s.index('<section class="aghero"'); e = s.index('</section>', h) + len('</section>')
hero = s[h:e]
hero = hero.replace('images/heroes/pepper.jpg', HERO_IMG)
hero = hero.replace('<h1 class="aghero-t" id="aghero-t">الفلفل</h1>',
                    '<h1 class="aghero-t" id="aghero-t">الشطة</h1>')
hero = re.sub(r'<p class="aghero-p">.*?</p>',
              '<p class="aghero-p">الشطة السودانى: العروات، المشتل، المسافات، التسميد، وأهم الأمراض — من إرشاد مركز البحوث الزراعية. قسم المستحضرات مستني توصيات لجنة المبيدات ٢٠٢٥.</p>',
              hero, count=1, flags=re.S)
hero = re.sub(r'<div class="aghero-stats">.*?</div></div>\s*</div>',
              '<div class="aghero-stats">'
              '<div class="agst"><span class="agst-t"><b>٣</b><i>عروات</i></span></div>'
              '<div class="agst"><span class="agst-t"><b>من ٢٥ إلى ٣٠</b><i>سم مسافات</i></span></div>'
              '<div class="agst"><span class="agst-t"><b>من ١٥٠ إلى ٢٠٠</b><i>جم تقاوي/فدان</i></span></div>'
              '<div class="agst"><span class="agst-t"><b>٦٥٪</b><i>أقل رطوبة</i></span></div>'
              '</div></div>', hero, count=1, flags=re.S)
hero = hero.replace('href="#program"', 'href="#agro"').replace('href="#gallery"', 'href="#amrad"')
s = s[:h] + hero + s[e:]
# 4) المحتوى: نحذف محتوى الفلفل كله من بعد الهيرو لحد الفوتر
_he = s.index('</section>', s.index('<section class="aghero"')) + len('</section>')
_ft = s.index('<footer')
CONTENT_PLACEHOLDER = '__CONTENT__'
s = s[:_he] + CONTENT_PLACEHOLDER + s[_ft:]

# 4) المحتوى
SRC = 'http://www.vercon.sci.eg/indexUI/uploaded/felfelproduction/felfelproduction.htm'
CONTENT = f'''<div class="ch-wrap">
<style>
.ch-wrap{{--g:#0b2e22;--g2:#14503a;--gold:#c8a24a;--cream:#f7f4ec;max-width:1080px;margin:0 auto;padding:26px 16px 50px;width:100%;box-sizing:border-box;color:#16211c;font-size:16px;line-height:1.9}}
.ch-wrap h2{{font-size:23px;font-weight:900;color:var(--g);margin:0 0 6px}}
.ch-wrap h3{{font-size:18px;font-weight:900;color:#14503a;margin:20px 0 8px}}
.ch-wrap p{{margin:0 0 12px}}
.ch-sec{{margin:0 0 26px;padding:18px 18px 8px;background:#fff;border:1px solid #e6e0cf;border-radius:18px}}
.ch-kick{{display:inline-block;font-size:12px;font-weight:900;color:var(--g);background:#efe7cf;border-radius:999px;padding:4px 12px;margin-bottom:10px}}
.ch-list{{margin:0 0 12px;padding:0;list-style:none}}
.ch-list li{{position:relative;padding-inline-start:18px;margin:0 0 8px}}
.ch-list li:before{{content:"";position:absolute;inset-inline-start:0;top:12px;width:7px;height:7px;border-radius:50%;background:var(--gold)}}
.ch-card{{background:#0f3a2a;color:#eaf2ec;border-radius:16px;padding:16px 18px;margin:0 0 12px}}
.ch-card h4{{margin:0 0 6px;font-size:17px;font-weight:900;color:#fff}}
.ch-card .k{{display:inline-block;font-size:11.5px;font-weight:900;color:#0b2e22;background:#f0dca4;border-radius:999px;padding:3px 10px;margin-bottom:8px}}
.ch-card p{{color:#d6e5db;margin:0 0 8px;font-size:15px}}
.ch-card p:last-child{{margin:0}}
.ch-note{{background:#fff6e0;border:1px solid #e9d9a8;border-radius:14px;padding:14px 16px;font-weight:700;color:#6b5312;margin:0 0 12px}}
.ch-src{{font-size:12.5px;color:#6b7a70;line-height:1.8}}
.ch-src a{{color:#14503a;font-weight:800}}
@media(min-width:820px){{.ch-wrap{{padding:38px 24px 60px;font-size:17px}}.ch-wrap h2{{font-size:29px}}.ch-sec{{padding:24px 26px 10px;border-radius:22px}}.ch-card{{padding:20px 24px}}.ch-card h4{{font-size:20px}}.ch-card p{{font-size:16px}}}}
</style>

<section class="ch-sec" id="agro">
  <span class="ch-kick">زراعة الشطة</span>
  <h2>من المشتل لحد الجمع</h2>
  <p>الشطة (الشطة السودانى) تتبع العائلة الباذنجانية وجنس <span dir="ltr">Capsicum Minimum</span>، وتزرع بكثرة في السودان والمناطق الحارة، وتنجح زراعتها في أسوان وصعيد مصر لمناسبة الحرارة والرطوبة. الثمار قرون صغيرة خضرا بتتحول للأحمر عند تمام النضج، وشديدة الحرافة.</p>

  <h3>العروات</h3>
  <ul class="ch-list">
    <li>صيفي مبكر: شتل في الأرض المستديمة أوائل مارس.</li>
    <li>صيفي: شتل خلال إبريل ومايو.</li>
    <li>نيلي: شتل خلال يوليو وأغسطس.</li>
    <li>المشتل قبل النقل للأرض المستديمة بشهر ونص لشهرين حسب العروة.</li>
  </ul>

  <h3>التقاوي والمسافات</h3>
  <ul class="ch-list">
    <li>الفدان محتاج ١٥٠–٢٠٠ جم بذور عالية الحيوية من مصدر موثوق.</li>
    <li>مسافات الزراعة من ٢٥ إلى ٣٠ سم بين النباتات.</li>
    <li>حموضة التربة المناسبة من ٦ إلى ٨.</li>
  </ul>

  <h3>الحرارة والرطوبة</h3>
  <ul class="ch-list">
    <li>النمو الخضري: من ٢٣ إلى ٢٧°م نهاراً، ومن ١٨ إلى ٢٠°م ليلاً، وحرارة التربة لا تقل عن ١٨°م.</li>
    <li>التزهير: من ٢٥ إلى ٣٠°م نهاراً، ومن ١٨ إلى ٢٦°م ليلاً، وحرارة التربة من ٢٠ إلى ٢٥°م.</li>
    <li>الرطوبة لا تقل عن ٦٥٪ في كل مراحل النمو؛ قلة الرطوبة بتسبب تساقط الأزهار والعقد الصغير.</li>
  </ul>

  <h3>التسميد</h3>
  <ul class="ch-list">
    <li>٢٠٠ كجم سلفات أمونيوم + ٥٠ كجم سلفات بوتاسيوم للفدان، تكبيشاً بجوار النبات والري بعدها مباشرة.</li>
    <li>خلال جمع المحصول: ٥٠ كجم سلفات أمونيوم للفدان بعد كل جمعتين.</li>
    <li>تحذير المصدر: عدم تغريق التربة بالمياه حتى لا تنتشر أعفان التربة.</li>
  </ul>
</section>

<section class="ch-sec" id="amrad">
  <span class="ch-kick">الأمراض</span>
  <h2>أهم المشاكل اللي بتقابل الشطة</h2>
  <p>الأعراض والمكافحة الزراعية من إرشاد مركز البحوث الزراعية. مفيش هنا أي مستحضر — القسم ده مستني توصيات ٢٠٢٥.</p>

  <article class="ch-card"><span class="k">مرض فطري</span><h4>سقوط البادرات (العفن الطرى)</h4>
    <p>نقص في نسبة الإنبات وتعَفّن البذور قبل ظهورها، وضمور في السويقة الجنينية السفلى عند سطح التربة فتذبل البادرة ويسقط جزؤها العلوي على الأرض.</p>
    <p><b>المكافحة:</b> دورة زراعية ثلاثية أو خماسية، أرض جيدة التهوية، اعتدال الري، ومسافات زراعة تضمن التهوية والإضاءة.</p></article>

  <article class="ch-card"><span class="k">مرض فطري</span><h4>الذبول الفيوزاريومي</h4>
    <p>اصفرار الأوراق السفلى وذبولها، ثم موت الأفرع الصغيرة وذبول النبات بسرعة بعد تعفن قاعدة الساق، وقروح بنية مسودة عند مواضع خروج الجذور.</p>
    <p><b>المكافحة:</b> شتلات سليمة من مصدر موثوق، زراعة على مصاطب مع تحسين الصرف، دورة زراعية، وجمع المخلفات النباتية وحرقها بعيداً عن المزرعة.</p></article>

  <article class="ch-card"><span class="k">مرض فطري</span><h4>البياض الدقيقي</h4>
    <p>بقع بيضاء دقيقية على السطح السفلى للورقة ويقابلها بقع صفراء على السطح العلوي، وبتتسع لحد ما الورقة تموت وتتحول للبني.</p>
    <p><b>المكافحة:</b> جمع المخلفات وحرقها، عدم تكثيف النباتات، وتجنب الإفراط في التسميد النيتروجيني مع العناية بالبوتاسي في التزهير والعقد.</p></article>

  <article class="ch-card"><span class="k">اضطراب فيسيولوجي</span><h4>لفحة الشمس (لسعة الشمس)</h4>
    <p>إصابة في جانب الثمرة المعرض للشمس القوية، خاصة لو التعرض جاي مفاجئ بعد فقد النبات جزء كبير من أوراقه؛ النسيج يبقى فاتح ثم طري ومجعد ثم جاف وغائر وأبيض.</p>
    <p><b>المكافحة:</b> مقاومة الآفات والأمراض اللي بتقلل المجموع الخضري، وعدم تعطيش النباتات.</p></article>
</section>

<section class="ch-sec" id="products">
  <span class="ch-kick">المستحضرات</span>
  <h2>قسم المستحضرات — مستني توصيات ٢٠٢٥</h2>
  <p class="ch-note">قسم المستحضرات فاضي عن قصد: لسه ما اتأكدش إيه المستحضرات المسجّلة على الشطة في توصيات لجنة المبيدات ٢٠٢٥. مش مكتوب هنا أي مستحضر ولا معدل ولا فترة أمان من غير مصدر.</p>
  <p>أول ما توصيات ٢٠٢٥ توصل، الجدول هيتضاف هنا بنفس شكل باقي صفحات المحاصيل: الاسم التجاري، المادة الفعالة، المعدل، وفترة الأمان — وكل صف بمصدره.</p>
</section>

<section class="ch-sec">
  <h2>المصادر</h2>
  <p class="ch-src">
    • المحتوى الزراعي (العروات، المسافات، التقاوي، الحرارة والرطوبة، التسميد، الأمراض): «إنتاج الفلفل» — مركز البحوث الزراعية / وزارة الزراعة (VERCON) — <a href="{SRC}" target="_blank" rel="noopener">{SRC}</a><br>
    • صورة الغلاف: قرون فلفل حريف صغيرة خضرا وحمرا على النبات — Forest &amp; Kim Starr (Starr Environmental) — رخصة CC BY 3.0 US، من ويكيميديا كومنز.
  </p>
</section>
</div>'''

s = s.replace(CONTENT_PLACEHOLDER, CONTENT)

io.open(OUT, 'w', encoding='utf-8').write(s)
print('crop-chili.html written', len(s), 'bytes')
print('leftover placeholders:', re.findall(r'@@[a-z_]+@@', s)[:5])
print('pepper mentions:', s.count('الفلفل'))
