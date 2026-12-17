import io, json, os
root = '/downloads/hv2'
credits = {
 'molokhia': ('صورة: Abdeldjelil Souleyman — CC BY-SA 4.0 — ويكيميديا كومنز', 'https://commons.wikimedia.org/wiki/File:Jardin_de_mulukhiyah_1.jpg'),
 'radish': ('صورة: Martin Kozak — ملكية عامة — ويكيميديا كومنز', 'https://commons.wikimedia.org/wiki/File:Raphanus_sativus,_red_radish_variant.jpg'),
 'taro': ('صورة: Wouter Hagens — ملكية عامة — ويكيميديا كومنز', 'https://commons.wikimedia.org/wiki/File:Colocasia_esculenta_A.jpg'),
 'caraway': ('صورة: Niepokoj Zbigniew — CC BY-SA 4.0 — ويكيميديا كومنز', 'https://commons.wikimedia.org/wiki/File:Kminek_zwyczajny._Carum_carvi._03.jpg'),
 'lupin': ('صورة: Jean Weber — CC BY 2.0 — ويكيميديا كومنز', 'https://commons.wikimedia.org/wiki/File:Lupinus_albus_field_(03).jpg'),
}
START, END = '<!-- hero-credit:start -->', '<!-- hero-credit:end -->'
CSS = ('<style>.hero-credit{max-width:1180px;margin:0 auto;padding:6px 16px 0;font-size:11.5px;color:#6b7268;text-align:left}'
       '.hero-credit a{color:#2A5C2C;text-decoration:underline}</style>')
json.dump(credits, io.open(os.path.join(root, 'data/hero-credits.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
n = 0
for key, (text, url) in credits.items():
    p = os.path.join(root, 'crop-%s.html' % key)
    if not os.path.exists(p):
        print('missing', p); continue
    s = io.open(p, encoding='utf-8').read()
    block = '%s%s<div class="hero-credit">%s — <a href="%s" target="_blank" rel="noopener">المصدر</a></div>%s' % (START, CSS, text, url, END)
    if START in s:
        a = s.index(START); b = s.index(END) + len(END)
        s = s[:a] + block + s[b:]
    elif '<!-- agro:start -->' in s:
        s = s.replace('<!-- agro:start -->', block + '\n<!-- agro:start -->', 1)
    else:
        print('no anchor', key); continue
    io.open(p, 'w', encoding='utf-8').write(s)
    n += 1
print('credit lines written:', n)
