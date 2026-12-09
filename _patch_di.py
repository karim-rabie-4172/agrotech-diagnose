import re, io

BASE = '/downloads/agrotech-repo/'
p = BASE + 'diseases-index.html'
s = open(p, encoding='utf-8').read()

start = s.index('<h2>المحاصيل وأمراضها</h2>')
end_marker = '<p class="calc-disclaimer">'
end = s.index(end_marker, start)

new = (
    '<h2>المحاصيل وأمراضها</h2>'
    '<div class="lib-search" id="di-search" style="margin:0 0 18px">'
    '<div class="lib-search-inner">'
    '<svg class="lib-search-ico" viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/></svg>'
    '<input id="di-q" type="search" inputmode="search" autocomplete="off" spellcheck="false" '
    'placeholder="دوّر على محصول أو مرض أو آفة" aria-label="بحث في فهرس الأمراض">'
    '</div><p class="lib-search-status" id="di-status" hidden></p></div>'
    '<div id="di-list"><p style="color:#5c6f63">بيتحمّل…</p></div>'
)

s = s[:start] + new + s[end:]

# hero copy: honest count from the data file
import json
d = json.load(open(BASE + 'data/diseases-index.json', encoding='utf-8'))
count = d['count']
s = re.sub(r'<p>فهرس \d+ مرض وآفة مسجلة في الموقع، مرتّبة بالمحصول، وكل مرض بيوصل لصفحه بمبيداته وفترة الأمان\.</p>',
           '<p>فهرس %d مرض وآفة مسجّلة في الموقع، مرتّبة بالمحصول: النوع، المواد الفعالة عربي وإنجليزي، الأسماء التجارية والمعدل.</p>' % count,
           s)
s = re.sub(r'فهرس \d+ مرض وآفة مسجلة في الموقع، مرتّبة بالمحصول، وكل مرض بيوصل لصفحه بمبيداته وفترة الأمان\.',
           'فهرس %d مرض وآفة مسجّلة في الموقع، مرتّبة بالمحصول: النوع، المواد الفعالة عربي وإنجليزي، الأسماء التجارية والمعدل.' % count,
           s)

if 'js/diseases-index.js' not in s:
    s = s.replace('</body>', '<script src="js/diseases-index.js?v=534"></script>\n</body>')

open(p, 'w', encoding='utf-8').write(s)
print('patched, hero count', count)
print('di-list present:', 'id="di-list"' in s, 'script:', 'js/diseases-index.js' in s)
