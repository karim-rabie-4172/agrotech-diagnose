# -*- coding: utf-8 -*-
"""مولّد صفحات «أمراض المحصول» — عائلة واحدة تخدم الطماطم/البطاطس/القطن/الخيار…
كل البيانات من ملفات الريبو: data/amrad/<crop>.json (+ الاسم العلمي من data/crop-content.json).
مفيش أرقام أو أسماء من عندنا."""
import json, os, re, html

BASE = os.path.dirname(os.path.abspath(__file__))
def J(p): return json.load(open(os.path.join(BASE, p), encoding='utf-8'))

AR = '٠١٢٣٤٥٦٧٨٩'
def ar(n):
    return ''.join(AR[int(c)] if c.isdigit() else c for c in str(n))

def esc(s):
    return html.escape(s or '', quote=True)

def first_sentences(txt, maxlen=190):
    txt = re.sub(r'\s+', ' ', (txt or '').strip())
    out = ''
    for part in re.split(r'(?<=[.؟])\s+', txt):
        if not out:
            out = part
        elif len(out) + len(part) + 1 <= maxlen:
            out += ' ' + part
        else:
            break
    if len(out) > maxlen + 40:
        out = out[:maxlen].rsplit(' ', 1)[0] + '…'
    return out

def control_steps(item, n=3):
    txt = re.sub(r'\s+', ' ', item.get('control') or '')
    out = []
    for part in re.split(r'[.؛،]', txt):
        part = part.strip(' ،')
        if 18 <= len(part) <= 130:
            out.append(part)
        if len(out) >= n:
            break
    return out

def bullets(item, n=3):
    """ملخص العلاج: من المواد الفعالة المسجّلة، ولو مفيش مستحضر → من خطوات المكافحة."""
    note = item.get('note') or ''
    acts = item.get('actives') or []
    out = []
    if acts and 'مفيش مستحضر مسجّل' not in note:
        for a in acts[:n]:
            name = (a.get('actives') or '').split('—')[0].strip()
            rate = (a.get('rate') or '').split('—')[0].strip()
            if not name:
                continue
            out.append(name + ((' — ' + rate) if rate else ''))
    if not out:
        out = control_steps(item, n)
    if not out and acts:
        out = [(a.get('actives') or '').strip() for a in acts[:n] if a.get('actives')]
    return out[:n]

SEV = {  # من الريفنس نفسه (بادجات الخطورة على الكروت)
    'شديد': 5, 'عالي': 4, 'متوسط': 3, 'منخفض': 2,
}

