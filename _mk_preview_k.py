# -*- coding: utf-8 -*-
"""preview-k: الرئيسية زي ما كانت على الكوميت 3ba977c4 (الهيدر الزجاجي)
+ هيرو الحروف الكبيرة AGROTECH فوق خالص في أول الصفحة.

مش بيلمس index.html ولا أي صفحة حقيقية.
"""
import io
import re
import subprocess

COMMIT = '3ba977c4'
OUT = 'preview-k.html'

src = subprocess.check_output(['git', 'show', COMMIT + ':index.html']).decode('utf-8')

CSS = '''<style id="k-markhero">
.hero-txt .kmark{display:block;width:100%;max-width:360px;height:auto;margin:0 0 14px;overflow:visible}
.hero-txt .kmark text{letter-spacing:-1px}
@media(max-width:760px){.hero-txt .kmark{max-width:100%;margin:0 auto 12px}}
</style>'''

HERO = '''<svg class="kmark" viewBox="0 0 1000 200" preserveAspectRatio="xMidYMid meet" role="img" aria-label="AGROTECH">
          <defs>
            <pattern id="kph" patternUnits="userSpaceOnUse" x="0" y="0" width="1000" height="200">
              <image href="images/heroes/tomato.jpg" x="0" y="0" width="1000" height="200" preserveAspectRatio="xMidYMid slice"/>
            </pattern>
          </defs>
          <text x="500" y="152" text-anchor="middle" font-family="Cairo, sans-serif" font-weight="900" font-size="168" letter-spacing="-2" fill="url(#kph)">AGROTECH</text>
        </svg>
        '''

s = src
s = s.replace('</head>', CSS + '\n</head>', 1)
i = s.find('<div class="hero-txt">')
assert i > 0
j = i + len('<div class="hero-txt">')
s = s[:j] + '\n' + HERO + s[j:]
if 'name="robots"' not in s:
    s = s.replace('<title>', '<meta name="robots" content="noindex">\n<title>', 1)
s = re.sub(r'<title>.*?</title>', '<title>الرئيسية — عيّنة بحروف AGROTECH | اجرو تيك جروب</title>',
           s, count=1, flags=re.S)
io.open(OUT, 'w', encoding='utf-8').write(s)
print('wrote', OUT, len(s), 'from', COMMIT)
