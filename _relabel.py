import re, json

AR = '٠١٢٣٤٥٦٧٨٩'
def ar(n):
    return ''.join(AR[int(d)] for d in str(n))

counts = json.load(open('_disease_counts.json', encoding='utf-8'))
cmap = {k: v for k, _, v in counts}
total = sum(cmap.values())
print('total:', total, '| crops:', len(cmap))

# ---- 1) أرقام الصفوف في صفحة المحاصيل ----
s = open('crops-pro.html', encoding='utf-8').read()
rows = re.findall(r'<button class="cp-row" type="button" data-href="crop-([a-z0-9-]+)\.html">(.*?)</button>', s, re.S)
print('rows:', len(rows))
changed = 0
def fix(m):
    global changed
    key, inner = m.group(1), m.group(2)
    n = cmap.get(key, 0)
    label = ('بطاقة ' + ar(n)) if n else 'من غير بطاقات بعد'
    new_inner = re.sub(r'<i>[^<]*</i>', '<i>%s</i>' % label, inner, count=1)
    if new_inner != inner:
        changed += 1
    return ('<button class="cp-row" type="button" data-href="crop-%s.html">%s</button>' % (key, new_inner))

s2 = re.sub(r'<button class="cp-row" type="button" data-href="crop-([a-z0-9-]+)\.html">(.*?)</button>', fix, s, flags=re.S)
print('labels changed:', changed)
open('crops-pro.html', 'w', encoding='utf-8').write(s2)

# ---- 2) صناديق الإحصاءات على الصفحات الأربع ----
pages = ['crops-pro.html', 'amrad-pro.html', 'actives-pro.html', 'library-pro.html']
for f in pages:
    t = open(f, encoding='utf-8').read()
    before = t
    t = re.sub(r'(<strong>)[٠-٩]+(</strong>\s*<span>بطاقة تشخيص</span>)', r'\g<1>%s\g<2>' % ar(total), t)
    t = re.sub(r'(<strong>)[٠-٩]+(</strong>\s*<span>محصول</span>)', r'\g<1>%s\g<2>' % ar(len(cmap)), t)
    if t != before:
        open(f, 'w', encoding='utf-8').write(t)
        print('stats updated:', f)
    else:
        print('no stat change:', f)

# ---- 3) تحقق ----
s3 = open('crops-pro.html', encoding='utf-8').read()
labels = re.findall(r'<i>([^<]*)</i>', s3)
vals = []
for L in labels:
    m = re.search(r'[٠-٩]+', L)
    if m:
        vals.append(int(''.join(str(AR.index(c)) for c in m.group(0))))
print('rows:', len(labels), '| sum of labels:', sum(vals), '| rows without number:', sum(1 for L in labels if not re.search(r'[٠-٩]', L)))
