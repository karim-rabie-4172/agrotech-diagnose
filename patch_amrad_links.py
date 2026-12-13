#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يضيف صفحة «أمراض المحاصيل» (amrad.html) للموقع: لينك في الهيدر + بلوك في المعرض + لينك في diseases.html.

شغّله من جذر الموقع:  python3 patch_amrad_links.py
آمن ومتكرر (لو الشغل اتعمل قبل كده مش بيكرّره).
"""
import glob, io, os, re, sys

NAV_ITEM = '<li><a href="amrad.html">أمراض المحاصيل</a></li>'
LI_PHOTOS = re.compile(r'<li><a href="photos\.html[^"]*"[^>]*>[^<]*</a></li>')

GALLERY_BLOCK = """<section id="amrad-teaser"><div class="wrap">
  <a href="amrad.html" style="display:block;text-decoration:none;color:#0b2e22;background:#fff;border:2px solid #0b2e22;border-radius:20px;padding:18px 16px;margin:0 0 18px;box-shadow:0 2px 0 rgba(11,46,34,.12)">
    <b style="display:block;font-size:20px;margin:0 0 4px">أمراض المحاصيل — فطري وبكتيري وفيروسي</b>
    <span style="display:block;color:#4a5b53;font-size:13.5px;line-height:1.7">كارت لكل مرض: صورة، أعراض، مكافحة، والمواد الفعالة المسجّلة بالجرعة. اضغط هنا.</span>
    <span style="display:flex;flex-wrap:wrap;gap:8px;margin-top:12px">
      <span style="flex:1;min-width:110px;text-align:center;background:#0b2e22;color:#fff;border-radius:12px;padding:10px 8px;font-weight:900;font-size:14px">الأمراض الفطرية</span>
      <span style="flex:1;min-width:110px;text-align:center;background:#14503a;color:#fff;border-radius:12px;padding:10px 8px;font-weight:900;font-size:14px">الأمراض البكتيرية</span>
      <span style="flex:1;min-width:110px;text-align:center;background:#c8a24a;color:#0b2e22;border-radius:12px;padding:10px 8px;font-weight:900;font-size:14px">الأمراض الفيروسية</span>
    </span>
  </a>
</div></section>
"""


def patch_headers(root):
    n = 0
    for f in glob.glob(os.path.join(root, '*.html')):
        s = io.open(f, encoding='utf-8').read()
        if 'amrad.html' in s or '<header' not in s:
            continue
        m = LI_PHOTOS.search(s)
        if not m:
            continue
        s2 = s[:m.end()] + NAV_ITEM + s[m.end():]
        io.open(f, 'w', encoding='utf-8').write(s2)
        n += 1
    return n


def patch_gallery(root):
    f = os.path.join(root, 'gallery.html')
    if not os.path.exists(f):
        return 0
    s = io.open(f, encoding='utf-8').read()
    if 'amrad-teaser' in s:
        return 0
    marker = '<section><div class="wrap">\n  <div class="gal-chips" id="g-groups"></div>'
    if marker in s:
        s = s.replace(marker, GALLERY_BLOCK + marker, 1)
    else:
        i = s.find('<section><div class="wrap">')
        if i < 0:
            return 0
        s = s[:i] + GALLERY_BLOCK + s[i:]
    io.open(f, 'w', encoding='utf-8').write(s)
    return 1


def patch_crop_page(root, frag_path, key):
    fid = 'amrad-crop-' + key
    f = os.path.join(root, 'crop-%s.html' % key)
    if not os.path.exists(f) or not os.path.exists(frag_path):
        return 0
    s = io.open(f, encoding='utf-8').read()
    if fid in s:
        return 0
    frag = io.open(frag_path, encoding='utf-8').read()
    marker = '<!-- def-block:crop-deficiency -->'
    if marker in s:
        i = s.index(marker)
        s = s[:i] + frag + s[i:]
    else:
        i = s.find('<details class="t-fold" open>')
        if i < 0:
            i = s.find('<section class="t-sec" id="symptoms">')
        if i < 0:
            return 0
        s = s[:i] + frag + s[i:]
    nav = '<nav class="t-nav">'
    if nav in s and 'href="#%s"' % fid not in s:
        s = s.replace(nav, nav + '<a href="#%s" style="color:#0b2e22;font-weight:900">الأمراض</a>' % fid, 1)
    io.open(f, 'w', encoding='utf-8').write(s)
    return 1


def patch_diseases(root):
    f = os.path.join(root, 'diseases.html')
    if not os.path.exists(f):
        return 0
    s = io.open(f, encoding='utf-8').read()
    if 'amrad.html' in s:
        return 0
    for anchor in ('<a href="symptoms.html?v=567">دليل الأعراض</a>', '<a href="fungal.html">الأمراض الفطرية</a>'):
        if anchor in s:
            s = s.replace(anchor, '<a href="amrad.html">أمراض المحاصيل</a>\n    ' + anchor, 1)
            io.open(f, 'w', encoding='utf-8').write(s)
            return 1
    return 0


if __name__ == '__main__':
    root = sys.argv[1] if len(sys.argv) > 1 else '.'
    a = patch_headers(root)
    b = patch_gallery(root)
    c = patch_diseases(root)
    here = os.path.dirname(os.path.abspath(__file__))
    done = []
    for frag in sorted(glob.glob(os.path.join(here, 'amrad-crop-*.html'))):
        key = os.path.basename(frag)[len('amrad-crop-'):-len('.html')]
        if patch_crop_page(root, frag, key):
            done.append(key)
    print('هيدر: %d صفحة | المعرض: %s | diseases.html: %s | صفحات المحاصيل: %s' % (
        a, 'تم' if b else 'متخطي', 'تم' if c else 'متخطي', '، '.join(done) if done else 'متخطي'))
