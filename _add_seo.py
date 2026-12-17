#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""_add_seo.py — تمريرة سيو على صفحات الموقع بعد البناء.

بتشتغل بعد كل سكربتات البناء، وقبل _build_sitemap.py. آمنة لو اشتغلت أكتر من مرة.

اللي بتعمله:
1) بتصلّح canonical و og:url و url جوه JSON-LD اللي بتشاور على صفحة تانية بالغلط.
2) بتكتب title و description من _seo_meta.json (كلمات البحث الحقيقية للمزارع المصري).
3) بتضيف robots + og:image + twitter:card الناقصة.
4) بتضيف structured data: Organization + WebSite على الرئيسية، CollectionPage + ItemList
   على دليل المحاصيل وصفحة الأمراض، و Article + BreadcrumbList على صفحات المحاصيل.
5) بتشيل خط جوجل الخارجي وتستخدم fonts/cairo.css المحلي (سرعة أعلى، مفيش طلب لطرف تالت).
6) بتخلي h1 واحد في الصفحات اللي فيها أكتر من واحد (صفحات الدليل).
7) بتضيف لينكات داخلية من دليل المحاصيل لأي صفحة محصول مش متوصّلة منه.

Usage: python3 _add_seo.py [root]
"""
import io
import json
import os
import re
import sys

BASE = 'https://karim-rabie-4172.github.io/agrotech-diagnose/'
OG_IMAGE = BASE + 'icons/brand/og-image.jpg'
LOGO = BASE + 'icons/agrotech-180-2026.png'
SITE_NAME = 'اجرو تيك جروب'
AUTHOR = {'@type': 'Person', 'name': 'م. كريم ربيع', 'jobTitle': 'مهندس مكافحة آفات'}
PUBLISHER = {'@type': 'Organization', 'name': SITE_NAME,
             'logo': {'@type': 'ImageObject', 'url': LOGO}}
ROBOTS = 'index,follow,max-image-preview:large'

# صفحات مش للفهرسة أو أجزاء بتتحقن جوه صفحات
SKIP = {'offline.html', 'ghersa-preview-strawberry.html'}
SKIP_PREFIX = ('preview-',)

# صفحات بتشاور بقصد على صفحة تانية (نسخ احترافية / مرادفات) — بنسيب الـcanonical بتاعها
KEEP_CANONICAL = {
    'crops-pro.html': 'crops.html', 'amrad-pro.html': 'amrad.html',
    'actives-pro.html': 'actives.html', 'library-pro.html': 'library.html',
    'about-ref.html': 'about.html', 'book2026.html': 'products.html',
    'diseases-2.html': 'diseases.html', 'diseases-3.html': 'diseases.html',
    'diseases-index-images.html': 'diseases-index.html', 'convert.html': 'tank.html',
    'preview-index.html': 'index.html',
}

# أنواع الـJSON-LD اللي السكربت ده بيديرها (بنشيل القديم ونحط الجديد)
MANAGED = {'Organization', 'WebSite', 'CollectionPage', 'ItemList', 'BreadcrumbList', 'Article'}


def page_url(name):
    return BASE + name


def esc(s):
    return (s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
             .replace('"', '&quot;'))


# ---------------------------------------------------------------- head tags

def set_canonical(html, url):
    tag = '<link rel="canonical" href="%s">' % url
    if re.search(r'<link[^>]+rel="canonical"[^>]*>', html):
        return re.sub(r'<link[^>]+rel="canonical"[^>]*>', tag, html, count=1)
    return html.replace('</head>', tag + '\n</head>', 1)


def set_meta(html, attr, key, value, insert_before='</head>'):
    pat = r'<meta\s+%s="%s"[^>]*>' % (attr, re.escape(key))
    tag = '<meta %s="%s" content="%s">' % (attr, key, esc(value))
    if re.search(pat, html):
        return re.sub(pat, tag, html, count=1)
    return html.replace(insert_before, tag + '\n' + insert_before, 1)


def set_title(html, title):
    tag = '<title>%s</title>' % esc(title)
    if re.search(r'<title>.*?</title>', html, re.S):
        return re.sub(r'<title>.*?</title>', tag, html, count=1, flags=re.S)
    return html.replace('</head>', tag + '\n</head>', 1)


def get_meta(html, attr, key):
    m = re.search(r'<meta\s+%s="%s"\s+content="([^"]*)"' % (attr, re.escape(key)), html)
    return m.group(1) if m else None


# ---------------------------------------------------------------- json-ld

def ld_blocks(html):
    return re.findall(r'<script[^>]*type="application/ld\+json"[^>]*>(.*?)</script>', html, re.S)


SENT_START = '<!--seo-ld-->'
SENT_END = '<!--/seo-ld-->'


def strip_managed_ld(html, types):
    """بيشيل منطقة السيو المولّدة + أي بلوكات JSON-LD من الأنواع المطلوبة."""
    html = re.sub(r'<!--seo-ld-->.*?<!--/seo-ld-->\n?', '', html, flags=re.S)

    def repl(m):
        try:
            data = json.loads(m.group(1))
        except Exception:
            return m.group(0)
        items = data if isinstance(data, list) else [data]
        kept = [i for i in items if not (isinstance(i, dict) and i.get('@type') in types)]
        if len(kept) == len(items):
            return m.group(0)
        if not kept:
            return ''
        payload = kept[0] if isinstance(data, dict) else kept
        return ('<script type="application/ld+json">%s</script>'
                % json.dumps(payload, ensure_ascii=False, separators=(',', ':')))
    out = re.sub(r'<script[^>]*type="application/ld\+json"[^>]*>(.*?)</script>', repl, html, flags=re.S)
    return re.sub(r'\n{3,}', '\n\n', out)


def add_ld(html, objs):
    payload = '\n'.join('<script type="application/ld+json">%s</script>'
                        % json.dumps(o, ensure_ascii=False, separators=(',', ':')) for o in objs)
    block = '%s\n%s\n%s\n' % (SENT_START, payload, SENT_END)
    return html.replace('</head>', block + '</head>', 1)


def fix_ld_urls(html, url, page):
    """أي url / @id / mainEntityOfPage جوه JSON-LD بيشاور على صفحة تانية بالغلط → الصفحة نفسها."""
    def repl(m):
        raw = m.group(1)
        try:
            data = json.loads(raw)
        except Exception:
            return m.group(0)
        changed = [False]

        def walk(node, top=False):
            if isinstance(node, dict):
                for k in ('url', 'mainEntityOfPage'):
                    v = node.get(k)
                    if isinstance(v, str) and v.startswith(BASE):
                        if v.rstrip('/').split('/')[-1] != page:
                            node[k] = url
                            changed[0] = True
                for v in node.values():
                    walk(v)
            elif isinstance(node, list):
                for v in node:
                    walk(v)

        walk(data, True)
        if not changed[0]:
            return m.group(0)
        return ('<script type="application/ld+json">%s</script>'
                % json.dumps(data, ensure_ascii=False, separators=(',', ':')))
    return re.sub(r'<script[^>]*type="application/ld\+json"[^>]*>(.*?)</script>', repl, html, flags=re.S)


# ---------------------------------------------------------------- fonts / h1

def localize_fonts(html):
    """خط جوجل الخارجي → الملف المحلي (نفس Cairo بأوزان 400/700/900)."""
    html = re.sub(r'<link[^>]+href="https://fonts\.googleapis\.com/css2\?family=Cairo[^"]*"[^>]*>',
                  '<link rel="stylesheet" href="fonts/cairo.css">', html)
    html = re.sub(r'<link[^>]+href="https://fonts\.googleapis\.com[^"]*"[^>]*>', '', html)
    html = re.sub(r'<link[^>]+href="https://fonts\.gstatic\.com[^"]*"[^>]*>', '', html)
    return html


def single_h1(html):
    """أول h1 يفضل h1، والباقي ينزل h2 (صفحات الدليل فيها 4–9 عناوين h1)."""
    seen = [0]

    def repl(m):
        seen[0] += 1
        if seen[0] == 1:
            return m.group(0)
        return m.group(0).replace('<h1', '<h2', 1).replace('</h1>', '</h2>')
    return re.sub(r'<h1\b.*?</h1>', repl, html, flags=re.S)


# ---------------------------------------------------------------- structured data

def org_ld():
    return {'@context': 'https://schema.org', '@type': 'Organization', '@id': BASE + '#org',
            'name': SITE_NAME, 'alternateName': 'AgroTech Group', 'url': BASE,
            'logo': {'@type': 'ImageObject', 'url': LOGO, 'width': 180, 'height': 180},
            'image': OG_IMAGE,
            'description': 'منصة زراعية مصرية: أمراض المحاصيل وآفاتها ونقص العناصر، والمستحضر المسجّل بالمعدل وفترة الأمان.',
            'founder': AUTHOR, 'areaServed': {'@type': 'Country', 'name': 'مصر'},
            'knowsLanguage': 'ar'}


def website_ld():
    return {'@context': 'https://schema.org', '@type': 'WebSite', '@id': BASE + '#website',
            'name': SITE_NAME, 'url': BASE, 'inLanguage': 'ar',
            'publisher': {'@id': BASE + '#org'},
            'potentialAction': {'@type': 'SearchAction',
                                'target': {'@type': 'EntryPoint',
                                           'urlTemplate': BASE + 'amrad.html?q={search_term_string}'},
                                'query-input': 'required name=search_term_string'}}


def crumb_ld(items):
    return {'@context': 'https://schema.org', '@type': 'BreadcrumbList',
            'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'name': n, 'item': u}
                                for i, (n, u) in enumerate(items)]}


def itemlist_ld(name, items):
    return {'@context': 'https://schema.org', '@type': 'ItemList', 'name': name,
            'numberOfItems': len(items), 'itemListOrder': 'https://schema.org/ItemListOrderAscending',
            'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'name': n, 'url': u}
                                for i, (n, u) in enumerate(items)]}


def article_ld(page, meta, crop_ar):
    return {'@context': 'https://schema.org', '@type': 'Article',
            '@id': page_url(page) + '#article',
            'headline': meta['head'] + ' — الأعراض وبرنامج الرش',
            'description': meta['desc'],
            'url': page_url(page), 'inLanguage': 'ar',
            'image': OG_IMAGE,
            'author': AUTHOR, 'publisher': {'@type': 'Organization', 'name': SITE_NAME, 'logo': PUBLISHER['logo']},
            'isPartOf': {'@id': BASE + '#website'},
            'about': {'@type': 'Thing', 'name': crop_ar},
            'mainEntityOfPage': {'@type': 'WebPage', '@id': page_url(page)}}


# ---------------------------------------------------------------- per-page

def h1_text(html):
    m = re.search(r'<h1[^>]*>(.*?)</h1>', html, re.S)
    return re.sub(r'<[^>]+>', '', m.group(1)).strip() if m else ''


def crop_links_in(html):
    return set(re.findall(r'href="(crop-[a-z0-9-]+\.html)', html))


def add_missing_crop_links(html, missing, names):
    """لينكات داخلية: أي صفحة محصول مش متوصّلة من دليل المحاصيل."""
    if not missing:
        return html
    lis = ''.join('<a href="%s.html">%s</a>' % (p, esc(names.get(p, p))) for p in missing)
    block = ('\n<nav aria-label="محاصيل تانية" style="max-width:1260px;margin:18px auto 30px;padding:0 22px">'
             '<div style="border-top:1px solid #E3E9DC;padding-top:14px">'
             '<p style="margin:0 0 8px;font-size:12.5px;font-weight:800;color:#6B7863">محاصيل تانية في الدليل</p>'
             '<div style="display:flex;flex-wrap:wrap;gap:8px;font-size:12.5px;font-weight:800;color:#1E4620">'
             + lis + '</div></div></nav>\n')
    for a in re.findall(r'<a href="crop-[a-z0-9-]+\.html">', block):
        pass
    block = re.sub(r'<a href="(crop-[a-z0-9-]+\.html)">',
                   r'<a href="\1" style="border:1px solid #DDE8D2;border-radius:999px;padding:5px 12px;text-decoration:none;color:#1E4620;background:#fff">',
                   block)
    return html.replace('</body>', block + '</body>', 1)


def main():
    root = sys.argv[1] if len(sys.argv) > 1 else '.'
    meta_path = os.path.join(root, '_seo_meta.json')
    meta = json.load(io.open(meta_path, encoding='utf-8')) if os.path.exists(meta_path) else {}

    pages = []
    for name in sorted(os.listdir(root)):
        if not name.endswith('.html') or name.startswith('_'):
            continue
        if name in SKIP or name.startswith(SKIP_PREFIX):
            continue
        pages.append(name)

    texts = {}
    for name in pages:
        p = os.path.join(root, name)
        with io.open(p, encoding='utf-8', errors='ignore') as fh:
            html = fh.read()
        if '</head>' not in html.lower():
            # صفحة كاملة بس </head> ناقص: بنقفله قبل <body> عشان الصفحة تدخل الـsitemap
            if '<body' in html.lower():
                html = re.sub(r'<body', '</head>\n<body', html, count=1, flags=re.I)
            else:
                continue
        texts[name] = html

    # الملفات اللي مالها </head> ولا <body> (أجزاء بتتحقن جوه صفحات، زي amrad-crop-*.html)
    # مش صفحات مستقلة — بنستبعدها من كل الخطوات
    pages = [n for n in pages if n in texts and n != INDEX_PAGE]  # فهرس الأمراض بيتولّد تحت

    # بيانات صفحات المحاصيل والأمراض للقوائم المنظمة
    crop_items = []
    for name in pages:
        if name.startswith('crop-') and name.endswith('.html') and name != 'crop.html':
            stem = name[:-5]
            label = meta.get(stem, {}).get('h1') or h1_text(texts[name])
            crop_items.append((stem, label))
    disease_items = []
    for name in pages:
        if name.startswith('disease-') and name.endswith('.html'):
            disease_items.append((name[:-5], h1_text(texts[name]) or name[:-5]))

    changed = 0
    for name in pages:
        html = texts[name]
        stem = name[:-5]
        url = page_url(name)
        before = html

        # 1) العناوين والوصف
        m = meta.get(stem)
        if m:
            if m.get('title'):
                html = set_title(html, m['title'])
            if m.get('desc'):
                html = set_meta(html, 'name', 'description', m['desc'])

        # 2) canonical
        if name not in KEEP_CANONICAL:
            html = set_canonical(html, url)

        # 3) og / robots
        html = set_meta(html, 'property', 'og:url', url)
        html = set_meta(html, 'property', 'og:site_name', SITE_NAME)
        if not get_meta(html, 'property', 'og:image'):
            html = set_meta(html, 'property', 'og:image', OG_IMAGE)
        if not get_meta(html, 'property', 'og:type'):
            html = set_meta(html, 'property', 'og:type',
                            'article' if name.startswith(('crop-', 'disease-', 'article-')) else 'website')
        if not get_meta(html, 'name', 'twitter:card'):
            html = set_meta(html, 'name', 'twitter:card', 'summary_large_image')
        if not get_meta(html, 'name', 'robots'):
            html = set_meta(html, 'name', 'robots', ROBOTS)

        # 4) لينكات JSON-LD الغلط
        html = fix_ld_urls(html, url, name)

        # 5) الخط المحلي
        html = localize_fonts(html)

        # 6) h1 واحد — متسابة لصفحات الدليل لأن الستايل مربوط بـ.sec h1

        # 7) structured data حسب نوع الصفحة
        if name == 'index.html':
            html = strip_managed_ld(html, {'Organization', 'WebSite'})
            html = add_ld(html, [org_ld(), website_ld()])
        elif name == 'crops.html':
            items = [(label, page_url(s + '.html')) for s, label in crop_items]
            html = strip_managed_ld(html, {'CollectionPage', 'ItemList', 'BreadcrumbList'})
            html = add_ld(html, [
                {'@context': 'https://schema.org', '@type': 'CollectionPage',
                 '@id': url + '#collection', 'name': meta.get('crops', {}).get('title', 'دليل المحاصيل'),
                 'description': meta.get('crops', {}).get('desc', ''),
                 'url': url, 'inLanguage': 'ar', 'isPartOf': {'@id': BASE + '#website'},
                 'mainEntity': {'@type': 'ItemList', 'name': 'محاصيل الدليل',
                                'numberOfItems': len(items),
                                'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'name': n, 'url': u}
                                                    for i, (n, u) in enumerate(items)]}},
                crumb_ld([('الرئيسية', BASE), ('دليل المحاصيل', url)])])
            names = dict(crop_items)
            missing = [s for s, _ in crop_items if s not in {x[:-5] for x in crop_links_in(html)}]
            if missing and 'محاصيل تانية في الدليل' not in html:
                html = add_missing_crop_links(html, missing, names)
        elif name == 'amrad.html':
            html = link_index_from_amrad(html)
            items = [(label, page_url(s + '.html')) for s, label in disease_items]
            html = strip_managed_ld(html, {'CollectionPage', 'ItemList', 'BreadcrumbList'})
            html = add_ld(html, [
                {'@context': 'https://schema.org', '@type': 'CollectionPage',
                 '@id': url + '#collection', 'name': meta.get('amrad', {}).get('title', 'أمراض المحاصيل'),
                 'description': meta.get('amrad', {}).get('desc', ''),
                 'url': url, 'inLanguage': 'ar', 'isPartOf': {'@id': BASE + '#website'},
                 'mainEntity': {'@type': 'ItemList', 'name': 'أمراض المحاصيل',
                                'numberOfItems': len(items),
                                'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'name': n, 'url': u}
                                                    for i, (n, u) in enumerate(items)]}},
                crumb_ld([('الرئيسية', BASE), ('أمراض المحاصيل', url)])])
        elif name.startswith('crop-') and m:
            crop_ar = m.get('h1') or h1_text(html)
            html = strip_managed_ld(html, {'Article', 'BreadcrumbList'})
            html = add_ld(html, [
                article_ld(name, m, crop_ar),
                crumb_ld([('الرئيسية', BASE), ('دليل المحاصيل', BASE + 'crops.html'), (crop_ar, url)])])

        if html != before:
            with io.open(os.path.join(root, name), 'w', encoding='utf-8') as fh:
                fh.write(html)
            changed += 1

    made = build_disease_index(root)
    if made:
        print('seo: فهرس الأمراض %d مرض/آفة' % made)
    print('seo: %d/%d صفحات اتظبطت' % (changed, len(pages)))




# ---------------------------------------------------------------- فهرس الأمراض الثابت

INDEX_PAGE = 'amrad-index.html'
KIND_AR = {'fungal': 'مرض فطري', 'bacterial': 'مرض بكتيري', 'viral': 'مرض فيروسي',
           'nematode': 'نيماتودا', 'insect': 'آفة حشرية', 'mite': 'أكاروس',
           'weed': 'حشائش', 'other': 'أخرى'}

INDEX_CSS = """
*{box-sizing:border-box}
body{margin:0;background:#F7F4EC;color:#0B2E22;font-family:Cairo,'Rubik',system-ui,-apple-system,'Segoe UI',Tahoma,sans-serif;line-height:1.7}
a{color:inherit}
.w{max-width:1000px;margin:0 auto;padding:0 16px}
header{background:#0B2E22;color:#F4E4B6;padding:16px 0 18px}
.brand{display:flex;align-items:center;gap:8px;font-weight:900;font-size:15px}
.brand i{width:26px;height:26px;border-radius:8px;background:#C8A24A;display:inline-block}
h1{font-size:23px;margin:12px 0 6px}
.sub{margin:0;font-size:13.5px;opacity:.9}
.nav{display:flex;gap:8px;flex-wrap:wrap;margin-top:14px}
.nav a{font-size:12.5px;font-weight:800;text-decoration:none;background:rgba(255,255,255,.1);border:1px solid rgba(244,228,182,.35);border-radius:999px;padding:6px 12px}
main{padding:20px 0 40px}
.stats{display:flex;gap:8px;flex-wrap:wrap;margin:0 0 18px}
.stat{background:#fff;border:1.5px solid #E3DDCC;border-radius:12px;padding:8px 12px;font-size:12.5px;font-weight:800}
.stat b{font-size:15px;color:#0B2E22}
.jump{margin:0 0 22px;font-size:12.5px;font-weight:800;color:#5D6F64}
.jump a{display:inline-block;text-decoration:none;background:#fff;border:1.5px solid #E3DDCC;border-radius:999px;padding:4px 10px;margin:0 0 6px 6px}
section.crop{background:#fff;border:1.5px solid #E3DDCC;border-radius:16px;padding:14px 16px;margin:0 0 12px}
section.crop h2{font-size:16px;margin:0 0 8px;display:flex;align-items:center;gap:8px;flex-wrap:wrap}
section.crop h2 a{text-decoration:none;color:#0B2E22}
section.crop h2 .n{font-size:11.5px;font-weight:800;color:#5D6F64;background:#EEF3EA;border-radius:999px;padding:2px 9px}
ul.d{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:1fr;gap:2px 14px}
@media(min-width:720px){ul.d{grid-template-columns:1fr 1fr}}
ul.d li{font-size:13.5px;padding:2px 0}
ul.d a{text-decoration:none;border-bottom:1px dotted #C9D8BE}
ul.d span.k{font-size:10.5px;font-weight:800;color:#2C5A48;background:#EEF3EA;border:1px solid #DBE6DB;border-radius:999px;padding:0 7px;margin-inline-start:6px}
footer{background:#0B2E22;color:#F4E4B6;padding:18px 0;font-size:12.5px;text-align:center}
footer b{color:#fff}
"""


def build_disease_index(root):
    """فهرس HTML ثابت لكل الأمراض والآفات — نص بيتفهرس ولينكات داخلية لصفحات المحاصيل."""
    data_dir = os.path.join(root, 'data')
    amrad_dir = os.path.join(data_dir, 'amrad')
    if not os.path.isdir(amrad_dir):
        return 0
    crops_meta = {}
    crops_path = os.path.join(data_dir, 'crops.json')
    if os.path.exists(crops_path):
        for c in json.load(io.open(crops_path, encoding='utf-8')):
            crops_meta[c['key']] = c.get('name') or c['key']
    groups = []
    total = 0
    for fn in sorted(os.listdir(amrad_dir)):
        if not fn.endswith('.json'):
            continue
        key = fn[:-5]
        try:
            entries = json.load(io.open(os.path.join(amrad_dir, fn), encoding='utf-8'))
        except Exception:
            continue
        if not isinstance(entries, list):
            continue
        items, seen = [], set()
        for e in entries:
            if not isinstance(e, dict):
                continue
            name = (e.get('name') or '').strip()
            if not name or name in seen:
                continue
            seen.add(name)
            items.append((name, KIND_AR.get(e.get('sec'), e.get('kind') or '')))
        if not items:
            continue
        crop_ar = crops_meta.get(key) or (entries[0].get('crop') or key)
        page = 'crop-%s.html' % key
        if not os.path.exists(os.path.join(root, page)):
            continue
        groups.append((crop_ar, page, key, items))
        total += len(items)
    if not groups:
        return 0
    groups.sort(key=lambda g: g[0])
    jump = ''.join('<a href="#c-%s">%s</a>' % (esc(g[2]), esc(g[0])) for g in groups)
    blocks = []
    for crop_ar, page, key, items in groups:
        lis = ''.join('<li><a href="%s">%s</a>%s</li>'
                      % (page, esc(n), ('<span class="k">%s</span>' % esc(k)) if k else '')
                      for n, k in items)
        blocks.append('<section class="crop" id="c-%s"><h2><a href="%s">%s</a>'
                      '<span class="n">%s</span></h2><ul class="d">%s</ul></section>'
                      % (esc(key), page, esc(crop_ar), ar_num(len(items)), lis))
    title = 'فهرس أمراض وآفات المحاصيل — كل مرض بمحصوله | اجرو تيك'
    desc = ('فهرس كامل لأمراض وآفات المحاصيل في مصر: %s مرض وآفة على %s محصولًا، مرتبين بالمحصول، '
            'ولينك مباشر لصفحة كل محصول فيها الأعراض والمكافحة والمستحضر المسجّل بالمعدل.' % (ar_num(total), ar_num(len(groups))))
    ld = [
        {'@context': 'https://schema.org', '@type': 'CollectionPage', '@id': BASE + INDEX_PAGE + '#collection',
         'name': title, 'description': desc, 'url': BASE + INDEX_PAGE, 'inLanguage': 'ar',
         'isPartOf': {'@id': BASE + '#website'},
         'mainEntity': {'@type': 'ItemList', 'name': 'فهرس الأمراض بالمحصول',
                        'numberOfItems': len(groups),
                        'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'name': g[0],
                                             'url': BASE + g[1]} for i, g in enumerate(groups)]}},
        crumb_ld([('الرئيسية', BASE), ('أمراض المحاصيل', BASE + 'amrad.html'), ('فهرس الأمراض', BASE + INDEX_PAGE)]),
    ]
    html = ('<!DOCTYPE html>\n<html lang="ar" dir="rtl">\n<head>\n<meta charset="utf-8">\n'
            '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
            '<title>%s</title>\n<meta name="description" content="%s">\n'
            '<link rel="canonical" href="%s">\n'
            '<meta name="robots" content="%s">\n'
            '<meta property="og:type" content="website">\n'
            '<meta property="og:site_name" content="%s">\n'
            '<meta property="og:title" content="%s">\n'
            '<meta property="og:description" content="%s">\n'
            '<meta property="og:url" content="%s">\n'
            '<meta property="og:image" content="%s">\n'
            '<meta name="twitter:card" content="summary_large_image">\n'
            '<link rel="manifest" href="/agrotech-diagnose/manifest.json?v=570">\n'
            '<link rel="icon" href="/agrotech-diagnose/favicon-2026.ico?v=570" sizes="any">\n'
            '<link rel="stylesheet" href="fonts/cairo.css">\n'
            '<style>%s</style>\n%s\n</head>\n<body>\n'
            '<header><div class="w"><div class="brand"><i></i>اجرو تيك جروب</div>'
            '<h1>فهرس أمراض وآفات المحاصيل</h1>'
            '<p class="sub">كل مرض وآفة في الموقع، مرتبين بالمحصول — دوس على اسم المحصول تفتح صفحته بالأعراض والمكافحة وبرنامج الرش.</p>'
            '<div class="nav"><a href="index.html">الرئيسية</a><a href="crops.html">دليل المحاصيل</a>'
            '<a href="amrad.html">بحث بالمرض</a><a href="search.html">بحث</a></div></div></header>\n'
            '<main><div class="w">'
            '<div class="stats"><div class="stat"><b>%s</b> مرض وآفة</div>'
            '<div class="stat"><b>%s</b> محصول</div></div>'
            '<p class="jump">روح للمحصول: %s</p>'
            '%s'
            '</div></main>\n'
            '<footer><div class="w">اجرو تيك جروب — <b>م. كريم ربيع</b>، مهندس مكافحة آفات</div></footer>\n'
            '</body>\n</html>\n'
            % (esc(title), esc(desc), BASE + INDEX_PAGE, ROBOTS, SITE_NAME, esc(title), esc(desc),
               BASE + INDEX_PAGE, OG_IMAGE, INDEX_CSS,
               '\n'.join('<script type="application/ld+json">%s</script>'
                         % json.dumps(o, ensure_ascii=False, separators=(',', ':')) for o in ld),
               ar_num(total), ar_num(len(groups)), jump, '\n'.join(blocks)))
    with io.open(os.path.join(root, INDEX_PAGE), 'w', encoding='utf-8') as fh:
        fh.write(html)
    return total


def ar_num(n):
    return str(n).translate(str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩'))


def link_index_from_amrad(html):
    """لينك ظاهر لفهرس الأمراض من صفحة «بحث بالمرض» عشان الصفحة مش تبقى يتيمة."""
    if INDEX_PAGE in html:
        return html
    block = ('<div style="max-width:1100px;margin:0 auto;padding:10px 14px 0">'
             '<a href="%s" style="display:inline-flex;align-items:center;gap:6px;text-decoration:none;'
             'font-size:12.5px;font-weight:800;color:#0B2E22;background:#F4E4B6;border:1px solid #C8A24A;'
             'border-radius:999px;padding:6px 13px">فهرس كل الأمراض بالمحصول</a></div>'
             % INDEX_PAGE)
    m = re.search(r'<main\b[^>]*>', html)
    if m:
        return html[:m.end()] + block + html[m.end():]
    return html.replace('<body', '<body', 1)


if __name__ == '__main__':
    main()