CARDS = {
 'potato': [
  (9,  'شديد',  'Phytophthora infestans', 'فطري'),
  (8,  'متوسط', 'Alternaria solani', 'فطري'),
  (7,  'متوسط', 'Rhizoctonia solani', 'فطري'),
  (13, 'شديد',  'Pectobacterium atrosepticum', 'بكتيري'),
  (11, 'شديد',  'Verticillium dahliae / Fusarium spp.', 'فطري'),
  (1,  'متوسط', 'Streptomyces scabiei', 'بكتيري'),
 ],
 'tomato': [
  # idx في data/amrad/tomato.json , الخطورة من الريفنس , الاسم العلمي من الريبو
  (8,  'شديد',  'Phytophthora infestans', 'فطري'),
  (7,  'شديد',  'Alternaria solani', 'فطري'),
  (26, 'شديد',  'Tomato yellow leaf curl virus (TYLCV)', 'فيروسي'),
  (15, 'عالي',  'Fusarium oxysporum f. sp. lycopersici', 'فطري'),
  (21, 'شديد',  'Ralstonia solanacearum', 'بكتيري'),
  (11, 'متوسط', 'Septoria lycopersici', 'فطري'),
  (24, 'متوسط', 'Xanthomonas euvesicatoria', 'بكتيري'),
  (32, 'عالي',  'ToMV / TMV / PMMoV', 'فيروسي'),
 ],
 'wheat': [
  (9,  'شديد',  'Puccinia triticina', 'مرض ورقي', 'images/disease-crops/wheat-brown-rust.webp'),
  (4,  'متوسط', 'Zymoseptoria tritici', 'مرض ورقي', 'images/disease-crops/wheat-septoria-blotch.webp'),
  (2,  'متوسط', 'Blumeria graminis f. sp. tritici', 'مرض ورقي'),
  (12, 'شديد',  'Fusarium graminearum', 'مرض سنبلة'),
  (15, 'شديد',  'Tilletia caries / T. foetida', 'مرض سنبلة', 'images/amrad/amrad-wheat-b1-w16-common-bunt-1.webp'),
  (24, 'متوسط', 'Pyrenophora tritici-repentis', 'مرض ورقي', 'images/amrad/amrad-wheat-b2-w25-tan-spot-2.webp'),
 ],
 'citrus': [
  (8,  'شديد',  'Xanthomonas citri subsp. citri', 'بكتيري'),
  (4,  'شديد',  'Phytophthora citrophthora', 'فطري'),
  (21, 'متوسط', 'Phyllocnistis citrella', 'حشرة'),
  (6,  'منخفض', 'Capnodium spp.', 'فطري'),
  (1,  'متوسط', 'Colletotrichum gloeosporioides', 'فطري'),
  (11, 'شديد',  'Candidatus Liberibacter asiaticus', 'بكتيري'),
 ],
 'mango': [
  (6,  'شديد',  'Colletotrichum gloeosporioides', 'فطري'),
  (1,  'متوسط', 'Oidium erysiphoides', 'فطري'),
  (2,  'عالي',  'Fusarium mangiferae', 'فطري'),
  (7,  'شديد',  'Lasiodiplodia theobromae', 'بعد الحصاد'),
 ],
 'grape': [
  (4,  'شديد',  'Plasmopara viticola', 'فطري'),
  (3,  'متوسط', 'Erysiphe necator', 'فطري'),
  (1,  'شديد',  'Botrytis cinerea', 'فطري'),
  (2,  'متوسط', 'Elsinoë ampelina', 'فطري'),
  (5,  'شديد',  'Phyllosticta ampelicida (Guignardia bidwellii)', 'فطري'),
  (10, 'شديد',  'Lobesia botrana', 'حشرة'),
 ],
 'cucumber': [
  (3,  'شديد',  'Pseudoperonospora cubensis', 'فطري'),
  (2,  'متوسط', 'Erysiphe cichoracearum', 'فطري'),
  (13, 'شديد',  'Colletotrichum orbiculare', 'فطري'),
  (5,  'شديد',  'Fusarium oxysporum f. sp. cucumerinum', 'فطري'),
  (21, 'عالي',  'Cucumber mosaic virus (CMV)', 'فيروسي'),
  (19, 'عالي',  'Erwinia tracheiphila', 'بكتيري'),
 ],
}

