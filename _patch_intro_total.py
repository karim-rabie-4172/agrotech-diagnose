# -*- coding: utf-8 -*-
"""يخلّي عدد الكروت في مقدمة صفحة الأمراض يتحدّث تلقائي من index.json."""
import io

h = io.open('amrad.html', encoding='utf-8').read()
old = '<p>٢٠٥٩ بطاقة: الأعراض، برنامج المكافحة، والمواد الفعالة المسجّلة لكل محصول.</p>'
new = '<p><span id="am-intro-total">٢٠٥٩</span> بطاقة: الأعراض، برنامج المكافحة، والمواد الفعالة المسجّلة لكل محصول.</p>'
if old in h:
    h = h.replace(old, new, 1)
    io.open('amrad.html', 'w', encoding='utf-8').write(h)
    print('intro span added')
else:
    print('intro already patched' if 'am-intro-total' in h else 'INTRO NOT FOUND')

r = io.open('js/amrad-render.js', encoding='utf-8').read()
anchor = "      var line = document.getElementById('am-total');"
if 'am-intro-total' not in r:
    add = ("      var intro = document.getElementById('am-intro-total');\n"
           "      if (intro && total) intro.textContent = String(total).replace(/[0-9]/g, function (d) {\n"
           "        return '٠١٢٣٤٥٦٧٨٩'[d];\n"
           "      });\n")
    idx = r.index(anchor)
    end = r.index('\n', r.index("' كارت مرض';", idx)) + 1
    r = r[:end] + add + r[end:]
    io.open('js/amrad-render.js', 'w', encoding='utf-8').write(r)
    print('renderer patched')
else:
    print('renderer already patched')
