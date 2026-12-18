# -*- coding: utf-8 -*-
"""Banana page on the template2 markup + CSS, two variants:
   banana.html    = A: exactly the template's crop-page shape (.info-grid > .info-card, text cards)
   banana-b.html  = B: same shape but the home page's .cards > .card > .thumb photo cards
Every structural class comes from template2-882133ea.html; only the content is ours."""
import re, os, json

ROOT = '/downloads/hv2'
TPL = '/downloads/template2-882133ea.html'
tpl = open(TPL, encoding='utf-8').read()

css = re.findall(r'<style[^>]*>(.*?)</style>', tpl, re.S)[0]
i = tpl.find('id="i-check"')
sprite = tpl[tpl.rfind('<svg', 0, i):tpl.find('</svg>', i) + 6]
header = tpl[tpl.find('<header'):tpl.find('</header>') + 9]
footer = tpl[tpl.find('<footer'):tpl.find('</footer>') + 9]

ROUTES = ['home', 'about', 'services', 'diseases', 'pests', 'crops', 'formulations', 'irac',
          'articles', 'consultation', 'contact', 'tomato', 'potato', 'wheat', 'citrus', 'corn',
          'cotton', 'cucumber', 'eggplant', 'faba', 'grapes', 'mango', 'onion', 'pepper', 'rice',
          'strawberry', 'olive', 'nutrition', 'irrigation', 'seeds', 'banana', 'beet', 'guava',
          'palm', 'pomegranate', 'sugarcane', 'leafy', 'herbs', 'organic', 'smart']

def relink(t):
    for r in ROUTES:
        t = t.replace('href="#/%s"' % r, 'href="%s.html"' % r)
    t = t.replace('href="#/home"', 'href="home.html"')
    return t.replace('كل الصفحات (30)', 'كل الصفحات (40)')

header, footer = relink(header), relink(footer)

# template topbar, with its placeholder email/phone removed (we have no contact facts to put there)
_tb_start = tpl.rfind('<div class="topbar">', 0, tpl.find('<header'))
TOPBAR = tpl[_tb_start:tpl.find('</div></div>', _tb_start) + 12]
TOPBAR = re.sub(r'<span><svg class="ic"><use href="#i-mail"/></svg>.*?</span>', '', TOPBAR, flags=re.S)
TOPBAR = re.sub(r'<span><svg class="ic"><use href="#i-phone"/></svg>.*?</span>', '', TOPBAR, flags=re.S)
TOPBAR = re.sub(r'<span class="socials">.*?</span>', '', TOPBAR, flags=re.S)
TOPBAR = TOPBAR.replace('حماية النبات • ذكاء المحاصيل', 'تشخيص • مكافحة • إرشاد')
TOPBAR = relink(TOPBAR)

# ---- our banana content ----
frag = open(ROOT + '/amrad-crop-banana.html', encoding='utf-8').read()
cards = []
for m in re.finditer(r'<article class="am-card"[^>]*data-name="([^"]*)"(.*?)</article>', frag, re.S):
    name, body = m.group(1), m.group(2)
    imgs = re.findall(r'<img[^>]+src="([^"]+)"', body)
    ps = [re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', p)).strip()
          for p in re.findall(r'<p[^>]*>(.*?)</p>', body, re.S)]
    ps = [p for p in ps if p and not p.startswith('المصدر') and len(p) > 25]
    desc = (ps[0][:150].rsplit(' ', 1)[0] + '…') if ps and len(ps[0]) > 150 else (ps[0] if ps else '')
    cards.append({'name': name, 'imgs': imgs, 'desc': desc})

def opt(src):
    stem = os.path.splitext(os.path.basename(src))[0]
    p = ROOT + '/preview2/b/images/opt/' + stem + '.webp'
    return ('b/images/opt/' + stem + '.webp') if os.path.exists(p) else None

season = json.load(open(ROOT + '/data/crop-season.json', encoding='utf-8')).get('banana', {})
tips = []
for t in season.get('tips', [])[:2]:
    for part in re.split(r'(?<=[.؟])\s+', t):
        part = part.strip()
        if len(part) > 25:
            tips.append(part)
        if len(tips) >= 4:
            break
    if len(tips) >= 4:
        break

