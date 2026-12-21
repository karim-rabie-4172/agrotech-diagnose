import io, re

OV = ("<style>/* صف الأشرطة: على الشمال وترتيبه من الشمال: دليل المحاصيل، الأمراض والآفات، النسخة الاحترافية */"
      ".pro-chips{justify-content:flex-start!important;direction:ltr!important;"
      "padding-left:max(12px,calc(50vw - 620px))!important;padding-right:12px!important}"
      ".pro-chips a{direction:rtl!important}"
      "@media(max-width:900px){.pro-chips{padding-left:12px!important}}"
      "</style>")

for f in ['index.html', 'library.html']:
    s = open(f, encoding='utf-8').read()
    if 'pro-chips{justify-content:flex-start' in s:
        print('already', f); continue
    if '</head>' not in s:
        print('no head', f); continue
    s = s.replace('</head>', OV + '</head>', 1)
    open(f, 'w', encoding='utf-8').write(s)
    print('patched', f)
