#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يبني rotation.html — صفحة الدورة الزراعية + المقطع الصوتي، مربوطة بصفحات المحاصيل."""
import json, re, html, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
V = re.search(r"var V='(\d+)'", open(os.path.join(ROOT, 'js', 'defs.js'), encoding='utf-8').read()).group(1)

src = open(os.path.join(ROOT, 'crop.html'), encoding='utf-8').read()
HEAD = src[:src.index('<div class="page-hero">')]
FOOT = src[src.index('<footer>'):]
FOOT = re.sub(r'<script[^>]*>.*?</script>', '', FOOT, flags=re.S)
HEAD = re.sub(r'v=2\d\d', 'v=' + V, HEAD)
HEAD = re.sub(r'<title>.*?</title>', '<title>الدورة الزراعية — كسر دورة المرض في الأرض | أجرو تيك</title>', HEAD, count=1, flags=re.S)
HEAD = re.sub(r'<meta name="description" content="[^"]*">',
              '<meta name="description" content="الدورة الزراعية بالشرح والأمثلة المصرية: ليه بنبدّل المحاصيل، عائلات المحاصيل اللي مينفعش تتكرر ورا بعض، وأمثلة دورات شائعة في مصر، مع روابط كل محصول.">',
              HEAD, count=1)
HEAD = re.sub(r'<link rel="canonical" href="[^"]*">',
              '<link rel="canonical" href="https://karim-rabie-4172.github.io/agrotech-diagnose/rotation.html">', HEAD, count=1)

crops = json.load(open(os.path.join(ROOT, 'data', 'crops.json'), encoding='utf-8'))
key = {c['name']: c['key'] for c in crops}

def chips(names):
    out = []
    for n in names:
        k = key.get(n.strip())
        if k:
            out.append('<a class="crop-chip" href="crop-%s.html?v=%s">%s</a>' % (k, V, html.escape(n.strip())))
        else:
            out.append('<span class="crop-chip">%s</span>' % html.escape(n.strip()))
    return ''.join(out)

FAM = [
    ('الباذنجانية (Solanaceae)', 'طماطم، بطاطس، باذنجان، فلفل، فلفل حار',
     'أمراض التربة زي الذبول والفيوزاريوم، ونيماتودا الجذور، ولفحات الأوراق بتعيش على بقايا المحصول وفي التربة — فتكررها ورا بعض بيغذي نفس المرض كل موسم.'),
    ('القرعيات (Cucurbitaceae)', 'خيار، كوسة، بطيخ، شمام، قرع',
     'البياض الزغبي والدقيقي والذبول والحشرات الماصة (الذبابة البيضاء والعنكبوت) بتنتقل بسهولة بين القرعيات.'),
    ('الصليبيات (Brassicaceae)', 'كرنب، قرنبيط، بروكلي، لفت، فجل',
     'أعفان الجذور وديدان الأوراق، والآفات اللي بتتعود على نفس المحصول سنة ورا سنة.'),
    ('الثوميات (Alliaceae)', 'بصل، ثوم',
     'أعفان الجذور والقاعدة، والديدان القارضة في التربة.'),
    ('البقوليات (Fabaceae)', 'فول، عدس، فاصوليا، بسلة، حلبة',
     'المن والصدأ وأعفان الجذور — وميزتها إنها بتثبّت الآزوت الجوي وبتزيد خصوبة الأرض.'),
    ('النجيليات (Poaceae)', 'قمح، شعير، ذرة، أرز',
     'الصدأ والتبقعات والحشائش النجيلية اللي بتتشابه مع المحصول.'),
]
EX = [
    ('دورة الدلتا الشائعة', 'برسيم (شتا) ← قطن أو ذرة (صيف) ← قمح (شتا)',
     'البقولي بيكسر دورة أمراض التربة وبيضيف آزوت، والنجيلي اللي بعده بيستفيد من الباقي.'),
    ('دورة الخضر', 'طماطم أو فلفل (صيف) ← قمح أو برسيم (شتا) ← بصل أو ثوم (الشتا اللي بعده)',
     'إبعاد الباذنجانية عن بعضها موسم كامل، والثومي بيقلل حساسية الأرض للأمراض.'),
    ('دورة القرعيات', 'خيار أو كوسة (صيف) ← فول أو بسلة (شتا) ← نجيليات (العام اللي بعده)',
     'كسر دورة البياض الزغبي والعنكبوت، مع بقولي شتوي بيحسّن التربة.'),
]

