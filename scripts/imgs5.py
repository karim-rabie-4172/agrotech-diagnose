# -*- coding: utf-8 -*-
import os
import fitz
from PIL import Image, ImageChops

OUT = '/downloads/cut/imgs/'
SRC = '/downloads/books2/potato-fieldguide.pdf'
TAG = 'potato-OMAF'
OFF = 8  # printed page + 8 = pdf page

E = [
 ('عفن-التقاوي-والعفن-الجاف','35'),('ريزوكتونيا-قشرة-سوداء','37'),('اللفحة-المتأخرة','41'),
 ('اللفحة-المتأخرة-على-الأوراق','43'),('اللفحة-المتأخرة-على-السيقان','45'),('اللفحة-المتأخرة-على-الدرنات','47'),
 ('اللفحة-المبكرة','57'),('التبقع-البني-الألترناري','60'),('عفن-الطرف','61'),('ذبول-الفرتيسيليوم','63'),
 ('العفن-الأبيض','66'),('العفن-الرمادي-بوتريتس','68'),('النقطة-السوداء','70'),('القشرة-الفضية','73'),
 ('العفن-الوردي','75'),('التسريب-بيثيوم','79'),('الجرب-المسحوقي','80'),('عفن-الفوما','83'),
 ('تبقع-الجلد','84'),('العفن-الحلقي-البكتيري','85'),('العفن-الطري-والساق-السوداء','87'),
 ('عفن-الساق-الهوائي','91'),('عفن-كلوستريديوم-والجرب-الشائع','94'),('العين-الوردية','97'),
 ('تجعد-الأوراق-والنخر-الشبكي','101'),('فيروسات-الموزايك-PVY','103'),('PVA-PVX','105'),
 ('كاليكو-وموب-توب','106'),('الفيرويد-الدرنة-المغزلية','110'),('القمة-البنفسجية-أستر-يلوز','111'),
 ('مكنسة-الساحرة','112'),('نيماتودا-تعقد-الجذور','113'),('نيماتودا-تقرح-الجذور','114'),
]

def trim(im, pad=8):
    bg = Image.new('RGB', im.size, (255,255,255))
    d = ImageChops.difference(im.convert('RGB'), bg)
    b = d.point(lambda p: 255 if p > 12 else 0).getbbox()
    if not b: return im
    l,t,r,bo = b
    return im.crop((max(0,l-pad),max(0,t-pad),min(im.width,r+pad),min(im.height,bo+pad)))

doc = fitz.open(SRC)
made = []
for ar, printed in E:
    p0 = int(printed) + OFF
    best, bestn = p0, -1
    for q in range(p0, min(p0+3, doc.page_count)):
        n = len(doc[q-1].get_images(full=True))
        if n > bestn: best, bestn = q, n
    p = best
    pg = doc[p-1]
    zoom = 200/72.0
    pm = pg.get_pixmap(matrix=fitz.Matrix(zoom, zoom), alpha=False)
    im = Image.frombytes('RGB', (pm.width, pm.height), pm.samples)
    im = trim(im)
    if im.width < 1200:
        f = 1200/im.width
        im = im.resize((int(im.width*f), int(im.height*f)), Image.LANCZOS)
    fn = '%s-البطاطس-%s-ص%d.jpg' % (ar, TAG, p)
    im.save(OUT+fn, 'JPEG', quality=88, optimize=True)
    made.append(fn)
print(len(made))
for f in made: print(' ', f)
