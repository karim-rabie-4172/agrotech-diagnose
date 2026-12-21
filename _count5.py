import re, collections, json, os
s = open('amrad-pro.html', encoding='utf-8').read()
c = collections.Counter(re.findall(r'class="([a-z][a-z0-9-]{2,30})"', s))
print('== amrad-pro.html top classes ==')
for k, v in c.most_common(12):
    print('   %-24s %d' % (k, v))
print('scripts:', re.findall(r'src="(js/[^"]+)"', s))
print()
for f in ['data/stats.json', 'data/crop-counts.json']:
    if os.path.exists(f):
        d = json.load(open(f, encoding='utf-8'))
        print(f, str(d)[:300])