b = []
b.append('<div class="page-hero"><div class="wrap"><p class="kicker">الدورة الزراعية</p>'
         '<h1>الدورة الزراعية — إزاي تكسر دورة المرض في أرضك</h1>'
         '<p>مش كل مشكلة بتحل بالمبيد. فيه أمراض وحشرات بتعيش في التربة وعلى بقايا المحصول، وكل سنة نفس المحصول بتديها موسم جديد. '
         'تحت: الشرح المكتوب، والمقطع الصوتي.</p>'
         '<div class="crop-index"><a href="#audio">المقطع الصوتي</a><a href="#families">عائلات المحاصيل</a>'
         '<a href="#examples">أمثلة مصرية</a><a href="crop.html?v=' + V + '">كل المحاصيل</a></div></div></div>')
b.append('<section class="library-page"><div class="wrap">')

b.append('<div class="group-head" id="audio"><h3>المقطع الصوتي — الشرح الكامل</h3><span class="group-count">2:49 دقيقة</span></div>')
b.append('<div class="calc-card" style="padding:14px"><audio controls preload="none" src="assets/audio/rotation.ogg" style="width:100%"></audio>'
         '<p style="margin:10px 0 0;font-size:13px"><a class="btn-link" href="assets/audio/rotation.ogg" download>تحميل المقطع</a> · '
         '<a class="btn-link" href="audio.html?v=' + V + '">كل المقاطع الصوتية</a></p></div>')

b.append('<div class="group-head" style="margin-top:22px"><h3>ليه بنعمل دورة؟</h3><span class="group-count">ممارسة عامة</span></div>')
b.append('<div class="calc-card" style="font-size:14px;line-height:2"><ul style="margin:0;padding-inline-start:18px">'
         '<li><b>كسر دورة المرض:</b> مسبب المرض اللي بيعيش في التربة أو على بقايا محصول معين بيموت أو بيضعف لما يلاقي محصول من عائلة تانية.</li>'
         '<li><b>الحشائش:</b> الحشيشة المتخصصة على محصول واحد بتبقى أقل لما يتغير المحصول ونظام الري والتسميد.</li>'
         '<li><b>خصوبة التربة:</b> البقولي بيضيف آزوت، والمحاصيل المختلفة بتاخد عناصر من أعماق مختلفة وبتسيب بقايا مختلفة.</li>'
         '<li><b>النيماتودا:</b> أنواع كتير منها متخصصة على محصول أو عائلة، فتبديل العائلة بيقلل تعدادها.</li>'
         '</ul></div>')

b.append('<div class="group-head" id="families" style="margin-top:22px"><h3>القاعدة الأولى: محصولين من نفس العائلة ورا بعض؟ لأ</h3><span class="group-count">6 عائلات</span></div>')
for name, members, why in FAM:
    b.append('<div class="sl-row" style="background:#fff;border:1px solid #e2e6e0;border-radius:12px;padding:12px 14px;margin-bottom:8px">'
             '<b style="color:#0b2e22">%s</b><div style="margin:8px 0 6px">%s</div>'
             '<div style="font-size:12.5px;color:#5b6b62;line-height:1.8">%s</div></div>'
             % (html.escape(name), chips(members.split('،')), html.escape(why)))

