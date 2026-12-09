# -*- coding: utf-8 -*-
import re
p = '/downloads/agrotech-repo/about.html'
s = open(p, encoding='utf-8').read()

start = s.index('<div class="who-card" id="who-profile">')
end_marker = '<div class="who-rule" id="who-rule"></div>'
end = s.index(end_marker)
tail_end = s.index('</div>', s.index('<div class="who-stats" id="who-stats"></div>')) + len('</div>')

def li(t):
    return '<li>' + t + '</li>'

def entry(title, org, dates, bullets):
    b = ''.join(li(x) for x in bullets)
    return ('<div class="cv-item"><p class="cv-item-h"><b>' + title + '</b> — ' + org +
            ((' <span class="cv-date">' + dates + '</span>') if dates else '') +
            '</p><ul class="cv-list">' + b + '</ul></div>')

edu_rows = ''.join(
    '<div class="who-row"><b>%s</b><span>%s</span></div>' % (k, v) for k, v in [
        ('المؤهل', 'بكالوريوس العلوم الزراعية'),
        ('الكلية والجامعة', 'كلية الزراعة — جامعة الإسكندرية (٢٠١٩ – ٢٠٢٣)'),
        ('التخصص', 'إنتاج نباتي'),
        ('التقدير', 'امتياز مع مرتبة الشرف'),
        ('المعدل التراكمي', 'GPA 3.70 / 4.0'),
        ('الترتيب', 'الثاني على الدفعة'),
    ])

exp = (
    entry('مهندس إنتاج فراولة', 'شركة السالمية أو العامرية للأبحاث والتنمية الزراعية', '٣٠/١١/٢٠٢٤ – ٦/٦/٢٠٢٥', [
        'متابعة جميع العمليات الزراعية في المشتل قبل الإنتاج: مكافحة الآفات، الري، والتسميد.',
        'متابعة العمليات الزراعية في أرض الإنتاج: الزراعة، الترقيع، الخف، الملش، التوريق، وجمع المحصول.',
        'متابعة ومكافحة جميع آفات الفراولة، ومتابعة عمليات الري والتسميد.',
    ]) +
    entry('مهندس مكافحة', 'شركة الروضة للتنمية الزراعية', '١/٥/٢٠٢٣ – ٦/٧/٢٠٢٣', [
        'تشخيص أشهر الآفات والأمراض الفطرية والحشرية التي تصيب محصول العنب وتحديد المبيدات المناسبة.',
        'متابعة دورية لجميع العمليات الزراعية ونظم الري والتسميد داخل مزرعة العنب.',
    ])
)

train = (
    entry('متدرب في سلامة الغذاء والجودة', 'مصنع جريت فودز للأغذية — برج العرب', 'مايو – أغسطس ٢٠٢٥', [
        'دراسة طرق تجميد اللحوم والخضروات والفواكه، وتطبيق أساسيات ISO 9001 و ISO 22000 ونقاط التحكم الحرجة HACCP.',
    ]) +
    entry('متدرب في معمل تحليل متبقيات المبيدات', 'المعمل المركزي لتحضير مستحضرات المبيدات QCAP — القاهرة', 'أغسطس ٢٠٢٤', [
        'إعداد العينات وتحليل متبقيات المبيدات باستخدام الكروماتوجرافيا HPLC و GC-MS.',
        'مراقبة الجودة المخبرية ومعايير سلامة الغذاء.',
    ]) +
    entry('متدرب في برنامج ابتكار الزراعة المستدامة', 'منظمة الأغذية والزراعة FAO — برنامج Pioneer', 'أكتوبر ٢٠٢٤', [
        'تطوير وتقديم مشروع ECO Sprout: مفهوم زراعي مستدام لزراعة الذرة باستخدام بدائل حيوية للأسمدة الكيميائية.',
    ]) +
    entry('متدرب في برنامج إنتاج بروتين الحشرات المستدامة', 'كلية الزراعة — جامعة القاهرة', 'أغسطس – سبتمبر ٢٠٢١', [
        'مشروع بحثي حول تحسين أنظمة إنتاج Tenebrio molitor لأعلاف الحيوانات المستدامة.',
        '٤ تجارب تغذية خاضعة للرقابة، نتج عنها نسبة بروتين خام 54.2% بطريقة Kjeldahl ودهون 43.2% باستخلاص Soxhlet.',
    ]) +
    entry('دورة مطبقي المبيدات وتدريب عملي', 'مديرية الزراعة بالإسكندرية', 'يناير ٢٠٢٣', [
        'تدريب نظري وعملي على أنواع المبيدات ومستحضراتها وتخصص كل مبيد لكل آفة حشرية وفطرية وأكاروسية ونيماتودية.',
    ]) +
    entry('تدريب إدارة المحاصيل والآفات', 'مزرعة كلية الزراعة — جامعة الإسكندرية', 'فبراير – مارس ٢٠٢٢', [
        'تدريب عملي على زراعة المحاصيل واستكشاف الآفات وتطبيق تقنيات المكافحة.',
    ]) +
    entry('تدريب صناعة المبيدات والأسمدة', 'مصنع كفر الزيات للمبيدات والأسمدة — النوبارية', '٢٠٢٢ – ٢٠٢٣', [
        'التعرف على خطوط إنتاج المبيدات والأسمدة ومراحل التصنيع والتعبئة.',
    ])
)

