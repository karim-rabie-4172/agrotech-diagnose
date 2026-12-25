# -*- coding: utf-8 -*-
"""صفحة خدمة مكافحة الآفات + صفحة طلب استشارة — نفس قشرة about.html."""
import io, re, os

ROOT = os.path.dirname(os.path.abspath(__file__))
shell = io.open(os.path.join(ROOT, 'about.html'), encoding='utf-8').read()
HEAD = shell[:shell.index('<section class="ph-hero')]
TAIL = shell[shell.index('</main>') + len('</main>'):]


def page(title, desc, h1, crumb, body, img='about.webp', kick='', lead=''):
    h = HEAD
    h = re.sub(r'<title>.*?</title>', '<title>%s</title>' % title, h, count=1, flags=re.S)
    h = re.sub(r'<meta name="description" content="[^"]*"', '<meta name="description" content="%s"' % desc, h, count=1)
    hero = ('<section class="ph-hero ph-hero--img" style="background-image:linear-gradient(180deg,rgba(10,30,18,.18),rgba(10,30,18,.66)),url(\'images/heroes-sec/%s\');background-position:center 45%%"><div class="wrap">'
            '<div class="bc">الرئيسية/%s</div><h1>%s</h1>%s%s</div></section>'
            % (img, h1, h1, ('<div class="ph-kick">%s</div>' % kick) if kick else '',
               ('<p class="ph-lead">%s</p>' % lead) if lead else ''))
    return h + hero + '\n<main class="pg"><div class="wrap">\n' + crumb + body + '\n</div></main>' + TAIL


CRUMB = ('  <div class="pgh">\n'
         '    <a class="back" href="index.html">العودة للرئيسية <svg viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round"><path d="M10 5l7 7-7 7"/></svg></a>\n'
         '  </div>\n')

