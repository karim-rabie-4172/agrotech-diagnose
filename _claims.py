import re
for f in ['crop-eggplant.html', 'crop-tomato.html', 'crop-potato.html']:
    s = open(f, encoding='utf-8').read()
    print('==', f)
    for m in re.finditer(r'([\u0660-\u0669\d]{1,4})\s*(مرض|كارت|بطاق[^<]{0,6}|مدخل|آفة)', s):
        print('   claim:', re.sub(r'\s+', ' ', m.group(0))[:40])
    print('   meta desc:', re.search(r'name="description" content="([^"]{0,160})', s).group(1)[:160])
