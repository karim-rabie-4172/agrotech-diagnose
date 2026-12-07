# -*- coding: utf-8 -*-
import json, io, qrcode
from qrcode.image.svg import SvgPathImage
crops=json.load(open('data/crops.json',encoding='utf-8'))
BASE='https://karim-rabie-4172.github.io/agrotech-diagnose/'
def svg(url):
    q=qrcode.QRCode(version=None, error_correction=qrcode.constants.ERROR_CORRECT_M, box_size=10, border=1)
    q.add_data(url); q.make(fit=True)
    img=q.make_image(image_factory=SvgPathImage)
    buf=io.BytesIO(); img.save(buf)
    s=buf.getvalue().decode('utf-8')
    # keep just the <svg>…</svg>
    i=s.index('<svg'); j=s.rindex('</svg>')+6
    s=s[i:j]
    s=s.replace('width="','data-w="',1).replace('height="','data-h="',1)
    s=s.replace('<svg','<svg width="118" height="118"',1)
    return s
cards=''
for c in crops:
    url=BASE+'crop.html?c='+c['key']
    cards+='<div class="qr-card"><div class="qr-img">%s</div><b>%s</b><span>crop.html?c=%s</span></div>\n' % (svg(url), c['name'], c['key'])
print('cards', len(crops))
open('_build/qr_cards.html','w',encoding='utf-8').write(cards)
