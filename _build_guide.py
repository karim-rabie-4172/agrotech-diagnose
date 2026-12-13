# -*- coding: utf-8 -*-
"""يبني صفحات الدليل على الموقع من مصادر guide-src/*.html (صفحات A5) + guide.html"""
import re, os, html
ROOT = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(ROOT, 'guide-src')

SECTIONS = [
 (1, 'إزاي تستخدم الدليل', 'guide-1', 's1.html', '1-4',
  'الدليل ده إيه ومش إيه، خريطة القرار من العرض للرش في ٧ خطوات، شكل الصفحة، و٦ حاجات لازم تكون معاك قبل التشخيص.',
  '4 صفحات', 'guide-1.pdf'),
 (2, 'من العرض للتشخيص', 'guide-2', 's2.html', '5-13',
  'ست خطوات في الحقل، بصمة ٨ أنواع من المشاكل في جدولين، الفرق بين الفطري والبكتيري، ٥ لخبطات مشهورة، وشيت تشخيص ١٢ سؤال.',
  '9 صفحات', 'guide-2.pdf'),
 (3, 'المستحضرات: العبوة بتقولك كل حاجة', 'guide-3', 's3.html', '14-19',
  'أكواد المستحضرات ومعناها، البطاقة في ١٠ حاجات، حساب المعدل من التركيز، ٦ غلطات بتدفع تمنها، وشيت المشتري.',
  '6 صفحات', 'guide-3.pdf'),
 (4, 'المجاميع: الكود أهم من الاسم التجاري', 'guide-4', 's4.html', '20-24',
  'تصنيفات FRAC · IRAC · HRAC، ٧ قواعد للتبديل، برنامج موسم نموذجي بـ٦ رشات، وأربع غلطات بتصنع المقاومة.',
  '5 صفحات', 'guide-4.pdf'),
 (5, 'اختيار المبيد', 'guide-5', 's5.html', '25-30',
  'خمس خطوات للاختيار، أمثلة مسجّلة من توصيات ٢٠٢٦ بالاسم التجاري والمعدل وفترة الأمان، مثال محسوب من الورقة للتانك، وحكم المادة غير المسجّلة على المحصول.',
  '6 صفحات', 'guide-5.pdf'),
 (6, 'تانك الرش', 'guide-6', 's6.html', '31-37',
  'ترتيب الخلط في ٨ خطوات، توافق الخلطات واختبار اللتر، pH وصلابة المية، وقت الرش والرياح، وست أخطاء بتتكرر كل موسم.',
  '7 صفحات', 'guide-6.pdf'),
 (7, 'خطة الموسم', 'guide-7', 's7.html', '38-43',
  'جدول الموسم بالمجموعة والآلية، تبديل المجاميع بترتيب، متى تعيد الرش ومتى تغيّر الآلية، مواعيد الوقاية قبل ظهور المرض، وورقة «خطة مكتوبة» تتملّى قبل الموسم.',
  '6 صفحات', 'guide-7.pdf'),
 (8, 'السلامة والمتبقيّات', 'guide-8', 's8.html', '44-49',
  'فترة الأمان والعد التنازلي بأمثلة مسجّلة من توصيات ٢٠٢٦، أقصر الفترات وأطولها، الحد المسموح والتصدير، إزاي تعرف المستحضر المسجّل، وسلامة الرشّاش مع سجل رشات.',
  '6 صفحات', 'guide-8.pdf'),
 (9, 'أخطاء الحقل', 'guide-9', 's9.html', '50-55',
  'عشرين غلطة بتتكرر كل موسم، الغلط جنب الصح: عشرة في الاختيار والخلط وعشرة في الرش والتوقيت، وليه بتتكرر، وتشيك ليست في عشر أسئلة قبل التانك.',
  '6 صفحات', 'guide-9.pdf'),
 (10, 'من دفترك', 'guide-10', 's10.html', '56-60',
  'خريطة حلقات «مبيدات وآفات ببساطة» وربطها بأقسام الدليل، إزاي تسمع وتطبّق، أسئلة الجمهور وإزاي تجاوبها من الدليل، وورقة دفترك.',
  '5 صفحات', 'guide-10.pdf'),
 (11, 'ملاحق', 'guide-11', 's11.html', '61-66',
  'فهرس المواد الفعالة في ثلاث صفحات بأسمائها التجارية، جدول المحاصيل الأكتر تسجيلًا، والمصادر وإزاي تستخدمها.',
  '6 صفحات', 'guide-11.pdf'),
]
PLANNED = []