certs = ''.join(li(x) for x in [
    'FSSC 22000 — نظام سلامة الغذاء',
    'ISO 22000 — إدارة سلامة الغذاء',
    'HACCP — تحليل المخاطر ونقاط التحكم الحرجة',
    'ISO 9001 — إدارة الجودة',
    'ISO 31000 — إدارة المخاطر',
    'أساسيات ومبادئ الأحياء الدقيقة',
])

def chips(items):
    return ''.join('<span class="cv-chip">%s</span>' % x for x in items)

skills_tech = ['تشخيص الآفات والأمراض النباتية', 'الإدارة المتكاملة للآفات IPM', 'كيمياء المبيدات',
               'الزراعة المستدامة', 'التحاليل المعملية HPLC و GC-MS و Kjeldahl و Soxhlet', 'Microsoft Office']
skills_soft = ['تواصل', 'عمل جماعي', 'حل مشكلات', 'قيادة', 'تطوير مستمر', 'ابتكار وإبداع']

new = '''<div class="who-card" id="who-profile">
      <div class="who-photo" id="who-photo" aria-hidden="true"><img src="images/brand/kareem-rabie-agrotech-pest-control.jpg" alt="" width="74" height="74" decoding="async"></div>
      <div class="who-text">
        <h2 id="who-name">كريم ربيع سعد</h2>
        <p class="who-role" id="who-role">مهندس زراعي | تخصص إنتاج نباتي</p>
        <p class="who-loc" id="who-loc">العامرية، الإسكندرية، مصر</p>
        <div id="who-bio"><p>مهندس زراعي، الثاني على دفعة الإنتاج النباتي بكلية الزراعة جامعة الإسكندرية ٢٠٢٣. خبرة في الإدارة المتكاملة للآفات IPM، كيمياء المبيدات، تشخيص الأمراض النباتية، ووضع خطط التسميد والمكافحة، وإدارة البيوت المحمية والمزارع.</p></div>
        <p class="cv-contact">تليفون: <a href="tel:+201101871185">01101871185</a> · <a href="tel:+201211891383">01211891383</a><br>إيميل: <a href="mailto:kemorabiee4@gmail.com">kemorabiee4@gmail.com</a></p>
      </div>
    </div>

    <div class="cv-block" id="cv-education">
      <h2 class="cv-h">التعليم</h2>
      <div class="who-fields">''' + edu_rows + '''</div>
    </div>

    <div class="cv-block" id="cv-work">
      <h2 class="cv-h">الخبرة العملية</h2>
      ''' + exp + '''
    </div>

    <div class="cv-block" id="cv-training">
      <h2 class="cv-h">التدريبات العلمية والعملية</h2>
      ''' + train + '''
    </div>

    <div class="cv-block" id="cv-certs">
      <h2 class="cv-h">الشهادات والدورات</h2>
      <ul class="cv-list">''' + certs + '''</ul>
    </div>

    <div class="cv-block" id="cv-skills">
      <h2 class="cv-h">المهارات</h2>
      <p class="cv-sub">المهارات الفنية</p>
      <div class="cv-chips">''' + chips(skills_tech) + '''</div>
      <p class="cv-sub">المهارات الشخصية</p>
      <div class="cv-chips">''' + chips(skills_soft) + '''</div>
    </div>

    <div class="cv-block" id="cv-langs">
      <h2 class="cv-h">اللغات</h2>
      <div class="who-fields"><div class="who-row"><b>العربية</b><span>اللغة الأم</span></div><div class="who-row"><b>الإنجليزية</b><span>مستوى جيد</span></div></div>
    </div>

    <div class="who-rule" id="who-rule"></div>'''

s = s[:start] + new + s[tail_end:]

# drop the now-unused fetch script
i = s.find("<script>\n(function(){\n  function esc(s)")
if i != -1:
    j = s.index('</script>', i) + len('</script>')
    s = s[:i] + s[j:]

# Person schema
old_schema_start = s.index('"@type": "Person"')
seg_end = s.index('</script>', old_schema_start)
seg = s[old_schema_start:seg_end]
print('SCHEMA SEG:', seg[:900])
open('/tmp/seg.txt', 'w', encoding='utf-8').write(seg)
open(p, 'w', encoding='utf-8').write(s)
print('rewritten', len(s))
