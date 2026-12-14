# -*- coding: utf-8 -*-
"""Inject the reference header/footer into every page that still carries an old site shell.
Dry-run by default; --apply writes. Excludes preview-*.html, _*.html fragments and the
«غرسة» magazine masthead pages (handled separately)."""
import re, glob, os, sys, json, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shell_parts import HEADER, FOOTER, CSS_LINK

APPLY = '--apply' in sys.argv
SKIP_PREFIX = ('preview-', '_')
MASTHEAD = ('ghersa',)
PROTECT = {'index-v2.html','irac.html','tomato-diseases.html','crops.html'}

def find_block(s, start, tag):
    pat = re.compile(r'</?%s\b[^>]*>' % tag, re.I)
    depth = 0
    for m in pat.finditer(s, start):
        if m.group(0).startswith('</'):
            depth -= 1
            if depth == 0: return m.end()
        elif m.group(0).endswith('/>'):
            continue
        else:
            depth += 1
    return -1

def old_header_span(s):
    """(start, end, kind) of the existing site header, or None."""
    b = re.search(r'<body[^>]*>', s)
    if not b: return None
    head_zone = s[b.end():b.end() + 4000]
    cands = []
    m = re.search(r'<header[^>]*>', head_zone)
    if m: cands.append((b.end() + m.start(), 'header', 'HEADER'))
    m = re.search(r'<div[^>]*class="wrap nav"[^>]*>', head_zone)
    if m: cands.append((b.end() + m.start(), 'div', 'WRAPNAV'))
    if not cands: return None
    start, tag, kind = sorted(cands)[0]
    end = find_block(s, start, tag)
    if end < 0: return None
    cls = re.match(r'<[a-z]+[^>]*class="([^"]*)"', s[start:start + 200])
    return (start, end, kind, (cls.group(1) if cls else ''))

def replace_footer(s):
    m = re.search(r'<footer(?![^>]*class="ft")[^>]*>', s)
    if not m: return s, False
    end = find_block(s, m.start(), 'footer')
    if end < 0: return s, False
    return s[:m.start()] + FOOTER + s[end:], True

def add_css(s):
    if 'shop.css' in s: return s
    m = re.search(r'</head>', s, re.I)
    if not m: return s
    return s[:m.start()] + CSS_LINK + '\n' + s[m.start():]

def add_js(s):
    if 'shell.js' in s: return s
    m = re.search(r'</body>', s, re.I)
    if not m: return s
    return s[:m.start()] + '<script src="shell.js?v=1"></script>\n' + s[m.start():]

files = sorted(f for f in glob.glob('*.html') if not os.path.basename(f).startswith(SKIP_PREFIX))
stats = collections.Counter(); log = []
for p in files:
    s = open(p, encoding='utf-8', errors='ignore').read()
    if '<body' not in s:
        stats['skipped: fragment (no <body>)'] += 1; continue
    if p in PROTECT:
        stats['skipped: صفحة بالتصميم الجديد'] += 1; continue
    if p.startswith(MASTHEAD):
        stats['skipped: ghersa masthead'] += 1; continue
    if '<header class="hd"' in s and '<footer class="ft"' in s:
        stats['already new'] += 1; continue
    span = old_header_span(s)
    if not span:
        b = re.search(r'<body[^>]*>', s)
        if not b:
            stats['skipped: no header found after <body>'] += 1; log.append(('skip-nohead', p)); continue
        # pages whose header block is missing entirely: put the reference header first in <body>
        s2 = s[:b.end()] + '\n' + HEADER + s[b.end():]
        s2, got_footer = replace_footer(s2)
        s2 = add_js(add_css(s2))
        stats['injected (missing header, inserted)'] += 1
        log.append(('ok', p))
        if APPLY: open(p, 'w', encoding='utf-8').write(s2)
        continue
    start, end, kind, cls = span
    s2 = s[:start] + HEADER + s[end:]
    s2, got_footer = replace_footer(s2)
    s2 = add_js(add_css(s2))
    stats['injected (%s: %s)' % (kind, cls or 'noclass')] += 1
    if not got_footer: stats['no <footer> to replace'] += 1
    log.append(('ok', p))
    if APPLY:
        open(p, 'w', encoding='utf-8').write(s2)
print(('APPLIED' if APPLY else 'DRY-RUN'), json.dumps(dict(stats), ensure_ascii=False, indent=1))
json.dump(log, open('/tmp/inject_log.json', 'w'), ensure_ascii=False)