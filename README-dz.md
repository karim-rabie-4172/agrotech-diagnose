# قسم «أمراض المحاصيل من المراجع» — اجرو تيك

صفحات جاهزة للنشر: لوحات أمراض مقصوصة من كتب مراجع عالمية، ومع كل لوحة المصدر ورقم الصفحة.

## اللي في الحزمة
```
diseases.html            صفحة ١ (٩٠ كارت)
diseases-2.html          صفحة ٢ (٩٠ كارت)
diseases-3.html          صفحة ٣ (٢٥ كارت)
dz.css / dz.js           ستايل وسكربت القسم (فلتر بالمحصول والنوع + بحث + تكبير)
data/dz.json             بيانات كل اللوحات (٢٢٥ لوحة / ٢٠٥ كارت)
images/dz/dz-001.webp…   الصور webp (عرض ١٤٠٠ بكسل كحد أقصى، ≤٢٥٠ كيلو للصورة)
scripts/build_dz.py      تحويل الصور وبناء data/dz.json
scripts/gen_pages.py     بناء الصفحات من data/dz.json
scripts/imgs*.py         سكربتات القص الأصلية من ملفات PDF
```

## النشر
1. انسخ `diseases.html` و`diseases-2.html` و`diseases-3.html` و`dz.css` و`dz.js` لجذر الموقع.
2. انسخ مجلد `images/dz/` كما هو (متغيرش أسماء الملفات — مربوطة في `data/dz.json`).
3. انسخ `data/dz.json` لمجلد `data/` (أرشيف + إعادة بناء لاحقًا).
4. ضيف الرابطين في `sitemap.xml`.

## اللينكات المطلوبة (نصوص جاهزة)
**الهيدر، جنب «مكتبة الصور»:**
```html
<a href="diseases.html">أمراض من المراجع</a>
```
**صفحة كل محصول (بلوك مفلتر على المحصول):**
```html
<section class="dz-block">
  <h2>أمراض المحصول من المراجع</h2>
  <p>لوحات مصورة من كتب المراجع لهذا المحصول.</p>
  <a class="dl" href="diseases.html">شوف اللوحات</a>
</section>
```
> عايز الفلتر ياخد المحصول من الرابط (`diseases.html?crop=القمح`)؟ ضيف السطر ده في أول `dz.js`:
> ```js
> const q=new URLSearchParams(location.search); if(q.get('crop')){document.getElementById('fc').value=q.get('crop'); apply();}
> ```
**من صفحة `deficiency.html`:**
```html
<a href="diseases.html">صور أمراض المحاصيل من المراجع</a>
```

## المصادر والحقوق
- Wheat: SDSU Extension 03-2000-2018 — Wheat Diseases Identification Pocket Guide
- Rice: ICAR-National Rice Research Institute — Diagnostic Guide for Rice Diseases
- Maize: CIMMYT — Maize Diseases: A Guide for Field Identification
- Potato: Ontario Ministry of Agriculture — Potato Field Guide (Publication 823)
- NMSU: New Mexico State University — Common Plant Diseases
- Purdue: Purdue Extension BP-164-W — Symptoms and Signs for Plant Problem Diagnosis
- CABI: PestSmart Diagnostic Field Guide (CC BY-NC)
- Kentucky: University of Kentucky ID-194 — Diagnosing Plant Problems
- Illinois: University of Illinois Extension — Managing Diseases

كل لوحة تحت مصدرها ورقم صفحتها. الحقوق لأصحابها، والاستخدام مرجعي تعليمي مع ذكر المصدر.

## إعادة البناء
```
python3 scripts/build_dz.py     # يحوّل الصور ويبني data/dz.json
python3 scripts/gen_pages.py    # يبني diseases*.html
```

إعداد وتجميع: م. كريم ربيع — مهندس مكافحة آفات · اجرو تيك جروب.