# ---------- ١) خدمة مكافحة الآفات ----------
pc_body = '''
  <div class="def">
    <div>
      <h2>البرنامج بيتبني على التشخيص، مش على الرش العشوائي</h2>
      <p>مكافحة الآفات في أجروتك بتبدأ من معرفة السبب الحقيقي: مرض فطري ولا بكتيري ولا فيروسي، حشرة ولا أكاروس، نقص عنصر، ولا مشكلة في الري والتربة. بعد التشخيص بيتبني برنامج مكافحة بمستحضرات مسجّلة في مصر، بمعدلاتها وفترات أمانها من توصيات لجنة المبيدات ٢٠٢٦ — ومكتوب مع كل مستحضر رقم صفحته في الكتاب.</p>
      <p>البرنامج بياخد في الحساب مجموعة المادة الفعالة (FRAC / IRAC / HRAC) عشان مايتكررش نفس المجموعة ورا بعضها والمقاومة ماتبانش في نص الموسم.</p>
    </div>
    <div class="pcard" style="display:flex;flex-direction:column;justify-content:center;gap:8px">
      <b>م. كريم ربيع</b>
      <span>مهندس مكافحة آفات — تشخيص وبرامج مكافحة</span>
      <a class="cv" href="https://wa.me/201101871185">اتكلم على واتساب</a>
    </div>
  </div>

  <div class="steps">
    <h2>الخدمة بتشتغل إزاي</h2>
    <ol>
      <li><b>تبعت الحالة</b> — صورة واضحة للعَرَض مع اسم المحصول والمرحلة وطريقة الري.</li>
      <li><b>تشخيص</b> — تحديد السبب من الأعراض والصورة، ولو محتاج أسئلة عن الحقل بنسألها.</li>
      <li><b>برنامج مكافحة</b> — المستحضر والمادة الفعالة والمعدل وفترة الأمان، وبدائل لو المستحضر مش متوفر أو حصلت مقاومة.</li>
      <li><b>متابعة</b> — تعديل البرنامج على حسب استجابة المحصول، وتوقيت الرشة الجاية.</li>
    </ol>
    <p class="note">مفيش تشخيص من غير صورة واضحة أو وصف دقيق. الحالة الناقصة بنطلب صورتها قبل ما نكتب أي برنامج.</p>
  </div>

  <div class="cg" style="margin-top:22px">
    <div class="cc">
      <span class="ci" style="background:#E8F5EC;color:#1E7B45">١</span>
      <h3>تشخيص الأمراض</h3>
      <p>بطاقات أمراض بالصور لكل محصول: الأعراض، والفرق بينها وبين الأمراض الشبيهة، والمكافحة.</p>
      <a class="cbtn" href="amrad.html">دليل الأمراض</a>
    </div>
    <div class="cc">
      <span class="ci" style="background:#FDF1E4;color:#B25C10">٢</span>
      <h3>دليل المستحضرات</h3>
      <p>المادة الفعالة والمستحضر والمعدل وفترة الأمان، من توصيات لجنة المبيدات ٢٠٢٦.</p>
      <a class="cbtn" href="pesticides.html">افتح الدليل</a>
    </div>
    <div class="cc">
      <span class="ci" style="background:#E8F1FA;color:#1B6FB8">٣</span>
      <h3>برامج المكافحة</h3>
      <p>برنامج لكل محصول ولكل آفة أو مرض، بالتوقيت والمعدل وفترة الأمان.</p>
      <a class="cbtn" href="programs.html">افتح البرامج</a>
    </div>
    <div class="cc">
      <span class="ci" style="background:#EEF1EA;color:#1E4620">٤</span>
      <h3>شخّص من صورة</h3>
      <p>ارفع صورة العَرَض وهات أقرب ٣ تشخيصات بالمواد الفعالة اللي بتكافحها.</p>
      <a class="cbtn" href="camera.html">شخّص بالكاميرا</a>
    </div>
    <div class="cc">
      <span class="ci" style="background:#F0EDF8;color:#5B3FA8">٥</span>
      <h3>الأعداء الطبيعية</h3>
      <p>المفترسات والمتطفلات اللي بتساعد في المكافحة، وإزاي تحافظ عليها في الحقل.</p>
      <a class="cbtn" href="enemies.html">افتح الأعداء</a>
    </div>
    <div class="cc">
      <span class="ci" style="background:#FDECEC;color:#B23A3A">٦</span>
      <h3>متبقيات التصدير</h3>
      <p>فترة الأمان قبل الحصاد، ومستويات المتبقيات اللي بتوقف الشحنة عند التصدير.</p>
      <a class="cbtn" href="residues.html">افتح المتبقيات</a>
    </div>
  </div>

  <div class="def" style="margin-top:22px">
    <div>
      <h2>اطلب استشارة لحالتك</h2>
      <p>اكتب المحصول والعَرَض والمساحة، وهنجهّزلك رسالة واتساب بكل التفاصيل. لو عندك صورة ابعتها في نفس المحادثة.</p>
    </div>
    <div class="pcard" style="display:flex;flex-direction:column;justify-content:center;gap:8px">
      <b>اطلب استشارة</b>
      <span>نموذج بسيط — الرسالة بتتجهّز على واتساب</span>
      <a class="cv" href="consult.html">افتح النموذج</a>
    </div>
  </div>
'''