b.append('<div class="group-head" id="examples" style="margin-top:22px"><h3>أمثلة دورات شائعة في مصر</h3><span class="group-count">أمثلة مش توصية</span></div>')
b.append('<div class="calc-card" style="font-size:12.5px;line-height:1.9;margin-bottom:10px;color:#7a4b00;background:#fff4e5;border:1px solid #f0c98a">'
         'الأمثلة دي صور شائعة من الواقع المصري للتوضيح، مش توصية رسمية. الدورة الصح لأرضك بتعتمد على منطقتك ونوع التربة والمياه وتوصيات الإرشاد الزراعي عندك.</div>')
for t, seq, why in EX:
    b.append('<div class="sl-row" style="background:#fff;border:1px solid #e2e6e0;border-radius:12px;padding:12px 14px;margin-bottom:8px">'
             '<b style="color:#0b2e22">%s</b><div style="margin:8px 0 6px;font-size:14px">%s</div>'
             '<div style="font-size:12.5px;color:#5b6b62;line-height:1.8">%s</div></div>'
             % (html.escape(t), html.escape(seq), html.escape(why)))

b.append('<div class="group-head" style="margin-top:22px"><h3>أخطاء بتلغي فايدة الدورة</h3><span class="group-count">ممارسة عامة</span></div>')
b.append('<div class="calc-card" style="font-size:14px;line-height:2"><ul style="margin:0;padding-inline-start:18px">'
         '<li>تبديل المحصول وسايب نفس العائلة (طماطم ← فلفل ← باذنجان).</li>'
         '<li>زراعة محصول سليم في أرض فيها بقايا محصول مصاب من غير التخلص من البقايا.</li>'
         '<li>تجاهل الحشائش لأنها بتستضيف الحشرات والفيروسات وبتنقلها للمحصول اللي بعده.</li>'
         '<li>دورة على الورق بس، والرش بنفس مجموعة المقاومة كل مرة — الدورة والمبيد بيكمّلوا بعض، مش بدايل.</li>'
         '</ul></div>')

b.append('<div class="group-head" style="margin-top:22px"><h3>روابط تفيدك</h3><span class="group-count">الموقع</span></div>')
b.append('<div class="crop-index">' + ''.join(
    '<a href="%s">%s</a>' % (u, t) for t, u in [
        ('فهرس المحاصيل', 'crops.html?v=' + V), ('الحشائش', 'weeds.html?v=' + V),
        ('فهرس الأمراض', 'diseases-index.html?v=' + V), ('برنامج الرش', 'program.html?v=' + V),
        ('تقويم الرش', 'calendar.html?v=' + V), ('مزرعتي', 'myfarm.html?v=' + V),
        ('الطقس والرش', 'spray-weather.html?v=' + V), ('المقطع الصوتي', '#audio')]) + '</div>')
b.append('<p class="calc-disclaimer">الشرح ده ممارسات عامة متعارف عليها في الزراعة المصرية، مش جدول توصيات رسمي. '
         'الجدول الرسمي للدورة في منطقتك من الإدارة الزراعية/الإرشاد. وأي رقم لمبيد من صفحات المحاصيل والأمراض في الموقع.</p>')
b.append('</div></section>')

ld = {"@context": "https://schema.org", "@type": "WebPage",
      "name": "الدورة الزراعية — كسر دورة المرض في الأرض",
      "description": "شرح الدورة الزراعية بالأمثلة المصرية وعائلات المحاصيل وروابط كل محصول",
      "url": "https://karim-rabie-4172.github.io/agrotech-diagnose/rotation.html",
      "inLanguage": "ar",
      "isPartOf": {"@type": "WebSite", "name": "أجرو تيك للتنمية الزراعية",
                   "url": "https://karim-rabie-4172.github.io/agrotech-diagnose/"}}
out = HEAD + ''.join(b) + '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + '</script>' + FOOT
open(os.path.join(ROOT, 'rotation.html'), 'w', encoding='utf-8').write(out)
print('rotation.html', len(out), 'version', V)
