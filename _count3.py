import re, collections
for f in ['amrad.html', 'amrad-list.html', 'amrad-index.html']:
    s = open(f, encoding='utf-8').read()
    c = collections.Counter(re.findall(r'class="([a-z][a-z0-9-]{2,30})"', s))
    print('==', f, 'top classes:')
    for k, v in c.most_common(8):
        print('   %-24s %d' % (k, v))
    print('   <article> count:', len(re.findall(r'<article', s)), '| <li> count:', len(re.findall(r'<li', s)))
