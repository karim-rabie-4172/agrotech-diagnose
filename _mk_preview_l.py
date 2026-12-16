# -*- coding: utf-8 -*-
"""preview-l: صفحة المحاصيل زي ما كانت على 3ba977c4 + شريط حروف AGROTECH فوق الهيرو."""
import io
import re
import subprocess

COMMIT = '3ba977c4'
OUT = 'preview-l.html'

src = subprocess.check_output(['git', 'show', COMMIT + ':crops.html']).decode('utf-8')

CSS = '''<style id="l-markhero">
.kmark-band{background:linear-gradient(180deg,#0E5326 0%,#177A38 100%)}
.kmark-band .in{display:flex;justify-content:center}
.kmark-band{background:linear-gradient(180deg,#0E5326 0%,#1B8A3F 100%);margin:0}
.kmark-band .wrap.in{padding:0}
.kmark-band .kmark{display:block;font-family:'Cairo',sans-serif;font-weight:900;font-size:clamp(40px,11.2vw,54px);line-height:1;letter-spacing:-1px;text-align:center;white-space:nowrap;color:#F6EFDD;text-shadow:0 2px 0 rgba(0,0,0,.18)}
@media(min-width:761px){.kmark-band{padding:196px 0 30px}}
@media(max-width:760px){.kmark-band{padding:208px 0 24px}.kmark-band .kmark{font-size:11.6vw}}
</style>'''

BAND = '''<section class="kmark-band"><div class="wrap in">
  <div class="kmark" role="img" aria-label="AGROTECH">AGROTECH</div>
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