CROPS = {
 'potato': dict(
   cols=3,
   out='potato-diseases.html', data='data/amrad/potato.json', hero='images/heroes/leaf-potato.jpg',
   hero_credit='صورة الخلفية: Potato leaves — Namskar — CC BY 3.0 (Wikimedia Commons)',
   title='أمراض البطاطس',
   badge='مكتبة أمراض النبات · محاصيل حقلية',
   lead='اتعرّف على أشهر أمراض البطاطس: الأعراض، المسبب، وخطوات المكافحة المتكاملة لحماية الدرنات والمحصول.',
   crumb=[('index.html','الرئيسية'),('amrad.html','مكتبة أمراض النبات'),('crops.html','المحاصيل'),(None,'أمراض البطاطس')],
   crop_card=dict(crop_icon='images/heroes/leaf-potato.jpg', crop_name='البطاطس', crop_name_latin='Solanum tuberosum',
                  crop_family='الباذنجانية', crop_family_latin='Solanaceae'),
   stats=[('٣٤','مدخل مرض وآفة في مكتبة البطاطس','M9 12l2 2 4-4'),
          ('٦','أمراض رئيسية موثّقة هنا','M12 3l7 3v6c0 4-3 7-7 9-4-2-7-5-7-9V6z'),
          ('٢٠٢٦','توصيات لجنة المبيدات','M4 20V10M10 20V4M16 20v-7M22 20H2')],
   total_label='مدخل في مكتبة البطاطس',
   full_index=('crop-potato.html','الفهرس الكامل لأمراض البطاطس — كل المداخل بالصور والمواد الفعالة'),
   cat_order=[('all','كل الأمراض'),('fungal','فطري'),('bacterial','بكتيري'),('viral','فيروسي')],
   notes='كل كارت مبني على بيانات موثّقة في الموقع: الأعراض والمكافحة من المراجع، والمواد الفعالة والجرعات من توصيات لجنة المبيدات ٢٠٢٦.',
 ),
 'tomato': dict(
   cols=4,
   out='tomato-diseases.html', data='data/amrad/tomato.json', hero='images/heroes/leaf-tomato.jpg',
   hero_credit='صورة الخلفية: Tomato Plant Leaves 02 — Sabina Bajracharya — CC BY-SA 4.0 (Wikimedia Commons)',
   title='أمراض الطماطم',
   badge='مكتبة أمراض النبات · الخضروات',
   lead='اتعرّف على أشهر أمراض الطماطم في الحقل والصوبة: الأعراض، المسبب، وخطوات المكافحة المتكاملة اللي بتحمي المحصول وتزوّد الإنتاجية.',
   crumb=[('index.html','الرئيسية'),('amrad.html','مكتبة أمراض النبات'),('crops.html','الخضروات'),(None,'أمراض الطماطم')],
   crop_card=dict(crop_icon='images/heroes/tomato.jpg', crop_name='الطماطم', crop_name_latin='Solanum lycopersicum',
                  crop_family='الباذنجانية', crop_family_latin='Solanaceae'),
   stats=[('٣٦','مرض مسجّل بالصور والأعراض','M9 12l2 2 4-4'),
          ('١١','آفة حشرية وأكاروس','M12 3l7 3v6c0 4-3 7-7 9-4-2-7-5-7-9V6z'),
          ('٢٠٢٦','توصيات لجنة المبيدات','M4 20V10M10 20V4M16 20v-7M22 20H2')],
   total_label='مدخل في مكتبة الطماطم',
   full_index=('crop-tomato.html','الفهرس الكامل لأمراض الطماطم — كل المداخل بالصور والمواد الفعالة'),
   cat_order=[('all','كل الأمراض'),('fungal','فطري'),('bacterial','بكتيري'),('viral','فيروسي')],
   notes='كل كارت مبني على بيانات موثّقة في الموقع: الأعراض والمكافحة من كتب المراجع (Mississippi State University Extension — Common Diseases of Tomatoes P3175، وPurdue University)، والمواد الفعالة والجرعات من توصيات لجنة المبيدات ٢٠٢٦.',
 ),
 'wheat': dict(
   cols=3,
   out='wheat-diseases.html', data='data/amrad/wheat.json', hero='images/heroes/leaf-wheat.jpg',
   hero_credit='صورة الخلفية: Wheat field — من أرشيف الموقع',
   title='أمراض القمح',
   badge='مكتبة أمراض النبات · محاصيل حقلية',
   lead='اتعرّف على أشهر أمراض القمح: الأعراض، المسبب، وخطوات المكافحة المتكاملة من الزراعة لحد امتلاء الحبوب.',
   crumb=[('index.html','الرئيسية'),('amrad.html','مكتبة أمراض النبات'),('crops.html','محاصيل حقلية'),(None,'أمراض القمح')],
   crop_card=dict(crop_icon='images/heroes/wheat.jpg', crop_name='القمح', crop_name_latin='Triticum aestivum',
                  crop_family='النجيلية', crop_family_latin='Poaceae'),
   stats=[('٥٣','مدخل مرض وآفة في مكتبة القمح','M9 12l2 2 4-4'),
          ('٦','أمراض رئيسية موثّقة هنا','M12 3l7 3v6c0 4-3 7-7 9-4-2-7-5-7-9V6z'),
          ('٢٠٢٦','توصيات لجنة المبيدات','M4 20V10M10 20V4M16 20v-7M22 20H2')],
   total_label='مدخل في مكتبة القمح',
   full_index=('crop-wheat.html','الفهرس الكامل لأمراض القمح — كل المداخل بالصور والمواد الفعالة'),
   cat_order=[('all','كل الأمراض'),('leaf','أمراض ورقية'),('head','أمراض السنابل')],
   notes='كل كارت مبني على بيانات موثّقة في الموقع: الأعراض والمكافحة من المراجع، والمواد الفعالة والجرعات من توصيات لجنة المبيدات ٢٠٢٦.',
 ),
 'citrus': dict(
   cols=3,
   out='citrus-diseases.html', data='data/amrad/citrus.json', hero='images/heroes/leaf-citrus.jpg',
   hero_credit='صورة الخلفية: Contre-jour image of sweet orange tree leaves — Jules Verne Times Two — CC BY-SA 4.0 (Wikimedia Commons)',
   title='أمراض الموالح',
   badge='مكتبة أمراض النبات · الفاكهة',
   lead='اتعرّف على أهم أمراض الموالح وآفاتها: الأعراض، المسبب، وخطوات المكافحة المتكاملة اللي بتحمي الشجرة والثمار.',
   crumb=[('index.html','الرئيسية'),('amrad.html','مكتبة أمراض النبات'),('crops.html','الفاكهة'),(None,'أمراض الموالح')],
   crop_card=dict(crop_icon='images/heroes/citrus.jpg', crop_name='الموالح', crop_name_latin='Citrus spp.',
                  crop_family='السذبية', crop_family_latin='Rutaceae'),
   stats=[('٣٤','مدخل مرض وآفة في مكتبة الموالح','M9 12l2 2 4-4'),
          ('٦','أمراض رئيسية موثّقة هنا','M12 3l7 3v6c0 4-3 7-7 9-4-2-7-5-7-9V6z'),
          ('٢٠٢٦','توصيات لجنة المبيدات','M4 20V10M10 20V4M16 20v-7M22 20H2')],
   total_label='مدخل في مكتبة الموالح',
   full_index=('crop-citrus.html','الفهرس الكامل لأمراض الموالح — كل المداخل بالصور والمواد الفعالة'),
   cat_order=[('all','كل الأمراض'),('fungal','فطري'),('bacterial','بكتيري'),('pest','آفات حشرية')],
   notes='كل كارت مبني على بيانات موثّقة في الموقع: الأعراض والمكافحة من المراجع، والمواد الفعالة والجرعات من توصيات لجنة المبيدات ٢٠٢٦.',
 ),
 'mango': dict(
   cols=4,
   out='mango-diseases.html', data='data/amrad/mango.json', hero='images/heroes/leaf-mango.jpg',
   hero_credit='صورة الخلفية: Lush Mango Foliage — Mohammad Anees Qamar — CC BY 4.0 (Wikimedia Commons)',
   title='أمراض المانجو',
   badge='مكتبة أمراض النبات · الفاكهة',
   lead='اتعرّف على أهم أمراض المانجو في البستان وما بعد الحصاد: الأعراض، المسبب، وخطوات المكافحة المتكاملة اللي بتحمي الشجرة والثمار.',
   crumb=[('index.html','الرئيسية'),('amrad.html','مكتبة أمراض النبات'),('crops.html','الفاكهة'),(None,'أمراض المانجو')],
   crop_card=dict(crop_icon='images/heroes/mango.jpg', crop_name='المانجو', crop_name_latin='Mangifera indica',
                  crop_family='البطمية', crop_family_latin='Anacardiaceae'),
   stats=[('٢٩','مدخل مرض وآفة في مكتبة المانجو','M9 12l2 2 4-4'),
          ('٤','أمراض رئيسية موثّقة هنا','M12 3l7 3v6c0 4-3 7-7 9-4-2-7-5-7-9V6z'),
          ('٢٠٢٦','توصيات لجنة المبيدات','M4 20V10M10 20V4M16 20v-7M22 20H2')],
   total_label='مدخل في مكتبة المانجو',
   full_index=('crop-mango.html','الفهرس الكامل لأمراض المانجو — كل المداخل بالصور والمواد الفعالة'),
   cat_order=[('all','كل الأمراض'),('fungal','فطري'),('post','بعد الحصاد')],
   notes='كل كارت مبني على بيانات موثّقة في الموقع: الأعراض والمكافحة من المراجع، والمواد الفعالة والجرعات من توصيات لجنة المبيدات ٢٠٢٦.',
 ),
 'grape': dict(
   cols=3,
   out='grape-diseases.html', data='data/amrad/grape.json', hero='images/heroes/grape.jpg',
   hero_credit='صورة الخلفية: كرمة عنب — من أرشيف الموقع',
   title='أمراض العنب',
   badge='مكتبة أمراض النبات · الفاكهة',
   lead='اتعرّف على أهم أمراض العنب وآفاته: الأعراض، المسبب، وخطوات المكافحة المتكاملة اللي بتحمي الكرمة والثمار.',
   crumb=[('index.html','الرئيسية'),('amrad.html','مكتبة أمراض النبات'),('crops.html','الفاكهة'),(None,'أمراض العنب')],
   crop_card=dict(crop_icon='images/heroes/grape.jpg', crop_name='العنب', crop_name_latin='Vitis vinifera',
                  crop_family='الكرمية', crop_family_latin='Vitaceae'),
   stats=[('٢٧','مدخل مرض وآفة في مكتبة العنب','M9 12l2 2 4-4'),
          ('٦','أمراض رئيسية موثّقة هنا','M12 3l7 3v6c0 4-3 7-7 9-4-2-7-5-7-9V6z'),
          ('٢٠٢٦','توصيات لجنة المبيدات','M4 20V10M10 20V4M16 20v-7M22 20H2')],
   total_label='مدخل في مكتبة العنب',
   full_index=('crop-grape.html','الفهرس الكامل لأمراض العنب — كل المداخل بالصور والمواد الفعالة'),
   cat_order=[('all','كل الأمراض'),('fungal','فطري'),('pest','آفات حشرية')],
   notes='كل كارت مبني على بيانات موثّقة في الموقع: الأعراض والمكافحة من المراجع، والمواد الفعالة والجرعات من توصيات لجنة المبيدات ٢٠٢٦.',
 ),
 'cucumber': dict(
   cols=3,
   out='cucumber-diseases.html', data='data/amrad/cucumber.json', hero='images/heroes/cucumber.jpg',
   hero_credit='صورة الخلفية: نبات الخيار — من أرشيف الموقع',
   title='أمراض الخيار',
   badge='مكتبة أمراض النبات · الخضر',
   lead='اتعرّف على أهم أمراض الخيار في الحقل والصوب: الأعراض، المسبب، وخطوات المكافحة المتكاملة اللي بتحمي النبات والثمار.',
   crumb=[('index.html','الرئيسية'),('amrad.html','مكتبة أمراض النبات'),('crops.html','الخضر'),(None,'أمراض الخيار')],
   crop_card=dict(crop_icon='images/heroes/cucumber.jpg', crop_name='الخيار', crop_name_latin='Cucumis sativus',
                  crop_family='القرعية', crop_family_latin='Cucurbitaceae'),
   stats=[('٤٢','مدخل مرض وآفة في مكتبة الخيار','M9 12l2 2 4-4'),
          ('٦','أمراض رئيسية موثّقة هنا','M12 3l7 3v6c0 4-3 7-7 9-4-2-7-5-7-9V6z'),
          ('٢٠٢٦','توصيات لجنة المبيدات','M4 20V10M10 20V4M16 20v-7M22 20H2')],
   total_label='مدخل في مكتبة الخيار',
   full_index=('crop-cucumber.html','الفهرس الكامل لأمراض الخيار — كل المداخل بالصور والمواد الفعالة'),
   cat_order=[('all','كل الأمراض'),('fungal','فطري'),('bacterial','بكتيري'),('viral','فيروسي')],
   notes='كل كارت مبني على بيانات موثّقة في الموقع: الأعراض والمكافحة من المراجع، والمواد الفعالة والجرعات من توصيات لجنة المبيدات ٢٠٢٦.',
 ),
}

