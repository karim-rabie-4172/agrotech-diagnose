#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""width/height لكل صورة في الموقع (منع القفزة في التصميم CLS + أداء).

بيقرا المقاسات من data/img-widths.json (بيتبني من ملفات الصور نفسها في البناء)،
ولو الصورة مش موجودة فيه بيقرا الهيدر بتاعها مباشرة (JPEG/PNG/WebP/GIF) من غير مكتبات.
مش بيلمس أي صورة ليها المقاسين، ومش بيغيّر الستايل ولا الترتيب.

Idempotent.
Usage: python3 _add_img_dims.py [root]
"""
import glob
import io
import json
import os
import re
import struct
import sys

IMG_RE = re.compile(r'<img\b[^>]*>', re.I)
ATTR_W = re.compile(r'\bwidth\s*=\s*["\']?([^"\'\s>]+)', re.I)
ATTR_H = re.compile(r'\bheight\s*=\s*["\']?([^"\'\s>]+)', re.I)
SRC_RE = re.compile(r'\bsrc\s*=\s*["\']([^"\']+)["\']', re.I)
SRCSET_RE = re.compile(r'\bsrcset\s*=\s*["\']([^"\']+)["\']', re.I)


def header_dims(path):
    """(w,h) من هيدر الصورة، من غير أي مكتبة خارجية."""
    try:
        with open(path, 'rb') as fh:
            head = fh.read(32)
            if head[:8] == b'\x89PNG\r\n\x1a\n':
                w, h = struct.unpack('>II', head[16:24])
                return w, h
            if head[:6] in (b'GIF87a', b'GIF89a'):
                w, h = struct.unpack('<HH', head[6:10])
                return w, h
            if head[:2] == b'\xff\xd8':
                fh.seek(2)
                while True:
                    b = fh.read(1)
                    while b and b != b'\xff':
                        b = fh.read(1)
                    while b == b'\xff':
                        b = fh.read(1)
                    if not b:
                        return None
                    marker = b[0]
                    seg = fh.read(2)
                    if len(seg) < 2:
                        return None
                    ln = struct.unpack('>H', seg)[0]
                    if marker in (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF):
                        data = fh.read(5)
                        h, w = struct.unpack('>HH', data[1:5])
                        return w, h
                    fh.seek(ln - 2, 1)
            if head[:4] == b'RIFF' and head[8:12] == b'WEBP':
                fh.seek(12)
                chunk = fh.read(18)
                if chunk[:4] == b'VP8X':
                    w = 1 + int.from_bytes(chunk[12:15], 'little')
                    h = 1 + int.from_bytes(chunk[15:18], 'little')
                    return w, h
                if chunk[:4] == b'VP8L':
                    b0, b1, b2, b3 = chunk[9], chunk[10], chunk[11], chunk[12]
                    w = 1 + (((b1 & 0x3F) << 8) | b0)
                    h = 1 + (((b3 & 0x0F) << 10) | (b2 << 2) | ((b1 & 0xC0) >> 6))
                    return w, h
                if chunk[:4] == b'VP8 ':
                    fh.seek(26)
                    d = fh.read(4)
                    if len(d) == 4:
                        w, h = struct.unpack('<HH', d)
                        return w & 0x3FFF, h & 0x3FFF
    except Exception:
        return None
    return None


def main():
    root = sys.argv[1] if len(sys.argv) > 1 else '.'
    os.chdir(root)
    widths = {}
    p = 'data/img-widths.json'
    if os.path.exists(p):
        try:
            widths = json.load(io.open(p, encoding='utf-8'))
        except Exception:
            widths = {}
    cache = {}
    pages = sorted(glob.glob('*.html')) + sorted(glob.glob('*/**.html'))
    touched_imgs = touched_pages = 0
    for page in pages:
        if page.startswith(('_site/', 'node_modules/', '.git/', 'scripts/')):
            continue
        try:
            html = io.open(page, encoding='utf-8', errors='ignore').read()
        except Exception:
            continue
        if '<img' not in html:
            continue
        changed = [0]

        def dims_for(src, srcset):
            cands = []
            if src and not src.startswith(('http', 'data:', '//', '#')):
                cands.append(src)
            for part in (srcset or '').split(','):
                u = part.strip().split(' ')[0]
                if u and not u.startswith(('http', 'data:', '//')):
                    cands.append(u)
            best = None
            for c in cands:
                c = c.split('?')[0].split('#')[0]
                c = c[2:] if c.startswith('./') else c
                c = c.lstrip('/')
                if c.startswith('agrotech-diagnose/'):
                    c = c[len('agrotech-diagnose/'):]
                if c in widths:
                    w, h = widths[c]
                    if best is None or w > best[0]:
                        best = (w, h)
                    continue
                if c not in cache:
                    cache[c] = header_dims(c) if os.path.exists(c) else None
                d = cache[c]
                if d and (best is None or d[0] > best[0]):
                    best = d
            return best

        def fix(m):
            tag = m.group(0)
            wm = ATTR_W.search(tag)
            hm = ATTR_H.search(tag)
            if wm and hm:
                return tag
            if wm and '%' in wm.group(1):
                return tag
            src = SRC_RE.search(tag)
            srcset = SRCSET_RE.search(tag)
            if not src and not srcset:
                return tag
            d = dims_for(src.group(1) if src else '', srcset.group(1) if srcset else '')
            if not d:
                return tag
            w, h = d
            extra = ''
            if not wm:
                extra += ' width="%d"' % w
            if not hm:
                extra += ' height="%d"' % h
            if not extra:
                return tag
            changed[0] += 1
            end = '/>' if tag.rstrip().endswith('/>') else '>'
            body = tag.rstrip()
            body = body[:-2] if body.endswith('/>') else body[:-1]
            return body + extra + end

        new = IMG_RE.sub(fix, html)
        if changed[0]:
            io.open(page, 'w', encoding='utf-8').write(new)
            touched_pages += 1
            touched_imgs += changed[0]
    print('img dims added:', touched_imgs, 'pages:', touched_pages)


if __name__ == '__main__':
    main()
