#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""صفحة إدارة مقاومة المبيدات IRAC — نسخة عربية مطابقة لريفنس كريم.
المحتوى: جدول MoA من الريفنس (12 مجموعة)، القواعد الذهبية، استراتيجية الدوران،
المصادر من ملفات الريبو الحقيقية. الهيدر والفوتر منسوخان حرفياً من index-v2.html."""
import io, os, re

SRC = 'index-v2.html'
OUT = 'irac.html'
CSSV = 1

src = io.open(SRC, encoding='utf-8').read()
header = src[src.index('<!-- ===== orange top bar ===== -->'):src.index('</header>') + len('</header>')]
footer = src[src.index('<!-- ===== الفوتر ===== -->'):]

def kb(p):
    return '%.1f MB' % (os.path.getsize(p) / 1048576.0)

# ---------- جدول MoA (12 مجموعة كما في الريفنس) ----------
ROWS = [
    ('1', '#E2662A', 'مثبطات إنزيم الأسيتيل كولين إستيراز (AChE)',
     'فوسفات عضوية، كاربامات', 'Chlorpyrifos, Pirimicarb, Methomyl', 'المن، الذبابة البيضاء، حرشفيات الأجنحة'),
    ('2', '#7A4FA3', 'سادّات قنوات الكلوريد المرتبطة بـ GABA',
     'سيكلودايين عضوية، فينيل بيرازولات', 'Fipronil, Endosulfan*', 'التربس، الذبابة البيضاء، حرشفيات الأجنحة'),
    ('3', '#B3261E', 'معدّلات قنوات الصوديوم',
     'بيريثرويدات، بيريثرينات', 'Lambda-cyhalothrin, Bifenthrin', 'المن، دودة اللوز، الخنافس'),
    ('4', '#13807F', 'ناهضات مستقبلات الأسيتيل كولين النيكوتينية',
     'نيونيكوتينويدات، نيكوتين', 'Imidacloprid, Thiamethoxam, Acetamiprid', 'المن، الذابة البيضاء، التربس'),
    ('6', '#2E7D32', 'منشّطات قنوات الكلوريد',
     'أفيرميكتينات، ميلبيمايسينات', 'Emamectin benzoate, Abamectin', 'حرشفيات الأجنحة، الأكاروسات، التربس'),
    ('11', '#1565C0', 'مدمّرات ميكروبية لغشاء الأمعاء المتوسط',
     'بكتيريا Bt، فيروسات باسيلو', 'Bacillus thuringiensis, NPV', 'حرشفيات الأجنحة (يرقات)'),
    ('15', '#C08A0B', 'مثبطات تصنيع الكيتين',
     'بنزويل يوريا', 'Lufenuron, Chlorfluazuron', 'حرشفيات الأجنحة، الذبابة البيضاء'),
    ('18', '#D81B60', 'ناهضات مستقبل الإيكدايزون',
     'داي أسيل هيدرازينات', 'Methoxyfenozide, Tebufenozide', 'حرشفيات الأجنحة'),
    ('20', '#8D6E63', 'مثبطات مركب I لنقل الإلكترون',
     'مبيدات أكاروسية METI', 'Fenpyroximate, Pyridaben', 'الأكاروسات، الذبابة البيضاء، التربس'),
    ('22', '#6A1B9A', 'سادّات قنوات الصوديوم المعتمدة على الجهد',
     'أوكساديازينات، سيميكاربازونات', 'Indoxacarb', 'حرشفيات الأجنحة، التربس'),
    ('28', '#1A237E', 'معدّلات مستقبل الريانودين',
     'دياميدات', 'Chlorantraniliprole, Cyantraniliprole', 'حرشفيات الأجنحة، الخنافس'),
    ('29', '#558B2F', 'معدّلات قناة TRPV في الأعضاء الحسية',
     'بيريدين أزوميثينات', 'Pymetrozine', 'المن، الذبابة البيضاء، نطاطات الأوراق'),
]
ROWS[3] = ('4', '#13807F', 'ناهضات مستقبلات الأسيتيل كولين النيكوتينية',
           'نيونيكوتينويدات، نيكوتين', 'Imidacloprid, Thiamethoxam, Acetamiprid', 'المن، الذبابة البيضاء، التربس')

# ---------- الآفات الرئيسية ----------
PESTS = [
    ('images/irac/aphid.jpg', 'المن', 'Myzus persicae', 'h', 'خطورة عالية'),
    ('images/irac/whitefly.webp', 'الذبابة البيضاء', 'Bemisia tabaci', 'vh', 'خطورة عالية جداً'),
    ('images/irac/thrips.jpg', 'التربس', 'Frankliniella occidentalis', 'h', 'خطورة عالية'),
    ('images/irac/bollworm.webp', 'دودة اللوز', 'Helicoverpa armigera', 'vh', 'خطورة عالية جداً'),
    ('images/irac/colorado.jpg', 'خنفساء كولورادو', 'Leptinotarsa decemlineata', 'm', 'خطورة متوسطة'),
]

RULES = [
    ('دوّر مجاميع MoA', 'بدّل بين أرقام MoA مختلفة داخل الجيل الواحد للآفة.'),
    ('جرعة كاملة وتوجيه صح', 'استخدم الجرعة الموصى بها والتوقيت والتغطية الصحيحة.'),
    ('قلّل عدد الرشّات', 'تجنّب تكرار نفس MoA — التزم بالحد الأقصى في الموسم وإرشادات IRAC.'),
    ('اجمع وسائل المكافحة', 'كامِل مع الإدارة المتكاملة: مسح الحقل، حدود التدخل، العمليات الزراعية، المكافحة الحيوية.'),
    ('راقب وسجّل', 'تابع الفاعلية، وسجّل كل رشّة، وأبلغ عن أي مقاومة مشتبهة.'),
]

STEPS = [
    ('4', '#13807F', 'رشّة ١', 'أول الموسم', 'نيونيكوتينويد', 'images/irac/aphid.jpg'),
    ('3', '#B3261E', 'رشّة ٢', 'منتصف الموسم', 'بيريثرويد', 'images/irac/whitefly.webp'),
    ('6', '#2E7D32', 'رشّة ٣', 'منتصف الموسم', 'أفيرمكتين', 'images/irac/bollworm.webp'),
    ('28', '#1A237E', 'رشّة ٤', 'آخر الموسم', 'دياميد', 'images/irac/colorado.jpg'),
]

RES = [
    ('downloads/shuruh-irac-2026.pdf', 'شرح تصنيف IRAC 2026', 'PDF · ' + kb('downloads/shuruh-irac-2026.pdf'), 'doc'),
    ('downloads/poster-irac-2026.png', 'بوستر IRAC 2026', 'PNG · ' + kb('downloads/poster-irac-2026.png'), 'img'),
    ('downloads/altawsiyat-2026.pdf', 'كتاب التوصيات المعتمدة 2026', 'PDF · ' + kb('downloads/altawsiyat-2026.pdf'), 'doc'),
    ('irac-groups.html', 'فهرس المجموعات الكامل', '٦٩ مجموعة · تفاعلي', 'grid'),
]

I_DOC = '<svg viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8z"/><path d="M14 3v5h5"/></svg>'
I_IMG = '<svg viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="4" width="18" height="16" rx="2"/><circle cx="8.5" cy="9.5" r="1.5"/><path d="M21 16l-5-5L5 20"/></svg>'
I_GRID = '<svg viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="3" width="7" height="7" rx="1"/><rect x="14" y="3" width="7" height="7" rx="1"/><rect x="3" y="14" width="7" height="7" rx="1"/><rect x="14" y="14" width="7" height="7" rx="1"/></svg>'
I_CHART = '<svg viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 20V10M10 20V4M16 20v-7M22 20H2"/></svg>'
ICONS = {'doc': I_DOC, 'img': I_IMG, 'grid': I_GRID}

rows_html = []
for code, col, moa, chem, act, tgt in ROWS:
    rows_html.append(
        '<tr><td><a class="ir-g" href="irac-groups.html" style="background:%s" title="المجموعة %s في فهرس IRAC">%s</a></td>'
        '<td class="ir-moa">%s</td><td>%s</td><td class="ir-act">%s</td><td>%s</td></tr>'
        % (col, code, code, moa, chem, act, tgt))

pests_html = ''.join(
    '<a class="ir-pest" href="enemies.html"><div class="ph"><img src="%s" alt="%s" loading="lazy"></div>'
    '<div class="bd"><b>%s</b><i>%s</i><span class="risk"><span class="ir-risk %s">%s</span></span></div></a>'
    % (img, ar, ar, sci, cls, lbl)
    for img, ar, sci, cls, lbl in PESTS)

rules_html = ''.join(
    '<div class="ir-rule"><span class="n">%s</span><div><b>%s</b><span>%s</span></div></div>' % (i + 1, t, d)
    for i, (t, d) in enumerate(RULES))

steps_html = ''
for i, (moa, col, name, when, cls, img) in enumerate(STEPS):
    if i:
        steps_html += '<div class="ir-arrow"><svg viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="M19 12H5M11 6l-6 6 6 6"/></svg></div>'
    steps_html += ('<div class="ir-step"><div class="top"><span class="moa" style="background:%s">%s</span>'
                   '<div><div class="nm">%s</div><div class="tm">%s</div></div></div>'
                   '<div class="img"><img src="%s" alt="" loading="lazy"></div><div class="cls">MoA %s · %s</div></div>'
                   % (col, moa, name, when, img, moa, cls))
steps_html += ('<div class="ir-arrow"><svg viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="M19 12H5M11 6l-6 6 6 6"/></svg></div>'
               '<div class="ir-step nc"><span class="leaf"><svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 21V11"/><path d="M12 13C9 13 6.5 11 6.5 7.5 10 7.5 12 9.5 12 13zM12 13c3 0 5.5-2 5.5-5.5C14 7.5 12 9.5 12 13z"/></svg></span>'
               '<div><div class="nm">بدون كيماوي</div><div class="tm">بين المحاصيل</div>'
               '<div class="cls">زراعي / حيوي + متابعة</div></div></div>')

res_html = ''.join(
    '<a href="%s"><span class="ic">%s</span><span><b>%s</b><span>%s</span></span></a>' % (h, ICONS[ic], t, s)
    for h, t, s, ic in RES)

head = '''<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>إدارة مقاومة المبيدات IRAC | اجرو تيك جروب</title>
<meta name="description" content="إدارة مقاومة المبيدات بمجاميع طريقة التأثير (MoA) من IRAC: جدول المجموعات، القواعد الذهبية لـ IRM، واستراتيجية دوران المبيدات للمحاصيل.">
<meta name="theme-color" content="#085715">
<link rel="stylesheet" href="fonts/cairo.css?v=567">
<link rel="stylesheet" href="fonts/serif.css?v=1">
<link rel="stylesheet" href="shop.css?v=3">
<link rel="stylesheet" href="home-v2.css?v=6">
<link rel="stylesheet" href="irac.css?v=%d">''' % CSSV

main = '''
<div class="ir-wrap"><nav class="ir-crumb"><a href="index.html">الرئيسية</a><span>‹</span><a href="articles.html">مركز المعرفة</a><span>‹</span><a href="enemies.html">مكافحة الآفات</a><span>‹</span>إدارة مقاومة IRAC</nav></div>

<!-- ===== hero ===== -->
<section class="ir-hero">
  <div class="ir-wrap">
    <div class="ir-hero-in">
      <div>
        <span class="ir-badge"><svg viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3l7 3v6c0 4-3 7-7 9-4-2-7-5-7-9V6z"/><path d="M9 12l2 2 4-4"/></svg> حماية المحاصيل · إدارة المقاومة</span>
        <h1 class="ir-h1">إدارة مقاومة<em>المبيدات</em></h1>
        <p class="ir-lead">باستخدام مجاميع طريقة التأثير (MoA) من IRAC للحفاظ على فاعلية المبيدات وحماية المحصول وضمان مكافحة مستدامة للآفات.</p>
        <div class="ir-chips">
          <span class="ir-chip"><svg viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3l7 3v6c0 4-3 7-7 9-4-2-7-5-7-9V6z"/><path d="M9 12l2 2 4-4"/></svg> تصنيف IRAC</span>
          <span class="ir-chip"><svg viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M20 12a8 8 0 1 1-2.3-5.6"/><path d="M20 4v5h-5"/></svg> الدوران بالـ MoA — مش بالبراند</span>
          <span class="ir-chip"><svg viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 21V11"/><path d="M12 13C9 13 6.5 11 6.5 7.5 10 7.5 12 9.5 12 13zM12 13c3 0 5.5-2 5.5-5.5C14 7.5 12 9.5 12 13z"/></svg> للمزارعين والمرشدين</span>
        </div>
      </div>
      <div class="ir-hero-card">
        <span class="ic"><svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="3" width="7" height="7" rx="1"/><rect x="14" y="3" width="7" height="7" rx="1"/><rect x="3" y="14" width="7" height="7" rx="1"/><rect x="14" y="14" width="7" height="7" rx="1"/></svg></span>
        <b>تصنيف طريقة التأثير</b>
        <small>IRAC MoA Classification v11.2 (2024)</small>
        <a href="irac-groups.html">افتح فهرس المجموعات ←</a>
      </div>
    </div>
  </div>
</section>

<!-- ===== ما هو IRAC MoA + الآفات ===== -->
<section class="ir-sec">
  <div class="ir-wrap">
    <div class="ir-2col">
      <div class="ir-panel">
        <h3><span class="ic"><svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 20V10M10 20V4M16 20v-7M22 20H2"/></svg></span> راقب خطر المقاومة — الآفات الرئيسية</h3>
        <div class="ir-pests">%s</div>
        <a class="ir-more" href="enemies.html">شوف كل الآفات ←</a>
      </div>
      <div class="ir-panel">
        <h2 class="ir-h2" style="font-size:21px">ما هو IRAC MoA؟</h2>
        <p>لجنة العمل لمقاومة المبيدات (IRAC) بتصنّف المبيدات حسب طريقة التأثير — إزاي بتقتل الآفة المستهدفة. المنتجات اللي ليها نفس رقم MoA بتشترك في نفس الهدف البيوكيميائي، فالدوران بين مجاميع MoA مختلفة بيقلّل الضغط الانتخابي وبيأخّر المقاومة.</p>
        <div class="ir-stats">
          <div class="ir-stat"><svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M10.3 3.9L2.6 17a2 2 0 0 0 1.7 3h15.4a2 2 0 0 0 1.7-3L13.7 3.9a2 2 0 0 0-3.4 0z"/><path d="M12 9v4M12 17h.01"/></svg><div><b>٧٥٪</b><span>من أهم الآفات أظهرت مقاومة لمبيد واحد على الأقل*</span></div></div>
          <div class="ir-stat"><svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M20 12a8 8 0 1 1-2.3-5.6"/><path d="M20 4v5h-5"/></svg><div><b>1 MoA</b><span>لكل جيل من الآفة — دوّر دايمًا</span></div></div>
          <div class="ir-stat"><svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 21V11"/><path d="M12 13C9 13 6.5 11 6.5 7.5 10 7.5 12 9.5 12 13zM12 13c3 0 5.5-2 5.5-5.5C14 7.5 12 9.5 12 13z"/></svg><div><b>عمر أطول</b><span>للمنتج وتحكم أفضل</span></div></div>
        </div>
        <div class="ir-src">* رصد المقاومة العالمي — IRAC / FAO، 2024.</div>
      </div>
    </div>
  </div>
</section>

<!-- ===== جدول MoA + القواعد ===== -->
<section class="ir-sec tint">
  <div class="ir-wrap">
    <div class="ir-tgrid">
      <div class="ir-rules">
        <h3>القواعد الذهبية لـ IRM</h3>
        %s
        <div class="foot"><svg viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 21V11"/><path d="M12 13C9 13 6.5 11 6.5 7.5 10 7.5 12 9.5 12 13zM12 13c3 0 5.5-2 5.5-5.5C14 7.5 12 9.5 12 13z"/></svg><span>الإدارة الجيدة للمقاومة = محصول مستدام للمستقبل.</span></div>
      </div>
      <div class="ir-tcard">
        <div class="ir-thead">
          <div>
            <h3><span class="ic"><svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="3" width="7" height="7" rx="1"/><rect x="14" y="3" width="7" height="7" rx="1"/><rect x="3" y="14" width="7" height="7" rx="1"/><rect x="14" y="14" width="7" height="7" rx="1"/></svg></span> مجاميع MoA من IRAC</h3>
            <div class="s">دوّر برقم MoA — ممنوع رشّتين ورا بعض من نفس المجموعة.</div>
          </div>
          <a class="ir-srcbtn" href="downloads/shuruh-irac-2026.pdf">المصدر: IRAC MoA Classification v11.2 (2024) <svg viewBox="0 0 24 24" width="12" height="12" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M14 3h7v7"/><path d="M10 14L21 3"/><path d="M21 14v7H3V3h7"/></svg></a>
        </div>
        <div class="ir-tscroll">
          <table class="ir-t">
            <thead><tr><th>مجموعة MoA</th><th>طريقة التأثير</th><th>العائلات الكيميائية</th><th>أمثلة المواد الفعالة</th><th>الآفات المستهدفة</th></tr></thead>
            <tbody>
            %s
            </tbody>
          </table>
        </div>
        <div class="ir-tfoot">
          <div class="ir-tip"><svg viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M9 18h6M10 22h4"/><path d="M12 2a7 7 0 0 0-4 12.7V18h8v-3.3A7 7 0 0 0 12 2z"/></svg><span>نصيحة: بص على رقم MoA على البطاقة. أسماء تجارية مختلفة ممكن تشترك في نفس رقم MoA.</span></div>
          <div class="ir-links">
            <a class="ir-btn" href="downloads/poster-irac-2026.png">حمّل بوستر IRAC 2026 (PNG)</a>
            <a class="ir-btn ghost" href="irac-groups.html">افتح فهرس المجموعات الكامل ←</a>
          </div>
        </div>
      </div>
    </div>

    <!-- ===== استراتيجية الدوران ===== -->
    <div class="ir-rot" style="margin-top:18px">
      <div class="ir-rot-h">
        <div>
          <h3><span class="ic"><svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M20 12a8 8 0 1 1-2.3-5.6"/><path d="M20 4v5h-5"/></svg></span> استراتيجية الدوران — مثال على محاصيل الخضر (المن والذبابة البيضاء)</h3>
          <div class="s">ممنوع نفس مجموعة MoA ورا بعض. دوّر برقم MoA في كل نافذة رشّ.</div>
        </div>
        <div class="ir-legend"><i></i> MoA مختلف = دوران فعّال</div>
      </div>
      <div class="ir-steps">%s</div>
      <div class="ir-rot-foot">
        <div class="ir-result"><svg viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M20 6L9 17l-5-5"/></svg> النتيجة: مقاومة أقل، فاعلية محفوظة، وتحكم أكثر ثباتًا على مدار الموسم.</div>
        <a class="ir-btn" href="when.html">ابنِ خطة رشّك ←</a>
      </div>
    </div>

    <!-- ===== بانر المساعدة ===== -->
    <div class="ir-help">
      <div class="ir-help-in">
        <b>محتاج مساعدة في اختيار الدوران الصح؟</b>
        <span>كلّم فريق الإرشاد الزراعي بتاعنا وخطّط برنامج مقاومة مناسب لمحصولك وآفاتك.</span>
      </div>
      <div class="act"><a class="ir-btn" href="https://wa.me/201101871185">كلّم مستشار ←</a></div>
    </div>

    <!-- ===== مصادر مفيدة ===== -->
    <div style="margin-top:18px">
      <h2 class="ir-h2" style="font-size:20px">مصادر مفيدة</h2>
      <div class="ir-res">%s</div>
    </div>

    <!-- ===== نيوزليتر ===== -->
    <div class="ir-news">
      <div>
        <b>خليك متابع للمقاومة</b>
        <p>اشترك في تحديثات IRAC ومعلومات MoA الجديدة وتنبيهات الحقل.</p>
      </div>
      <div>
        <form class="ir-nl" onsubmit="return false">
          <input type="email" placeholder="بريدك الإلكتروني" aria-label="بريدك الإلكتروني">
          <button type="button">اشترك</button>
        </form>
        <div class="ir-priv">بتحترم خصوصيتك. تقدر تلغي الاشتراك في أي وقت.</div>
      </div>
    </div>

    <div class="ir-credits"><b>مصادر الصور:</b> المن — Scott Bauer / USDA، ملكية عامة (Wikimedia Commons) · التربس — Frank Peairs / Colorado State University / Bugwood.org، CC BY 3.0 (Wikimedia Commons) · الذبابة البيضاء — Stephen Ausmus، ملكية عامة (Wikimedia Commons) · دودة اللوز وخنفساء كولورادو — مكتبة صور الموقع.</div>
  </div>
</section>
''' % (pests_html, rules_html, ''.join(rows_html), steps_html, res_html)

html = ('<!DOCTYPE html>\n<html lang="ar" dir="rtl">\n<head>\n' + head + '\n</head>\n<body class="sr">\n\n'
        + header + '\n\n<main>' + main + '</main>\n\n' + footer)

io.open(OUT, 'w', encoding='utf-8').write(html)
print('wrote %s (%d bytes)' % (OUT, len(html.encode('utf-8'))))