# ---------- ٢) طلب استشارة ----------
consult_body = '''
  <div class="steps">
    <h2>اكتب الحالة</h2>
    <form id="cs" style="display:grid;gap:12px;margin-top:6px">
      <label style="display:grid;gap:6px"><b>الاسم</b>
        <input id="f-name" type="text" placeholder="اسمك" style="padding:12px;border-radius:12px;border:1px solid rgba(255,255,255,.28);background:rgba(255,255,255,.10);color:#fff;font:inherit">
      </label>
      <label style="display:grid;gap:6px"><b>المحصول</b>
        <input id="f-crop" type="text" placeholder="مثال: طماطم" style="padding:12px;border-radius:12px;border:1px solid rgba(255,255,255,.28);background:rgba(255,255,255,.10);color:#fff;font:inherit">
      </label>
      <label style="display:grid;gap:6px"><b>المساحة</b>
        <input id="f-area" type="text" placeholder="مثال: ٥ أفدنة" style="padding:12px;border-radius:12px;border:1px solid rgba(255,255,255,.28);background:rgba(255,255,255,.10);color:#fff;font:inherit">
      </label>
      <label style="display:grid;gap:6px"><b>المحافظة</b>
        <input id="f-gov" type="text" placeholder="مثال: البحيرة" style="padding:12px;border-radius:12px;border:1px solid rgba(255,255,255,.28);background:rgba(255,255,255,.10);color:#fff;font:inherit">
      </label>
      <label style="display:grid;gap:6px"><b>نوع المشكلة</b>
        <select id="f-kind" style="padding:12px;border-radius:12px;border:1px solid rgba(255,255,255,.28);background:rgba(255,255,255,.10);color:#fff;font:inherit">
          <option>مش متأكد</option>
          <option>مرض</option>
          <option>حشرة أو أكاروس</option>
          <option>نقص عنصر</option>
          <option>برنامج رش</option>
          <option>مشكلة في الري أو التربة</option>
        </select>
      </label>
      <label style="display:grid;gap:6px"><b>وصف المشكلة</b>
        <textarea id="f-desc" rows="4" placeholder="الأعراض، من إمتى ظهرت، وطريقة الري" style="padding:12px;border-radius:12px;border:1px solid rgba(255,255,255,.28);background:rgba(255,255,255,.10);color:#fff;font:inherit"></textarea>
      </label>
      <button type="submit" class="cbtn" style="border:0;cursor:pointer;font:inherit">جهّز رسالة واتساب</button>
    </form>
    <p class="note">مفيش تسجيل ومفيش تخزين على السيرفر: الزرار بيجهّز رسالة واتساب فيها اللي كتبته، وتراجعها قبل ما تبعتها. الصور تبعتها في نفس المحادثة.</p>
  </div>

  <div class="def" style="margin-top:22px">
    <div>
      <h2>قبل ما تبعت</h2>
      <p>صورة قريبة وواضحة للعَرَض + اسم المحصول والمرحلة + طريقة الري = تشخيص أسرع وأدق. لو الحالة في مساحة كبيرة، اكتب المساحة والمنطقة.</p>
    </div>
    <div class="pcard" style="display:flex;flex-direction:column;justify-content:center;gap:8px">
      <b>بدائل التواصل</b>
      <span>واتساب · تليجرام · إيميل</span>
      <a class="cv" href="contact.html">صفحة التواصل</a>
    </div>
  </div>

  <script>
  (function(){
    var f=document.getElementById('cs'); if(!f) return;
    f.addEventListener('submit',function(e){
      e.preventDefault();
      var g=function(id){var el=document.getElementById(id);return el&&el.value?el.value.trim():'';};
      var lines=['طلب استشارة من موقع أجروتك'];
      if(g('f-name'))lines.push('الاسم: '+g('f-name'));
      if(g('f-crop'))lines.push('المحصول: '+g('f-crop'));
      if(g('f-area'))lines.push('المساحة: '+g('f-area'));
      if(g('f-gov'))lines.push('المحافظة: '+g('f-gov'));
      lines.push('نوع المشكلة: '+g('f-kind'));
      if(g('f-desc'))lines.push('الوصف: '+g('f-desc'));
      window.open('https://wa.me/201101871185?text='+encodeURIComponent(lines.join('\\n')),'_blank');
    });
  })();
  </script>
'''

io.open(os.path.join(ROOT, 'pest-control.html'), 'w', encoding='utf-8').write(
    page('مكافحة الآفات — خدمة تشخيص وبرامج مكافحة | أجرو تيك جروب',
         'خدمة مكافحة آفات مبنية على التشخيص: برنامج مكافحة بمستحضرات مسجّلة بمعدلاتها وفترات أمانها من توصيات لجنة المبيدات ٢٠٢٦.',
         'مكافحة الآفات', CRUMB, pc_body,
         img='products.webp', kick='تشخيص ثم برنامج',
         lead='برنامج مكافحة مبني على التشخيص، بمستحضرات مسجّلة بمعدلاتها وفترات أمانها من توصيات لجنة المبيدات ٢٠٢٦.'))
io.open(os.path.join(ROOT, 'consult.html'), 'w', encoding='utf-8').write(
    page('اطلب استشارة — أجرو تيك جروب',
         'نموذج طلب استشارة زراعية: المحصول والعَرَض والمساحة، وتجهيز رسالة واتساب بالتفاصيل.',
         'اطلب استشارة', CRUMB, consult_body,
         img='library.webp', kick='حالة واحدة… إجابة محددة',
         lead='اكتب المحصول والعَرَض والمساحة، والرسالة بتتجهّز على واتساب بكل التفاصيل.'))
print('written')