HEAD = '''<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title} — دليل المبيدات — اجرو تيك جروب</title>
<meta name="description" content="{desc}">
<link rel="manifest" href="/agrotech-diagnose/manifest.json?v=570">
<link rel="icon" href="/agrotech-diagnose/favicon-2026.ico?v=570" sizes="any">
<link href="https://fonts.googleapis.com/css2?family=Cairo:wght@400;700;900&display=swap" rel="stylesheet">
<style>
*{{box-sizing:border-box}}
body{{margin:0;background:#f7f4ec;color:#0b2e22;font-family:Cairo,system-ui,-apple-system,"Segoe UI",sans-serif;line-height:1.75}}
a{{color:inherit}}
.w{{max-width:900px;margin:0 auto;padding:0 14px}}
header{{background:#0b2e22;color:#f4e4b6;padding:16px 0}}
header .w{{display:flex;align-items:center;justify-content:space-between;gap:10px;flex-wrap:wrap}}
header b{{font-size:17px;color:#fff}}
header a{{color:#f4e4b6;font-weight:800;font-size:13px;text-decoration:none;border:1.5px solid #2c5a48;border-radius:999px;padding:7px 13px}}
.crumb{{font-size:12.5px;color:#7a8a80;margin:14px 0 0}}
.crumb a{{text-decoration:none;font-weight:800;color:#2c5a48}}
h1.t{{font-size:22px;margin:6px 0 4px}}
.sub{{margin:0 0 14px;color:#4d6156;font-size:13.5px}}
.cta{{display:flex;gap:8px;flex-wrap:wrap;margin:0 0 18px}}
.cta a{{display:inline-block;background:#c8a24a;color:#1d1503;font-weight:900;font-size:13px;border-radius:999px;padding:8px 16px;text-decoration:none}}
.cta a.alt{{background:#fff;border:1.5px solid #e3ddcc;color:#0b2e22}}
.sec{{background:#fff;border:1.5px solid #e3ddcc;border-radius:16px;padding:14px 16px 16px;margin:0 0 14px}}
.sec h1{{font-size:20px;line-height:1.35;margin:2px 0 8px}}
.sec h2{{font-size:16.5px;margin:18px 0 6px;color:#0b2e22}}
.sec h3{{font-size:14.5px;margin:14px 0 4px;color:#0b2e22}}
.sec p,.sec li{{font-size:14px;line-height:1.8;color:#1d3329}}
.sec ul,.sec ol{{margin:0 18px 8px 0;padding:0}}
.sec li{{margin:0 0 5px}}
.lead{{font-size:15px!important;color:#0b2e22!important;font-weight:700}}
.kick{{display:inline-block;background:#c8a24a;color:#1d1503;font-weight:900;font-size:11px;border-radius:999px;padding:3px 11px;margin-bottom:6px}}
.box{{background:#eef5f0;border-right:4px solid #0b2e22;border-radius:10px;padding:10px 12px;margin:10px 0}}
.box .t{{font-weight:900;font-size:13.5px;color:#0b2e22;margin-bottom:4px}}
.box p,.box li{{font-size:13.5px!important;margin:0 0 4px}}
.warn{{background:#fdf3dc;border-right:4px solid #c8a24a;border-radius:10px;padding:10px 12px;margin:10px 0;font-size:13.5px}}
.field{{background:#0b2e22;color:#fff;border-radius:10px;padding:11px 13px;margin:10px 0}}
.field .t{{color:#e9c96b;font-weight:900;font-size:12px;margin-bottom:3px}}
.field p{{color:#fff!important;font-size:14.5px!important;margin:0}}
.src{{font-size:11.5px;color:#7a8a80;margin:6px 0 0}}
table{{width:100%;border-collapse:collapse;margin:8px 0;font-size:12.8px}}
th{{background:#0b2e22;color:#fff;font-weight:800;padding:7px 6px;text-align:right;font-size:12.5px}}
td{{padding:7px 6px;border-bottom:1px solid #e3ddcc;vertical-align:top;line-height:1.6}}
tr:nth-child(even) td{{background:#f7f7f2}}
td.k{{font-weight:900;color:#0b2e22;white-space:nowrap}}
.step{{display:flex;gap:10px;align-items:flex-start;border-bottom:1px solid #e3ddcc;padding:8px 0}}
.step .n{{flex:0 0 26px;height:26px;background:#0b2e22;color:#fff;font-weight:900;border-radius:50%;display:flex;align-items:center;justify-content:center;font-size:13px}}
.step .b{{flex:1}}
.step .b b{{display:block;font-size:14px}}
.step .b span{{font-size:13px;color:#3d5a4c}}
.step .go{{font-size:11px;background:#fbf2d9;color:#8a6d1c;border-radius:999px;padding:2px 9px;white-space:nowrap;font-weight:800}}
.pair{{border:1.5px solid #e3ddcc;border-radius:12px;padding:10px 12px;margin:0 0 10px}}
.pair b{{font-size:14px}}
.pair p{{font-size:13.5px!important;margin:3px 0 0}}
.grid{{display:grid;grid-template-columns:minmax(0,1fr);gap:10px}}
@media(min-width:680px){{.grid{{grid-template-columns:1fr 1fr}}}}
.bk{{display:flex;gap:11px;background:#fff;border:1.5px solid #e3ddcc;border-radius:16px;padding:11px}}
.bk.soon{{opacity:.72}}
.ic{{flex:0 0 44px;height:44px;border-radius:12px;background:#0b2e22;color:#f4e4b6;display:flex;align-items:center;justify-content:center;font-weight:900;font-size:15px}}
.bd{{min-width:0;flex:1}}
.bd b{{display:block;font-size:14.5px;margin-bottom:2px}}
.bd p{{margin:0 0 4px;font-size:12.8px;color:#4d6156}}
.meta{{font-size:11.5px;color:#7a8a80;font-weight:700}}
.dl{{display:inline-block;margin:4px 4px 0 0;background:#c8a24a;color:#1d1503;font-weight:900;font-size:12.5px;border-radius:999px;padding:6px 14px;text-decoration:none}}
.dl.alt{{background:#fff;border:1.5px solid #e3ddcc;color:#0b2e22}}
.nav2{{display:flex;justify-content:space-between;gap:10px;margin:6px 0 24px;font-size:13px}}
.nav2 a{{text-decoration:none;font-weight:800;color:#2c5a48;background:#fff;border:1.5px solid #e3ddcc;border-radius:999px;padding:7px 14px}}
footer{{background:#0b2e22;color:#f4e4b6;padding:18px 0;font-size:12.5px;text-align:center;margin-top:26px}}
footer b{{color:#fff}}
footer a{{color:#f4e4b6;font-weight:800;text-decoration:none}}
@media(max-width:520px){{table{{font-size:12px}}th,td{{padding:6px 4px}}}}
</style>
</head>
<body>
<header><div class="w"><b>اجرو تيك جروب</b><div><a href="index.html">الرئيسية</a> <a href="videos.html">الفيديوهات</a> <a href="guide.html">دليل المبيدات</a></div></div></header>
<main><div class="w">
'''
FOOT = '''
</div></main>
<footer><div class="w"><b>اجرو تيك جروب</b> — دليل المبيدات · <b>م. كريم ربيع</b> — مهندس مكافحة آفات<br><a href="guide.html">كل أقسام الدليل</a> · <a href="index.html">الموقع</a></div></footer>
</body></html>
'''

