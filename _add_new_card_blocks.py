# -*- coding: utf-8 -*-
"""إدخال كروت جديدة (في data/amrad.json) كبلوكات fg-card جوه amrad.html في قسم محصولها."""
import io, json, os, re

ROOT = os.path.dirname(os.path.abspath(__file__))
NAMES = ['نقص النيتروجين في البطاطس', 'نقص الفوسفور في البطاطس', 'نقص البوتاسيوم في البطاطس', 'نقص الماغنسيوم في البطاطس', 'نقص الكالسيوم في البطاطس', 'نقص الحديد في البطاطس', 'نقص الزنك في البطاطس', 'نقص البورون في البطاطس', 'نقص المنجنيز في البطاطس', 'نقص الكبريت في البطاطس', 'نقص النيتروجين في الطماطم', 'نقص الفوسفور في الطماطم', 'نقص البوتاسيوم في الطماطم', 'نقص الماغنسيوم في الطماطم', 'نقص الكالسيوم في الطماطم', 'نقص الحديد في الطماطم', 'نقص الزنك في الطماطم', 'نقص البورون في الطماطم', 'نقص المنجنيز في الطماطم', 'نقص الكبريت في الطماطم', 'التان سبوت (Pyrenophora tritici-repentis)', 'الأرگوت (Claviceps purpurea)',
         'اللفحة الورقية (تيرسيكم) في الذرة', 'التاج المجنون في الذرة',
         'عفن الساق البكتيري في الذرة',
         'الذبول الفيوزاريومي في فول الصويا', 'موزاييك فول الصويا (فيروس)',
         'التبقع الهدفى في القطن (تارجت سبوت)', 'تبقع الأوراق (ميروثيسيوم) في القطن', 'صدأ القطن', 'البياض الرمادي (جراي ميلديو) في القطن', 'بقعة اللوز البكتيرية في بطيخ اللب (فروت بلوتش)', 'التبقع البكتيري للأوراق في بطيخ اللب', 'الذبول البكتيري في بطيخ اللب', 'الاصفرار والتقزم الفيروسي في بطيخ اللب (CYSDV)',
         'تعفن الجذور في الكركديه', 'تعفن واسمرار الساق في الكركديه', 'ذبول وتجعد الأوراق في الكركديه', 'تعفن الجذور في بنجر السكر', 'تبقع الأوراق الألترناري في الفول', 'تبقع الأوراق السيركوسبوري في الفول',
         'عفن الجذور الفيوزاريومي في فول الصويا', 'عفن الجذور البيثيومي في فول الصويا', 'عفن الجذور الرايزوكتوني في فول الصويا', 'نيماتودا كيس فول الصويا', 'متلازمة الموت المفاجئ في فول الصويا (SDS)', 'تعفن الساق البني في فول الصويا', 'تقرح الساق في فول الصويا', 'العفن الأبيض في فول الصويا (سكليروتينيا)', 'اللفحة البكتيرية في فول الصويا', 'فيروس تبرقش القرون في فول الصويا', 'تبقع الأوراق الفيلوستيكتي في فول الصويا', 'البياض الدقيقي في فول الصويا', 'التبقع البني السبتوري في فول الصويا',
         'عفن الجذور في الأرز', 'التبقع البني الضيق في الأرز', 'تفحم الأوراق في الأرز', 'ستاكبرن (تبقع الألترناريا) في الأرز', 'التبقع الشبكي السيركوسبوري في الأرز', 'لفحة العقدة في الأرز', 'تبقع الغمد في الأرز', 'التبقع الغمدي المتجمع في الأرز', 'البياض الزغبي في الأرز', 'عفن التاج في الأرز', 'عفن العقل (مرض الأناناس) في قصب السكر', 'التبقع الطحلبي في الجوافة', 'التبقع البكتيري (Bacterial spot) في الطماطم', 'التبقع البكتيري في الفول السوداني', 'لفحة الأوراق الألترنارية في الفول السوداني', 'لفحة الأوراق الميروثيسيوم في الفول السوداني', 'تبقع الفلفل ولفحة الأوراق في الفول السوداني', 'لفحة البستالوتيوبسيس في الفول السوداني', 'عفن التاج بالديبلوديا في الفول السوداني', 'تبقع هولكوس في الذرة', 'لفحة الأوراق الجنوبية في الذرة', 'لفحة الأوراق الشمالية في الذرة', 'الصدأ الجنوبي في الذرة', 'عفون الساق في الذرة']

d = json.load(io.open(os.path.join(ROOT, 'data', 'amrad.json'), encoding='utf-8'))
cards = {c['name']: c for s in d['sections'] for c in s['cards']}
h = io.open(os.path.join(ROOT, 'amrad.html'), encoding='utf-8').read()


def esc(s):
    return (s or '').replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def block(c, color):
    media = ''
    ims = c.get('images') or []
    if ims:
        btns = ''.join('<button type="button" data-full="%s" aria-label="تكبير الصورة"><img src="%s" alt="%s"></button>'
                       % (i, i, esc(c['name'])) for i in ims)
        media = '<div class="fg-media">%s</div>' % btns
    src = (c.get('img_src') or c.get('src') or '').strip()
    srch = '<p class="fg-src">%s</p>' % esc(src) if src else ''
    return ('<article class="fg-card" data-name="%s" data-crop="%s">%s%s<div class="fg-body"><h2>%s</h2>'
            '<div class="fg-meta"><span class="fg-badge crop" style="background:%s">%s</span>'
            '<span class="fg-badge kind">%s</span></div><h3>الأعراض</h3><p>%s</p>'
            '<h3>المكافحة</h3><p>%s</p><h3>المواد الفعالة</h3>'
            '<p class="fg-none">مفيش مستحضر مسجّل في الأدلة.</p><p class="fg-note">%s</p></div></article>'
            % (esc(c['name']), esc(c['crop']), media, srch, esc(c['name']), color, esc(c['crop']),
               esc(c['kind']), esc(c['symptoms']), esc(c['control']), esc(c.get('note') or '')))


added = 0
for name in NAMES:
    c = cards.get(name)
    if not c:
        print('NO CARD', name); continue
    if ('data-name="%s"' % name) in h:
        print('already', name); continue
    sec = '<section class="am-crop-sec" data-crop="%s"' % c['crop']
    si = h.find(sec)
    if si < 0:
        print('NO SECTION', c['crop'], name); continue
    ai = h.find('<article class="fg-card"', si)
    if ai < 0:
        print('NO ANCHOR', name); continue
    ei = h.find('</article>', ai) + len('</article>')
    cm = re.search(r'data-crop="%s"><div class="fg-media">.*?background:(#[0-9a-fA-F]{3,6})' % re.escape(c['crop']), h[si:si + 20000], re.S)
    color = cm.group(1) if cm else '#0b2e22'
    h = h[:ei] + block(c, color) + h[ei:]
    added += 1
    print('added', c['crop'], name)

io.open(os.path.join(ROOT, 'amrad.html'), 'w', encoding='utf-8').write(h)
print('blocks added', added)
