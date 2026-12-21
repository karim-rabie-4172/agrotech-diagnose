import re, glob, collections

def counts(f):
    s = open(f, encoding='utf-8').read()
    return dict(
        am_card=len(re.findall(r'class="am-card', s)),
        t_cycle=len(re.findall(r'class="t-cycle', s)),
        ac_card=len(re.findall(r'class="card ac-', s)),
        ct_row=len(re.findall(r'class="ct-row', s)),
        size=len(s),
    )

for f in ['amrad.html', 'amrad-pro.html', 'amrad-index.html', 'amrad-list.html',
          'diseases.html', 'crop-tomato.html', 'crop-eggplant.html', 'crop-potato.html']:
    try:
        print('%-22s %s' % (f, counts(f)))
    except FileNotFoundError:
        print(f, 'missing')

# aggregate over all crop pages
tot = collections.Counter()
pages = 0
for f in sorted(glob.glob('crop-*.html')):
    c = counts(f)
    pages += 1
    for k, v in c.items():
        if k != 'size':
            tot[k] += v
print('crop pages:', pages, dict(tot))