def build(slug):
    C = CROPS[slug]
    data = J(C['data'])
    cards = []
    for row in CARDS[slug]:
        idx, sev, sci, cat = row[0], row[1], row[2], row[3]
        it = data[idx]
        img = row[4] if len(row) > 4 else (it.get('images') or [''])[0]
        cards.append(dict(it=it, sev=sev, sci=sci, cat=cat, img=img))

    # تبويبات: كل التصنيفات اللي موجودة فعلًا في الكروت
    present = {c['cat'] for c in cards}
    catmap = {'فطري':'fungal','بكتيري':'bacterial','فيروسي':'viral','بعد الحصاد':'post','فسيولوجي':'physio','حشرة':'pest','أكاروس':'pest','مرض ورقي':'leaf','مرض سنبلة':'head'}
    tabs = [('all','كل الأمراض')] + [(k,v) for k,v in C['cat_order'][1:] if k in {catmap[p] for p in present}]
    total_all = len(data)

    def card_html(c):
        it = c['it']; dots = SEV[c['sev']]
        meter = ''.join('<i class="on"></i>' if i < dots else '<i></i>' for i in range(5))
        sevcls = {'شديد':'s3','عالي':'s2','متوسط':'s1','منخفض':'s0'}[c['sev']]
        bl = bullets(it)
        li = ''.join('<li>%s</li>' % esc(b) for b in bl) if bl else '<li>راجع خطوات المكافحة في الدليل الكامل</li>'
        warn = '<div class="cd-warn">مفيش مستحضر بيشفي النبات المصاب — الوقاية هي المكافحة.</div>' if 'مفيش مستحضر مسجّل' in (it.get('note') or '') else ''
        txt = (it['name'] + ' ' + (it.get('symptoms') or '') + ' ' + (it.get('en') or '')).lower()
        # الأسماء العلمية اللاتينية جوه العنوان تفضل متصلة ومقروءة من الشمال لليمين
        name_html = re.sub(r'([A-Za-z][A-Za-z0-9 .\-×/]*)', lambda m: '<span class="lat" dir="ltr">' + m.group(1).strip() + '</span>', esc(it['name']))
        return f'''<article class="cd-card" data-cat="{catmap[c['cat']]}" data-txt="{esc(txt)}">
  <div class="cd-media"><img src="{esc(c['img'])}" alt="{esc(it['name'])}" loading="lazy"><span class="cd-cat">{esc(c['cat'])}</span><span class="cd-sev {sevcls}">خطورة {esc(c['sev'])}</span></div>
  <div class="cd-bd">
    <h3>{name_html}</h3>
    <i class="cd-sci">{esc(c['sci'])}</i>
    <p>{esc(first_sentences(it.get('symptoms')))}</p>
    <div class="cd-tx"><b><svg viewBox="0 0 24 24" width="13" height="13" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3l7 3v6c0 4-3 7-7 9-4-2-7-5-7-9V6z"/><path d="M9 12l2 2 4-4"/></svg> ملخص العلاج</b><ul>{li}</ul>{warn}</div>
  </div>
  <div class="cd-ft">
    <a href="{C['full_index'][0]}">الدليل الكامل <svg viewBox="0 0 24 24" width="13" height="13" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="M19 12H5M11 6l-6 6 6 6"/></svg></a>
    <span class="cd-path">{esc(c['cat'])}<span class="cd-meter">{meter}</span><b class="{sevcls}">{esc(c['sev'])}</b></span>
  </div>
</article>'''

    grid = '\n'.join(card_html(c) for c in cards)
    tabhtml = ''.join(
        f'<button class="cd-tab{" on" if k=="all" else ""}" data-f="{k}">{esc(v)}<svg viewBox="0 0 24 24" width="12" height="12" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round"><path d="M6 9l6 6 6-6"/></svg></button>'
        for k, v in tabs)

    stats = ''.join(
        f'<div class="cd-stat"><svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="{ic}"/></svg><div><b>{n}</b><span>{esc(lbl)}</span></div></div>'
        for n, lbl, ic in C['stats'])

    crumb = ''.join(
        (f'<a href="{u}">{esc(t)}</a>' if u else f'<span class="cur">{esc(t)}</span>') + ('<span class="sp">‹</span>' if i < len(C['crumb']) - 1 else '')
        for i, (u, t) in enumerate(C['crumb']))

    srcs = []
    for c in cards:
        s = (c['it'].get('img_src') or '').strip()
        if s and s not in srcs:
            srcs.append(s)
    credits = ' · '.join(esc(s.replace('المصدر: ', '').replace('صورة من ', '')) for s in srcs)

    cc = C['crop_card']; cn, csci, cfa, cfl, ci = cc['crop_name'], cc['crop_name_latin'], cc['crop_family'], cc['crop_family_latin'], cc['crop_icon']
    page = f'''<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(C['title'])} | اجرو تيك جروب</title>
<meta name="description" content="{esc(C['title'])}: الأعراض والمسبب وخطوات المكافحة المتكاملة، والمواد الفعالة المسجّلة في توصيات لجنة المبيدات ٢٠٢٦.">
<meta name="theme-color" content="#085715">
<link rel="stylesheet" href="fonts/cairo.css?v=567">
<link rel="stylesheet" href="fonts/serif.css?v=1">
<link rel="stylesheet" href="shop.css?v=3">
<link rel="stylesheet" href="home-v2.css?v=6">
<link rel="stylesheet" href="crop-diseases.css?v=5">
<link rel="stylesheet" href="shell.css?v=1">
</head>
<body class="sr">

<div class="shell-top">
<div class="bar">
  <div class="wrap">
    <div class="r">🌿 دليل ٢٠٢٦: ٢٤١٤ مستحضر مسجّل — كل البيانات من توصيات لجنة المبيدات</div>
    <div class="l">
      <a href="when.html">إمتى ترش؟</a>
      <a href="actives.html">دليل المستحضرات</a>
      <a href="https://wa.me/201101871185" rel="noopener">اسأل مهندس</a>
    </div>
  </div>
</div>

<header class="hd">
  <div class="wrap">
    <a class="hd-brand" href="index.html">
      <img src="images/brand/logo-2026-group.jpg" alt="اجرو تيك جروب">
      <span><b>اجرو تيك جروب</b><i>AGROTECH GROUP</i></span>
    </a>
    <nav class="hd-nav">
      <a href="index.html">الرئيسية</a>
      <a href="crops.html">المحاصيل</a>
      <a class="on" href="amrad.html">الأمراض</a>
      <a href="deficiency.html">نقص العناصر</a>
      <a href="actives.html">المستحضرات</a>
      <a href="weeds.html">الحشائش<span class="hot">جديد</span></a>
      <a href="articles.html">المكتبة</a>
      <a href="about.html">عن أجروتك</a>
    </nav>
    <form class="hd-search" action="search.html" role="search">
      <input id="q" name="q" type="search" placeholder="دوّر في أجروتك…" aria-label="بحث في الموقع">
      <button type="submit" aria-label="بحث"><svg viewBox="0 0 24 24" width="17" height="17" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"><circle cx="11" cy="11" r="7"/><path d="M20 20l-3.6-3.6"/></svg></button>
    </form>
    <a class="hd-ic" href="camera.html" aria-label="تشخيص من صورة" title="تشخيص من صورة">
      <svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round"><path d="M3 8h3l2-2h8l2 2h3v11H3z"/><circle cx="12" cy="13" r="3.2"/></svg>
    </a>
    <a class="hd-cta" href="crops.html">اتصفح المحاصيل
      <svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"><path d="M15 6l-6 6 6 6"/></svg>
    </a>
  </div>
</header>
</div>

<main>
<section class="cd-hero" style="--hero-bg:url({esc(C['hero'])})">
  <div class="cd-wrap">
    <nav class="cd-crumb">{crumb}</nav>
    <div class="cd-hero-in">
      <div class="cd-hero-txt">
        <span class="cd-badge"><svg viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 21V11"/><path d="M12 13C9 13 6.5 11 6.5 7.5 10 7.5 12 9.5 12 13zM12 13c3 0 5.5-2 5.5-5.5C14 7.5 12 9.5 12 13z"/></svg> {esc(C['badge'])}</span>
        <h1 class="cd-h1">{esc(C['title'].split()[0])} <em>{esc(C['title'].split(' ',1)[1])}</em></h1>
        <p class="cd-lead">{esc(C['lead'])}</p>
        <div class="cd-stats">{stats}</div>
      </div>
      <div class="cd-cropcard">
        <span class="ic"><img src="{esc(ci)}" alt="{esc(cn)}" loading="lazy"></span>
        <b>{esc(cn)}</b>
        <i class="lat">{esc(csci)}</i>
        <span class="fam">العائلة: {esc(cfa)} <i class="lat">{esc(cfl)}</i></span>
        <a href="{C['full_index'][0]}">الدليل الكامل ←</a>
      </div>
    </div>
  </div>
</section>

<section class="cd-sec">
  <div class="cd-wrap">
    <div class="cd-bar">
      <div class="cd-tabs" role="tablist">{tabhtml}</div>
      <div class="cd-tools">
        <div class="cd-search"><svg viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"><circle cx="11" cy="11" r="7"/><path d="M20 20l-3.6-3.6"/></svg><input id="cdq" type="search" placeholder="دوّر باسم المرض أو العرض…" aria-label="بحث في الأمراض"></div>
        <div class="cd-count" id="cdcount">عرض <b>{ar(len(cards))}</b> من {ar(total_all)} {esc(C['total_label'])}</div>
      </div>
    </div>

    <div class="cd-grid{' c4' if C.get('cols')==4 else ''}" id="cdgrid">
{grid}
    </div>
    <p class="cd-empty" id="cdempty" hidden>مفيش نتيجة مطابقة. جرّب كلمة تانية أو اختار «كل الأمراض».</p>

    <a class="cd-more" href="{C['full_index'][0]}">
      <span class="ic"><svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 6h16M4 12h16M4 18h10"/></svg></span>
      <span><b>{esc(C['full_index'][1])}</b><small>الأعراض وخطوات المكافحة والمواد الفعالة بالجرعة وفترة الأمان لكل مرض.</small></span>
      <svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="M19 12H5M11 6l-6 6 6 6"/></svg>
    </a>

    <div class="cd-help">
      <div class="cd-help-txt">
        <b>مش متأكد من اللي بيأثر على محصولك؟</b>
        <span>ارفع صورة واضحة للإصابة، وهنراجعها معاك ونقولك السبب والخطوة الجاية.</span>
        <div class="cd-points">
          <span><svg viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M3 8h3l2-2h8l2 2h3v11H3z"/><circle cx="12" cy="13" r="3.2"/></svg> تشخيص بالصور</span>
          <span><svg viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3l7 3v6c0 4-3 7-7 9-4-2-7-5-7-9V6z"/><path d="M9 12l2 2 4-4"/></svg> مشورة موثوقة</span>
          <span><svg viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M20 12a8 8 0 1 1-2.3-5.6"/><path d="M20 4v5h-5"/></svg> إدارة متكاملة</span>
          <span><svg viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 20V10M10 20V4M16 20v-7M22 20H2"/></svg> متابعة الحقل</span>
        </div>
      </div>
      <div class="cd-help-act">
        <a class="cd-btn" href="camera.html">ارفع صورة وشخّص ←</a>
        <a class="cd-btn gh" href="https://wa.me/201101871185">كلّم مهندس زراعي ←</a>
      </div>
    </div>

    <p class="cd-note">{esc(C['notes'])}</p>
    <p class="cd-credits"><b>مصادر الصور:</b> {credits} · {esc(C.get("hero_credit",""))}</p>
  </div>
</section>
</main>

<footer class="v2-ft">
  <div class="v2-wrap">
    <div class="v2-ft-grid">
      <div>
        <div class="brandline">
          <img src="images/brand/logo-2026-group.jpg" alt="اجرو تيك جروب">
          <div><b>اجرو تيك جروب</b><i>AGROTECH GROUP</i></div>
        </div>
        <p class="slogan">نمكّن المزارعين بمعرفة علمية لمحاصيل أصح وزراعة مستدامة.</p>
      </div>
      <div><h3>روابط سريعة</h3><a href="index.html">الرئيسية</a><a href="amrad.html">أمراض النبات</a><a href="enemies.html">مكافحة الآفات</a><a href="crops.html">دليل المحاصيل</a><a href="articles.html">مقالات</a></div>
      <div><h3>أقسام الموقع</h3><a href="formulations.html">مستحضرات المبيدات</a><a href="irac.html">إدارة المقاومة IRAC</a><a href="https://wa.me/201101871185">اسأل خبير</a><a href="about.html">من نحن</a><a href="https://wa.me/201101871185">تواصل</a></div>
      <div>
        <h3>خليك على اطلاع</h3>
        <p class="nl-p">أحدث المقالات ونصائح الحقل على بريدك.</p>
        <a class="nl-link" href="https://wa.me/201101871185" rel="noopener">اشترك على واتساب ←</a>
      </div>
    </div>
    <div class="bottom">
      <span>© ٢٠٢٦ اجرو تيك جروب — جميع الحقوق محفوظة.</span>
      <div class="tags"><span>احمِ المحاصيل</span><span>انشر المعرفة</span><span>غذّي المستقبل</span></div>
    </div>
  </div>
</footer>

<script src="shell.js?v=1"></script>

<a class="wa" href="https://wa.me/201101871185" rel="noopener" aria-label="واتساب">
  <svg viewBox="0 0 24 24" width="22" height="22" fill="currentColor"><path d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2m0 18a8 8 0 0 1-4.1-1.1l-.3-.2-3 .8.8-2.9-.2-.3A8 8 0 1 1 12 20"/></svg>
</a>

<script>
(function(){{
  var tabs=[].slice.call(document.querySelectorAll('.cd-tab')),
      q=document.getElementById('cdq'),
      grid=document.getElementById('cdgrid'),
      cards=[].slice.call(grid.querySelectorAll('.cd-card')),
      cnt=document.getElementById('cdcount'),
      empty=document.getElementById('cdempty'),
      total={total_all}, cat='all';
  function upd(){{
    var term=(q.value||'').trim().toLowerCase(), n=0;
    cards.forEach(function(c){{
      var okCat = cat==='all' || c.getAttribute('data-cat')===cat;
      var okTxt = !term || c.getAttribute('data-txt').indexOf(term)>-1;
      var show = okCat && okTxt;
      c.hidden = !show; if(show) n++;
    }});
    cnt.innerHTML = 'عرض <b>' + (n<10?'٠'+n:String(n).replace(/\\d/g,function(d){{return '٠١٢٣٤٥٦٧٨٩'[d]}})) + '</b> من {ar(total_all)} {C['total_label']}';
    empty.hidden = n>0;
  }}
  tabs.forEach(function(t){{ t.addEventListener('click',function(){{
    tabs.forEach(function(x){{x.classList.remove('on')}}); t.classList.add('on'); cat=t.getAttribute('data-f'); upd();
  }})}});
  q.addEventListener('input',upd);
}})();
</script>
</body>
</html>
'''
    p = os.path.join(BASE, C['out'])
    open(p, 'w', encoding='utf-8').write(page)
    print('wrote', C['out'], len(page), 'bytes;', len(cards), 'cards;', total_all, 'total')

if __name__ == '__main__':
    for slug in CROPS:
        build(slug)
