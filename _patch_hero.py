import json, re
BASE = '/downloads/agrotech-repo/'
d = json.load(open(BASE + 'data/diseases-index.json', encoding='utf-8'))
count = d['count']
p = BASE + 'diseases-index.html'
s = open(p, encoding='utf-8').read()

new_p = ('<p>فهرس %d مرض وآفة مسجّلة في الموقع، مرتّبة بالمحصول: النوع، المواد الفعالة عربي وإنجليزي، '
         'الأسماء التجارية والمعدل.</p>') % count

# replace the hero paragraph that follows the h1
s = re.sub(r'(<h1>فهرس الأمراض والآفات</h1>)\s*<p>.*?</p>', r'\1' + new_p, s, count=1, flags=re.S)
s = s.replace('fهرس', 'فهرس')
s = s.replace('data/diseases-index.json?v=534', 'data/diseases-index.json?v=535')
s = s.replace('js/diseases-index.js?v=534', 'js/diseases-index.js?v=535')
open(p, 'w', encoding='utf-8').write(s)
print('hero count', count)
print('hero line:', re.search(r'<h1>فهرس الأمراض والآفات</h1>\s*<p>[^<]*</p>', s).group(0)[:200])
