import json, os

ROOT = '/downloads/hv2'
P = ROOT + '/data/crop-content.json'
cc = json.load(open(P, encoding='utf-8'))
ent = next(e for e in cc['pepper']['entries'] if e['id'] == 'الفيوفثورا')
ent['img4'] = 'images/disease-crops/pepper-الفيوفثثورا-4.jpg'
print('pepper الفيوفثورا img4 =', ent['img4'])
json.dump(cc, open(P, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

# صورة اللفحة البكتيرية في الجوافة: مفيش كارت في صفحة المحصول، فبتروح على كارت الأمراض
A = ROOT + '/data/amrad/guava.json'
cards = json.load(open(A, encoding='utf-8'))
c = next(x for x in cards if x['name'] == 'اللفحة البكتيرية')
src = 'images/guava/guava-bacterial-blight-canker-ugv.jpg'
os.makedirs(os.path.dirname(ROOT + '/' + src), exist_ok=True)
import shutil
shutil.copyfile('/tmp/pg5v2/agrotech-guava-batch5/images/guava-bacterial-blight-canker-ugv.jpg', ROOT + '/' + src)
c.setdefault('images', []).append(src)
c.setdefault('img_srcs', []).append(
    'المصدر: جامعة القرية العالمية (UGV) — UGV Guava Leaves Disease Dataset، رخصة CC BY 4.0 — '
    'https://data.mendeley.com/datasets/cc3rttngdr/3')
c.setdefault('img_licenses', []).append('CC BY 4.0')
c['img_src'] = c['img_srcs'][0]
json.dump(cards, open(A, 'w', encoding='utf-8'), ensure_ascii=False)
print('guava amrad blight images:', c['images'])
