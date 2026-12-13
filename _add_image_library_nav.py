# -*- coding: utf-8 -*-
"""يحط لينكات مكتبة الصور (images.html) في الموقع كله — idempotent.

١) لينك «مكتبة الصور» جنب «المعرض» في الهيدر (وفي صفحات المحاصيل جنب «نقص العناصر»).
٢) بلوك دعوة قبل الفوتر في صفحات المحاصيل (يفلتر على المحصول نفسه) وفي صفحة نقص العناصر.
٣) بلوك دعوة في صفحات المعارض والفهارس.
٤) إضافة الصفحتين للـ sitemap.

التشغيل: python3 _add_image_library_nav.py
"""
import glob
import io
import json
import os
import re

ROOT = os.path.dirname(os.path.abspath(__file__)) or '.'
LIB = 'images.html'
LIB_V = 'images.html?v=568'
MARK = 'data-lib-cta'

CROPS = {c['key']: c['name'] for c in json.load(open(os.path.join(ROOT, 'data', 'crops.json'), encoding='utf-8'))}

GALLERY_LINK = '<a class="nav-cta" href="gallery.html?v=567">المعرض</a>'
GALLERY_LINK_NEW = GALLERY_LINK + '\n      <a class="nav-cta" href="%s">مكتبة الصور</a>' % LIB_V
DEF_RE = re.compile(r'(<a href="deficiency\.html\?v=567"[^>]*>نقص العناصر</a>)')
DEF_NEW = r'\1<a href="%s">مكتبة الصور</a>' % LIB_V


def cta(href, text, sub=''):
    return (
        '<div class="wrap" %s style="margin:18px auto 24px;max-width:1000px;padding:0 14px">'
        '<a href="%s" style="display:block;background:#0b2e22;color:#f4e4b6;text-decoration:none;'
        'border-radius:16px;padding:15px 18px;font-weight:900;font-size:14.5px;line-height:1.8">'
        '%s<span style="display:block;color:#c9d8cb;font-weight:600;font-size:12px;margin-top:3px">%s</span>'
        '</a></div>' % (MARK, href, text, sub))


def patch_html():
    nav1 = nav2 = cta_n = 0
    for fn in sorted(glob.glob(os.path.join(ROOT, '*.html'))):
        base = os.path.basename(fn)
        if base.startswith('_') or base in ('images.html', 'images-2.html'):
            continue
        s = io.open(fn, encoding='utf-8').read()
        orig = s
        if GALLERY_LINK in s and LIB_V not in s.split('</header>')[0]:
            s = s.replace(GALLERY_LINK, GALLERY_LINK_NEW, 1)
            nav1 += 1
        elif LIB_V not in s.split('</header>')[0] and DEF_RE.search(s.split('</header>')[0] if '</header>' in s else s):
            head = s.split('</header>')[0] if '</header>' in s else s
            new_head = DEF_RE.sub(DEF_NEW, head, count=1)
            if new_head != head:
                s = new_head + s[len(head):]
                nav2 += 1
        # بلوك دعوة
        if MARK not in s and '</footer>' in s:
            m = re.match(r'^crop-(.+)\.html$', base)
            if m and m.group(1) in CROPS:
                key = m.group(1)
                block = cta('%s?crop=%s' % (LIB, key),
                            'كل صور %s من المراجع — مكتبة الصور' % CROPS[key],
                            'صور الأمراض والآفات ونقص العناصر اللي اتقصّت من كتب المراجع، بمصدرها ورقم صفحتها')
            elif base == 'deficiency.html':
                block = cta('%s?type=def' % LIB, 'كل لوحات نقص العناصر من المراجع — مكتبة الصور',
                            'الصور المقصوصة من المراجع في مكان واحد، بمصدرها ورقم صفحتها')
            elif base in ('gallery.html', 'gallery-crops.html', 'gallery-book5.html', 'photos.html',
                          'diseases-index.html', 'library-diseases.html', 'library.html', 'nutrients.html'):
                block = cta(LIB, 'مكتبة الصور — كل لوحات المراجع في مكان واحد',
                            'فلتر بالمحصول والنوع، وكل صورة بمصدرها ورقم صفحتها')
            else:
                block = ''
            if block:
                s = s.replace('</footer>', block + '\n</footer>', 1)
                cta_n += 1
        if s != orig:
            io.open(fn, 'w', encoding='utf-8').write(s)
    print('لينك الهيدر: %d صفحة (جنب المعرض) + %d صفحة (صفحات المحاصيل) — بلوك دعوة: %d صفحة' % (nav1, nav2, cta_n))


def patch_sitemap():
    fn = os.path.join(ROOT, 'sitemap.xml')
    if not os.path.exists(fn):
        print('مفيش sitemap.xml')
        return
    s = io.open(fn, encoding='utf-8').read()
    add = ''
    for slug, pri in (('images.html', '0.9'), ('images-2.html', '0.8')):
        if slug not in s:
            add += ('  <url><loc>https://karim-rabie-4172.github.io/agrotech-diagnose/%s</loc>'
                    '<lastmod>2026-12-13</lastmod><changefreq>weekly</changefreq>'
                    '<priority>%s</priority></url>\n' % (slug, pri))
    if add:
        s = s.replace('</urlset>', add + '</urlset>')
        io.open(fn, 'w', encoding='utf-8').write(s)
    print('sitemap: %s' % ('اتضافت الصفحتين' if add else 'موجودين بالفعل'))


if __name__ == '__main__':
    patch_html()
    patch_sitemap()