N = len(cards)
hero = opt(cards[0]['imgs'][0])
tips_html = ''.join('<li><span class="dot"><svg class="ic"><use href="#i-check"/></svg></span>'
                    '<span class="ed">%s</span></li>' % t for t in tips)

def doc(page_html, title, desc_meta):
    head = tpl[:tpl.find('<style')]
    head = head.replace('<title>اجروتيك جروب | احمِ محصولك.. وازرع بالمعرفة</title>', '<title>%s</title>' % title)
    head = re.sub(r'<meta name="description" content="[^"]*">',
                  '<meta name="description" content="%s">' % desc_meta, head, count=1)
    return head + '<style>' + css + '</style></head><body>' + sprite + TOPBAR + header + page_html + footer + '</body></html>'

PHERO = ('<div class="phero"><div class="wrap phero-grid"><div>'
         '<span class="badge ed">صفحة 31 من 40</span>'
         '<nav class="crumb" aria-label="مسار التنقل"><a href="home.html">الرئيسية</a> ‹ <span>أمراض الموز</span></nav>'
         '<h1 class="ed">أمراض الموز</h1>'
         '<p class="ed">أهم أمراض وآفات الموز اللي عندنا كروت ليها: التبقع الورقي الأسود، أنثراكنوز الثمار، '
         'الذبول الفيوزاريومي (بنما)، والنيماتودا — بالصور والأعراض وبرنامج المكافحة.</p>'
         '</div><div class="phero-img"><img src="%s" alt="أمراض الموز"></div></div></div>') % hero

PREVNEXT = ('<div class="prevnext">'
            '<a class="pn" href="seeds.html">→ الصفحة 30: البذور والتقاوي</a>'
            '<a class="pn" href="beet.html">الصفحة 32: بنجر السكر ←</a></div>')

# ---------- variant A: template's own crop-page card ----------
info = ''.join('<article class="info-card"><h3 class="ed">%s</h3><p class="ed">%s</p></article>'
               % (c['name'], c['desc']) for c in cards)
a = ('<section class="page active" data-page="banana" data-title="أمراض الموز">' + PHERO +
     '<div class="wrap page-body"><div class="info-grid">' + info + '</div>'
     '<div class="tips"><h3 class="ed">نصائح عملية</h3><ul>' + tips_html + '</ul></div>'
     + PREVNEXT + '</div></section>')
open(ROOT + '/preview2/banana.html', 'w', encoding='utf-8').write(
    doc(a, 'أمراض الموز — %s كارت مرض وآفة بالصور | اجروتيك جروب' % N,
        'أمراض وآفات الموز بالصور والأعراض وبرامج المكافحة من داتا الموقع.'))

# ---------- variant B: template's home photo card ----------
cb = ''
for c in cards:
    src = opt(c['imgs'][0])
    thumb = ('<div class="thumb"><img src="%s" alt="%s" loading="lazy">'
             '<span class="cic"><svg class="ic"><use href="#i-leaf"/></svg></span></div>' % (src, c['name'])) if src else ''
    extra = ''.join('<img src="%s" alt="" style="width:47%%;border-radius:10px;margin:2px">' % x
                    for x in (opt(i) for i in c['imgs'][1:]) if x)
    cb += ('<article class="card">%s<div class="body"><h3 class="ed">%s</h3><p class="ed">%s</p>%s</div></article>'
           % (thumb, c['name'], c['desc'], extra))
b = ('<section class="page active" data-page="banana" data-title="أمراض الموز">' + PHERO +
     '<div class="wrap page-body"><div class="cards">' + cb + '</div>'
     '<div class="tips"><h3 class="ed">نصائح عملية</h3><ul>' + tips_html + '</ul></div>'
     + PREVNEXT + '</div></section>')
open(ROOT + '/preview2/banana-b.html', 'w', encoding='utf-8').write(
    doc(b, 'أمراض الموز (ب) — %s كارت بالصور | اجروتيك جروب' % N,
        'نسخة كروت الصور من صفحة الموز.'))
print('cards', N, 'tips', len(tips), 'hero', hero)