def pages(path):
    raw = open(path, encoding='utf-8').read()
    body = raw.split('<body>', 1)[1]
    chunks = re.split(r'<div class="page[^"]*">', body)
    out = []
    for c in chunks[1:]:
        c = c.strip()
        if c.endswith('</body></html>'):
            c = c[:-len('</body></html>')].strip()
        if c.endswith('</div>'):
            c = c[:-6]
        c = re.sub(r'<div class="top">.*?</div>\s*', '', c, flags=re.S)
        c = re.sub(r'<span class="kick">.*?</span>\s*', '', c, flags=re.S)
        c = re.sub(r'<div class="foot">.*?</div>\s*', '', c, flags=re.S)
        out.append(c.strip())
    return out

def build():
    built = []
    for num, title, slug, srcf, prange, desc, npages, pdf in SECTIONS:
        pgs = pages(os.path.join(SRC, srcf))
        body = '\n'.join('<section class="sec">%s</section>' % p for p in pgs)
        nxt = SECTIONS[SECTIONS.index((num,title,slug,srcf,prange,desc,npages,pdf))+1] if num < len(SECTIONS) else None
        nav = '<div class="nav2"><a href="guide.html">← كل الأقسام</a>'
        nav += ('<a href="%s.html">القسم اللي بعده: %s →</a>' % (nxt[2], nxt[1])) if nxt else ''
        nav += '</div>'
        doc = HEAD.format(title=title, desc=desc)
        doc += '<div class="crumb"><a href="guide.html">دليل المبيدات</a> › القسم %d</div>' % num
        doc += '<h1 class="t">%s</h1>' % title
        doc += '<p class="sub">صفحة %s من الكتاب · %s · م. كريم ربيع</p>' % (prange, npages)
        doc += '<div class="cta"><a href="downloads/%s" download>تحميل القسم PDF (A5)</a><a class="alt" href="guide.html">فهرس الدليل</a></div>' % pdf
        doc += body + nav + FOOT
        open(os.path.join(ROOT, slug + '.html'), 'w', encoding='utf-8').write(doc)
        built.append((num, title, slug, desc, npages, pdf, prange))
    # index
    cards = []
    for num, title, slug, desc, npages, pdf, prange in built:
        cards.append('''<div class="bk"><div class="ic">%d</div><div class="bd"><b>%s</b><p>%s</p><p class="meta">%s · صفحة %s</p><a class="dl" href="%s.html">اقرا القسم</a> <a class="dl alt" href="downloads/%s" download>PDF</a></div></div>''' % (num, title, desc, npages, prange, slug, pdf))
    soon = []
    for num, title, desc in PLANNED:
        soon.append('<div class="bk soon"><div class="ic">%d</div><div class="bd"><b>%s</b><p>%s</p><p class="meta">قريبًا</p></div></div>' % (num, title, desc))
    doc = HEAD.format(title='دليل المبيدات', desc='دليل المبيدات من تأليف م. كريم ربيع: من العرض للتشخيص، المستحضرات، المجاميع، اختيار المبيد، تانك الرش، وخطة الموسم. PDF للجيب وقراءة على الموقع.')
    doc += '<h1 class="t">دليل المبيدات</h1>'
    doc += '<p class="sub">تأليف <b>م. كريم ربيع</b> — مهندس مكافحة آفات · أجرو تيك للتنمية الزراعية</p>'
    doc += '''<section class="sec"><p class="lead">دليل شغل، مش كتاب تقراه من الأول للآخر: تبدأ من اللي شايفه في الأرض، وتنتهي بقرار رش مكتوب ومحسوب.</p>
<div class="box"><div class="t">الخلاصة في ٥ نقط</div><ol><li>مرتّب بترتيب الشغل في الحقل، مش ترتيب أبجدي.</li><li>كل قسم بيجاوب على سؤال واحد.</li><li>الأرقام والجداول والصور هي اللي بتحمل المعلومة.</li><li>كل رقم له مصدر مكتوب في الهامش أو في الملاحق.</li><li>أي تعديل بعد الطبع بيتحدّث في نسخة الموقع.</li></ol></div>
<p><b>مش كتاب توصيات.</b> جداول المستحضرات المسجّلة مكانها كتاب لجنة المبيدات. اللي هنا: إزاي تختار وتسأل وتقرر، والاسم التجاري والمعدل في مكانهم الصح جوه القرار.</p>
<p>كل قسم بيتنشر بنسختين: <b>PDF مقاس A5</b> يدخل شنطة الرش، و<b>قراءة على الموقع</b> من الموبايل. والدليل كله موجود في ملف واحد كمان.</p>
<div class="cta"><a href="downloads/guide-full.pdf" download>تحميل الدليل كامل — ١١ قسم · ٦٦ صفحة A5</a></div></section>'''
    doc += '<h2 style="font-size:17px;margin:20px 0 10px">أقسام الدليل</h2><div class="grid">' + ''.join(cards) + '</div>'
    if soon:
        doc += '<h2 style="font-size:17px;margin:24px 0 10px">الأقسام الجاية</h2><div class="grid">' + ''.join(soon) + '</div>'
    doc += FOOT
    doc = doc.replace('footer{background', 'footer{background')
    open(os.path.join(ROOT, 'guide.html'), 'w', encoding='utf-8').write(doc)
    print('built', len(built), 'sections')

if __name__ == '__main__':
    build()
