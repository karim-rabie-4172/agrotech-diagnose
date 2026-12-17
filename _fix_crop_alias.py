# -*- coding: utf-8 -*-
"""إصلاح: نقل كروت المحصول الغلط (key=card) للذرة + إضافة alias للمحاصيل."""
import io, json, os, re, sys

ROOT = os.path.dirname(os.path.abspath(__file__))

# 1) alias map في السكربت
p = os.path.join(ROOT, '_add_bulletin_cards.py')
s = io.open(p, encoding='utf-8').read()
if 'ALIAS =' not in s:
    s = s.replace("PHYSIO = 'عيب فسيولوجي'",
                  "PHYSIO = 'عيب فسيولوجي'\n"
                  "ALIAS = {'الذرة الشامية': 'maize', 'الذرة الشاميه': 'maize', 'ذرة شامية': 'maize',\n"
                  "         'الموالح والحمضيات': 'citrus', 'الحمضيات': 'citrus',\n"
                  "         'بنجر السكر': 'sugarbeet', 'الفول البلدي': 'faba', 'فول بلدي': 'faba'}")
    s = s.replace("""def crop_key_for(crop_ar, index):
    for c in index['crops']:
        if norm(c['ar']) == norm(crop_ar):
            return c['key']
    return None""",
                  """def crop_key_for(crop_ar, index):
    for c in index['crops']:
        if norm(c['ar']) == norm(crop_ar):
            return c['key']
    for alias, key in ALIAS.items():
        if norm(alias) == norm(crop_ar):
            return key
    return None""")
    s = s.replace("""    base = slug(crop_ar)
    return base""",
                  """    base = slug(crop_ar)
    if not re.match(r'^[a-z0-9-]+$', base) or base == 'card':
        base = 'crop-%d' % (abs(hash(norm(crop_ar))) % 100000)
    return base""")
    io.open(p, 'w', encoding='utf-8').write(s)
    print('alias map added to script')

# 2) انقل كروت «الذرة الشامية» (key=card) إلى maize
bad = os.path.join(ROOT, 'data', 'amrad', 'card.json')
if os.path.exists(bad):
    cards = json.load(io.open(bad, encoding='utf-8'))
    mpath = os.path.join(ROOT, 'data', 'amrad', 'maize.json')
    maize = json.load(io.open(mpath, encoding='utf-8'))
    names = set(c['name'] for c in maize)
    moved = 0
    for c in cards:
        c['crop'] = 'الذرة'
        if c['name'] in names:
            for i, m in enumerate(maize):
                if m['name'] == c['name']:
                    maize[i] = c
        else:
            maize.append(c)
            moved += 1
    json.dump(maize, io.open(mpath, 'w', encoding='utf-8'), ensure_ascii=False)
    os.remove(bad)
    print('moved cards to maize: added', moved, '| maize now', len(maize))

idxp = os.path.join(ROOT, 'data', 'amrad', 'index.json')
idx = json.load(io.open(idxp, encoding='utf-8'))
before = len(idx['crops'])
idx['crops'] = [c for c in idx['crops'] if c['key'] != 'card']
json.dump(idx, io.open(idxp, 'w', encoding='utf-8'), ensure_ascii=False)
print('crops', before, '->', len(idx['crops']))

# 3) شيل زرار المحصول الغلط من amrad.html
hp = os.path.join(ROOT, 'amrad.html')
h = io.open(hp, encoding='utf-8').read()
btn = re.search(r'<button class="am-crop" data-key="card"[^>]*>.*?</button>', h)
if btn:
    h = h.replace(btn.group(0), '')
    io.open(hp, 'w', encoding='utf-8').write(h)
    print('picker button removed')
