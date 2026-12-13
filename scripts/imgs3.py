# -*- coding: utf-8 -*-
import os, re
import fitz
from PIL import Image, ImageChops

OUT = '/downloads/cut/imgs/'
os.makedirs(OUT, exist_ok=True)
SRC = '/downloads/books2/maize-cimmyt.pdf'
TAG = 'maize-cimmyt'

E = [
 ('تبقع-بني','Brown spot',7,9),('بياض-زغبي','Downy mildews',10,13),('صدأ-الذرة','Maize rusts',14,14),
 ('صدأ-بوليسورا','Polysora rust',15,17),('بوردي-بلانكو','Borde blanco',18,18),('تبقع-قطري-مركب','Tar spot complex',19,21),
 ('لفحة-تورسيكم','Turcicum leaf blight',22,22),('لفحة-مايديس','Maydis leaf blight',23,25),('تبقع-كاربونم','Carbonum leaf spot',26,26),
 ('لفحة-أنثراكنوز-الورق','Anthracnose leaf blight',27,29),('لفحة-الورق-الصفراء','Yellow leaf blight',30,30),
 ('لفحة-الأوراق-والغمد-المخططة','Banded leaf and sheath blight',31,33),('تبقع-ليبتوسفيريا','Leptosphaeria leaf spot',34,34),
 ('تبقع-هيالوثريديم','Hyalothyridium leaf spot',35,37),('تبقع-كرفيولاريا','Curvularia leaf spot',38,38),
 ('تبقع-رمادي','Gray leaf spot',39,41),('تبقع-منطي','Zonate leaf spot',42,42),('تبقع-سبتوريا','Septoria leaf blotch',43,45),
 ('عين-الطاووس','Eyespot',46,46),('تخطيط-ماكروسpora','Macrospora leaf stripe',47,49),('عفن-الساق-بيثيوم','Pythium stalk rot',50,50),
 ('عفن-الساق-فيوزاريوم','Fusarium and gibberella stalk rots',51,53),('تفحم-العرنوس','Head smut',54,54),('تفحم-العرنوس-الكاذب','False head smut',55,57),
 ('حزمة-سوداء-ذبول-متأخر','Black bundle disease and late wilt',58,58),('عفن-الساق-أنثراكنوز','Anthracnose stalk rot',59,61),
 ('عفن-الساق-فحمي','Charcoal stalk rot',62,62),('عفن-الساق-بوتريوديبلوديا','Botryodiplodia stalk rot',63,65),
 ('عفن-الساق-ستينوكارپيلا','Stenocarpella stalk rot',66,67),('عفن-الكوز-بنسيليوم','Penicillium ear rots',68,68),
 ('عفن-الكوز-أسبرجيلس','Aspergillus ear rots',69,71),('عفن-الكوز-فيوزاريوم','Fusarium and gibberella ear rots',72,72),
 ('إرجوت-سن-الفرس','Ergot, horse tooth',73,75),('عفن-الكوز-فحمي','Charcoal ear rot',76,76),('عفن-الكوز-نيجروسپورا','Nigrospora ear rot',77,79),
 ('عفن-الكوز-رمادي','Gray ear rot',80,80),('تفحم-شائع','Common smut',81,83),('عفن-الحبوب-الأسود','Botryodiplodia or black kernel rot',84,84),
 ('عفن-الحبوب-سيفالوسپوريوم','Cephalosporium kernel rot',85,87),('عفن-الكوز-ستينوكارپيلا','Stenocarpella ear rot',88,88),
 ('عفن-الساق-بكتيري','Bacterial stalk rot',89,91),('ذبول-ستيوارت','Stewart wilt',92,92),('تخطيط-بكتيري','Bacterial leaf stripe',93,95),
 ('فيروس-التقزم-المكلور','MCDV',96,96),('فيروس-التبقع-المكلور','MCMV',97,99),('فيروس-موزايك-التقزم','MDMV',100,100),
 ('نخر-الذرة-المميت','Maize lethal necrosis (MLN)',101,103),('فيروس-موزايك-الذرة','MMV',104,104),('فيروس-تخطيط-الذرة','Maize stripe virus',105,107),
 ('فيروس-التخطيط-الذرة','Maize streak virus (MSV)',108,108),('فيروس-التقزم-الخشن','MRDV',109,111),
 ('فيروس-التخطيط-الدقيق','Maize fine stripe virus',112,112),('فيروس-التقزم-المتشعب','Maize bushy stunt',113,115),('التقزم-الأمريكي','Corn stunt',116,116),
]

def trim(im, pad=8):
    bg = Image.new('RGB', im.size, (255, 255, 255))
    d = ImageChops.difference(im.convert('RGB'), bg)
    b = d.point(lambda p: 255 if p > 12 else 0).getbbox()
    if not b: return im
    l, t, r, bo = b
    return im.crop((max(0,l-pad), max(0,t-pad), min(im.width,r+pad), min(im.height,bo+pad)))

doc = fitz.open(SRC)
made = []
for ar, en, a, b in E:
    best, bestn = a, -1
    for p in range(a, b+1):
        n = len(doc[p-1].get_images(full=True))
        if n > bestn: best, bestn = p, n
    p = doc[best-1]
    zoom = 200/72.0
    pm = p.get_pixmap(matrix=fitz.Matrix(zoom, zoom), alpha=False)
    im = Image.frombytes('RGB', (pm.width, pm.height), pm.samples)
    im = trim(im)
    if im.width < 1200:
        f = 1200/im.width
        im = im.resize((int(im.width*f), int(im.height*f)), Image.LANCZOS)
    fn = '%s-الذرة-%s-ص%d.jpg' % (ar, TAG, best)
    im.save(OUT+fn, 'JPEG', quality=88, optimize=True)
    made.append(fn)
print(len(made), 'images')
for f in made[:5]: print(' ', f)
