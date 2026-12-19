#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ربط داخلي: المحصول <-> صفحات أمراضه <-> دليل المواد الفعالة.

- كل صفحة محصول بتاخد بلوك صغير في آخر قسم الأمراض: لينكات لصفحات الأمراض المستقلة
  اللي ليها صفحة، ولينكات لأشهر المواد الفعالة اللي في جداول الصفحة نفسها (actives.html?a=).
- صفحات المجاميع (FRAC/IRAC/HRAC): أسماء المواد الفعالة بقت لينكات لدليل المواد الفعالة.
- صفحات المعرض: لينك لصفحة المحصول.

مفيش تغيير في التصميم: نفس الخطوط والألوان، سطور نص عادية في نفس مكان المحتوى.
Idempotent: البلوك متحدد بماركرز وبيتبني من الأول كل مرة.
Usage: python3 _seo_links.py [root]
"""
import glob
import html as htmlmod
import io
import os
import re
import sys
import json
import urllib.parse

START = '<!-- seo-links:start -->'
END = '<!-- seo-links:end -->'


def h1_of(s):
    m = re.search(r'<h1[^>]*>(.*?)</h1>', s, re.S)
    if not m:
        return ''
    t = re.sub(r'<[^>]+>', '', m.group(1))
    return re.sub(r'\s+', ' ', t).strip()


def crop_of(s):
    m = re.search(r'href="crop-([a-z0-9-]+)\.html', s)
    return m.group(1) if m else ''


def load_names(root):
    names = {}
    p = os.path.join(root, 'data/crop-counts.json')
    if os.path.exists(p):
        try:
            d = json.load(io.open(p, encoding='utf-8'))
            for k, v in d.items():
                if isinstance(v, dict) and v.get('name'):
                    names[k] = v['name']
        except Exception:
            pass
    return names


def main():
    root = sys.argv[1] if len(sys.argv) > 1 else '.'
    os.chdir(root)
    names = load_names(root)

    # خريطة: المحصول -> صفحات أمراضه
    by_crop = {}
    for f in sorted(glob.glob('disease-*.html')):
        if f.endswith('-photos.html'):
            continue
        s = io.open(f, encoding='utf-8', errors='ignore').read()
        crop = crop_of(s)
        name = h1_of(s)
        if crop and name:
            by_crop.setdefault(crop, []).append((f, name))

    crop_pages = sorted(glob.glob('crop-*.html'))
    crop_pages = [p for p in crop_pages if os.path.basename(p)[5:-5] in by_crop]

    added = 0
    for page in crop_pages:
        slug = os.path.basename(page)[5:-5]
        s = io.open(page, encoding='utf-8', errors='ignore').read()
        # شيل البلوك القديم لو موجود
        s = re.sub(re.escape(START) + r'.*?' + re.escape(END), '', s, flags=re.S)
        marker = '<!-- amrad-crop-%s:end -->' % slug
        if marker not in s:
            continue
        dis = by_crop[slug]
        seen = set()
        uniq = []
        for f, n in dis:
            if n in seen:
                continue
            seen.add(n)
            uniq.append((f, n))
        crop_name_txt = names.get(slug, slug)

        def short_name(n):
            for sep in (' في ', ' على '):
                k = n.rfind(sep)
                if k > 3 and crop_name_txt in n[k:]:
                    return n[:k].strip()
            return n

        links = ' · '.join('<a href="%s">%s</a>' % (f, htmlmod.escape(short_name(n))) for f, n in uniq[:14])
        # المواد الفعالة اللي في جداول الصفحة نفسها
        actives = []
        for a in re.findall(r'data-l="المادة الفعالة"[^>]*>([^<]{2,80})<', s):
            a = htmlmod.unescape(a).strip()
            if a and a not in actives and '+' not in a:
                actives.append(a)
            if len(actives) >= 8:
                break
        act_links = ' · '.join(
            '<a href="actives.html?a=%s">%s</a>' % (urllib.parse.quote(a), htmlmod.escape(a)) for a in actives)
        block = ['<div class="w" id="seo-links" style="margin:14px 0 6px">']
        crop_name = names.get(slug, slug)
        block.append('<p style="font-weight:900;margin:0 0 6px;color:#0b2e22">صفحة مستقلة لكل مرض في %s</p>'
                     % htmlmod.escape(crop_name))
        block.append('<p style="margin:0 0 10px;line-height:2;font-size:15px">%s</p>' % links)
        if act_links:
            block.append('<p style="font-weight:900;margin:0 0 6px;color:#0b2e22">شوف الأسماء التجارية لكل مادة فعالة</p>')
            block.append('<p style="margin:0;line-height:2;font-size:15px">%s</p>' % act_links)
        block.append('</div>')
        payload = START + ''.join(block) + END
        s = s.replace(marker, marker + payload, 1)
        io.open(page, 'w', encoding='utf-8').write(s)
        added += 1

    # المجاميع: أسماء المواد الفعالة بقت لينكات
    groups = 0
    for page in sorted(glob.glob('group-*.html')):
        s = io.open(page, encoding='utf-8', errors='ignore').read()
        m = re.search(r'(<h2>المواد الفعالة[^<]*</h2><div class="chips">)(.*?)(</div>)', s, re.S)
        if not m or 'actives.html?a=' in m.group(2):
            continue
        inner = m.group(2)

        def wrap(mm):
            name = mm.group(1)
            return '<span><a href="actives.html?a=%s">%s</a></span>' % (urllib.parse.quote(htmlmod.unescape(name)), name)

        new_inner = re.sub(r'<span>([^<]{2,80})</span>', wrap, inner)
        if new_inner != inner:
            s = s[:m.start(2)] + new_inner + s[m.end(2):]
            io.open(page, 'w', encoding='utf-8').write(s)
            groups += 1

    # المعرض: لينك لصفحة المحصول
    gal = 0
    for page in sorted(glob.glob('gallery-*.html')):
        slug = os.path.basename(page)[8:-5]
        crop_page = 'crop-%s.html' % slug
        if not os.path.exists(crop_page):
            continue
        s = io.open(page, encoding='utf-8', errors='ignore').read()
        if crop_page + '"' in s:
            continue
        anchor = re.search(r'(<a href="gallery\.html[^"]*"[^>]*>← فهرس المعرض</a>)</div>', s)
        if not anchor:
            continue
        extra = ('<a href="%s" style="display:inline-block;background:#14503a;color:#fff;text-decoration:none;'
                 'padding:9px 16px;border-radius:10px;font-size:14px;margin-inline-start:8px">دليل المحصول كامل</a>'
                 % crop_page)
        s = s[:anchor.end(1)] + extra + s[anchor.end(1):]
        io.open(page, 'w', encoding='utf-8').write(s)
        gal += 1

    print('crop pages linked:', added, '| group pages linked:', groups, '| gallery linked:', gal)


if __name__ == '__main__':
    main()
