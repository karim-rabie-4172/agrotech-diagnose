#!/usr/bin/env python3
"""Rewrite internal .html links to the clean URLs Cloudflare Pages serves."""
import os
import re

HREF = re.compile(r'href="([^"]+)"')
SKIP_PREFIX = ('http://', 'https://', 'mailto:', 'tel:', '#', 'javascript:',
               'data:', 'sms:', 'whatsapp:', '//')

changed_files = 0
changed_links = 0
missing = 0
for root, _dirs, names in os.walk('.'):
    if root.startswith('./.git'):
        continue
    for name in names:
        if not name.endswith('.html'):
            continue
        path = os.path.join(root, name)
        html = open(path, encoding='utf-8', errors='ignore').read()

        def repl(m):
            global changed_links, missing
            url = m.group(1)
            if url.startswith(SKIP_PREFIX) or '.html' not in url:
                return m.group(0)
            tail = ''
            for sep in ('?', '#'):
                i = url.find(sep)
                if i != -1:
                    tail = url[i:]
                    url = url[:i]
                    break
            if not url.endswith('.html'):
                return m.group(0)
            target = os.path.normpath(os.path.join(root, url))
            if not os.path.exists(target):
                missing += 1
                return m.group(0)
            clean = os.path.relpath(target, '.')
            clean = clean[:-5]
            if clean == 'index':
                clean = ''
            if clean.startswith('..'):
                return m.group(0)
            changed_links += 1
            return 'href="/%s%s"' % (clean, tail)

        new = HREF.sub(repl, html)
        if new != html:
            open(path, 'w', encoding='utf-8').write(new)
            changed_files += 1

print('files changed=%d links changed=%d missing targets=%d' % (changed_files, changed_links, missing))
