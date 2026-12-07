# -*- coding: utf-8 -*-
"""إعادة بناء مربعات المحاصيل في index.html من data/crops.json"""
import json, os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CROPS = json.load(open(os.path.join(ROOT, 'data/crops.json'), encoding='utf-8'))
counts = json.load(open(os.path.join(ROOT, 'data/crop-counts.json'), encoding='utf-8'))
p = os.path.join(ROOT, 'index.html')
html = open(p, encoding='utf-8').read()

def chip(c, hide):
    n = counts.get(c['key'], {}).get('n', 0)
    cls = 'crop-chip hide' if hide else 'crop-chip'
    return ('        <a class="%s" href="crop.html?c=%s&v=204">%s</a>' % (cls, c['key'], c['name']))

def block(title, items, always=False):
    out = ['    <div class="crop-block">',
           '      <div class="group-head"><h3>%s</h3><span class="group-count">%d محصول</span></div>' % (title, len(items)),
           '      <div class="crop-grid">']
    vis = 99 if always else 8
    for i, c in enumerate(items):
        out.append(chip(c, i >= vis))
    out.append('      </div>')
    if len(items) > vis:
        out.append('      <button class="crops-more" type="button" onclick="var b=this.closest(\'.crop-block\');b.querySelectorAll(\'.crop-chip.hide\').forEach(function(c){c.classList.remove(\'hide\')});this.remove()">شوف الكل (%d)</button>' % len(items))
    out.append('    </div>')
    return '\n'.join(out)

veg = [c for c in CROPS if (c.get('section') or 'veg') == 'veg']
fruit = [c for c in CROPS if c.get('section') == 'fruit' and c['key'] != 'citrus']
citrus = [c for c in CROPS if c['key'] == 'citrus']
field = [c for c in CROPS if c.get('section') == 'field']
blocks = [block('الخضر', veg, True), block('الموالح', citrus, True), block('الفاكهة', fruit), block('المحاصيل الحقلية', field)]
new = '\n'.join(blocks) + '\n  </div>\n</section>\n\n\n\n\n'

i = html.index('<div class="crop-block">')
j = html.index('<section class="services"')
html = html[:i] + new + html[j:]
open(p, 'w', encoding='utf-8').write(html)
print('index.html rebuilt: veg=%d fruit=%d citrus=%d field=%d' % (len(veg), len(fruit), len(citrus), len(field)))
