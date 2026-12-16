# -*- coding: utf-8 -*-
"""preview-l: صفحة المحاصيل زي ما كانت على 3ba977c4 + شريط حروف AGROTECH فوق الهيرو."""
import io
import re
import subprocess

COMMIT = '3ba977c4'
OUT = 'preview-l.html'

src = subprocess.check_output(['git', 'show', COMMIT + ':crops.html']).decode('utf-8')

CSS = '''<style id="l-markhero">
.kmark-band{background:linear-gradient(180deg,#F7FBF2 0%,#FFFFFF 100%);border-bottom:1px solid #E3E9DC;margin-top:175px;padding:14px 0 16px}
.kmark-band .in{display:flex;justify-content:center}
.kmark-band svg{display:block;width:100%;max-width:520px;height:auto;overflow:visible}
@media(min-width:761px){.kmark-band{margin-top:150px;padding:18px 0 20px}}
@media(max-width:760px){.kmark-band svg{max-width:100%}}
</style>'''

BAND = '''<section class="kmark-band"><div class="wrap in">
  <svg viewBox="0 0 1000 200" preserveAspectRatio="xMidYMid meet" role="img" aria-label="AGROTECH">
    <defs>
      <pattern id="lph" patternUnits="userSpaceOnUse" x="0" y="0" width="1000" height="200">
        <image href="images/heroes/tomato.jpg" x="0" y="0" width="1000" height="200" preserveAspectRatio="xMidYMid slice"/>
      </pattern>
    </defs>
    <text x="500" y="150" text-anchor="middle" font-family="Cairo, sans-serif" font-weight="900" font-size="168" letter-spacing="-2" fill="url(#lph)">AGROTECH</text>
  </svg>
</div></section>
'''

s = src.replace('</head>', CSS + '\n</head>', 1)
i = s.find('<section class="ph-hero"')
assert i > 0
s = s[:i] + BAND + s[i:]
if 'name="robots"' not in s:
    s = s.replace('<title>', '<meta name="robots" content="noindex">\n<title>', 1)
s = re.sub(r'<title>.*?</title>', '<title>دليل المحاصيل — عيّنة بحروف AGROTECH | اجرو تيك جروب</title>',
           s, count=1, flags=re.S)
io.open(OUT, 'w', encoding='utf-8').write(s)
print('wrote', OUT, len(s), 'from', COMMIT)
