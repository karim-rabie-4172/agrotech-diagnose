p = 'js/agro-topsearch.js'
s = open(p, encoding='utf-8').read()

# 1) خلي الشريط يسبق صف الأشرطة (pro-chips) لو موجود، عشان يبقى ملزوق تحت الهيدر
a = "    var ph=document.createElement('div'); ph.className='ats-ph';\n    if(wrap.parentNode) wrap.parentNode.insertBefore(ph,wrap);"
b = ("    var ph=document.createElement('div'); ph.className='ats-ph';\n"
     "    if(wrap.parentNode) wrap.parentNode.insertBefore(ph,wrap);\n"
     "    function hoist(){\n"
     "      var chips=document.querySelector('.pro-chips');\n"
     "      if(!chips||!wrap.parentNode||chips.parentNode!==wrap.parentNode) return;\n"
     "      var pos=chips.compareDocumentPosition(wrap);\n"
     "      if(pos & Node.DOCUMENT_POSITION_FOLLOWING){ wrap.parentNode.insertBefore(wrap,chips); wrap.parentNode.insertBefore(ph,chips); }\n"
     "    }\n"
     "    setTimeout(hoist,400); setTimeout(hoist,900); setTimeout(hoist,1600);")
assert a in s
s = s.replace(a, b, 1)
open(p, 'w', encoding='utf-8').write(s)
print('js ok')

# 2) الأشرطة في سطر واحد على الموبايل
ov = ("<style>@media(max-width:430px){.pro-chips{gap:6px!important;padding:0 10px 8px!important}"
      ".pro-chips a{font-size:11.5px!important;padding:0 9px!important;min-height:38px!important;border-radius:11px!important}}</style>")
for f in ['index.html', 'library.html']:
    t = open(f, encoding='utf-8').read()
    if 'max-width:430px){.pro-chips' in t:
        print('already', f); continue
    t = t.replace('</head>', ov + '</head>', 1)
    open(f, 'w', encoding='utf-8').write(t)
    print('patched', f)
