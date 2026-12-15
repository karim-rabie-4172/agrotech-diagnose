# -*- coding: utf-8 -*-
"""Add a soft pill "page index" row at the top of every page.
Each pill jumps to a section of the same page. Idempotent.
Usage: python3 _add_page_toc.py [root_dir]  (default: .)
"""
import io, os, re, sys, html

ROOT = sys.argv[1] if len(sys.argv) > 1 else '.'
SKIP_NAMES = {'offline.html', '404.html'}
SKIP_PREFIX = ('_', 'index_prev_design', 'crop-preview', 'gallery-old')
MAX_PILLS = 10

# تسميات معروفة لأقسام صفحات المحاصيل
LABELS = {
    'cropdata': 'بيانات المحصول',
    'symptoms': 'الأعراض والأمراض',
    'gallery': 'معرض الصور',
    'deficiency': 'نقص العناصر',
    'cycle': 'دورة الحياة',
    'program': 'برنامج المكافحة',
    'calc': 'حاسبة الرش',
    'check': 'افحص محصولك',
    'contact': 'تواصل',
}

CSS = """
/* pgtoc: صف أزرار فهرس الصفحة */
.pgtoc{--pgtoc-ln:#E3E9DC;--pgtoc-ink:#2A5C2C;display:flex;gap:8px;overflow-x:auto;padding:10px 16px;margin:0 auto 6px;max-width:1180px;scrollbar-width:none;-webkit-overflow-scrolling:touch}
.pgtoc::-webkit-scrollbar{display:none}
.pgtoc a{flex:0 0 auto;display:inline-flex;align-items:center;gap:6px;padding:7px 14px;border:1px solid var(--pgtoc-ln);border-radius:999px;background:#fff;color:var(--pgtoc-ink);font-size:13px;font-weight:700;line-height:1.4;text-decoration:none;white-space:nowrap;transition:background .18s,border-color .18s,color .18s}
.pgtoc a::before{content:"";width:5px;height:5px;border-radius:50%;background:#E8710A;opacity:.55}
.pgtoc a:hover,.pgtoc a:focus-visible{background:#F4F9EE;border-color:#C9D8BE;color:#1E4620;outline:none}
html{scroll-behavior:smooth}
[id]{scroll-margin-top:88px}
@media(max-width:600px){.pgtoc{padding:8px 12px;gap:7px}.pgtoc a{font-size:12.5px;padding:6px 12px}}
@media print{.pgtoc{display:none}}
"""

TAG_RE = re.compile(r'<[^>]+>')
WS_RE = re.compile(r'\s+')


def clean(s):
    s = TAG_RE.sub(' ', s)
    s = html.unescape(s)
    return WS_RE.sub(' ', s).strip()


def slug(s, used):
    base = re.sub(r'[^a-z0-9\u0600-\u06FF]+', '-', s.lower()).strip('-')
    base = base or 'sec'
    base = base[:40]
    cand, i = base, 2
    while cand in used:
        cand = '%s-%d' % (base, i)
        i += 1
    used.add(cand)
    return cand


def collect(body, used):
    """Return list of (id, label) landmarks inside the page body."""
    out = []
    # 1) sections/divs that already carry an id and a heading
    for m in re.finditer(r'<(section|article)\b([^>]*)>', body):
        attrs = m.group(2)
        mid = re.search(r'id="([^"]+)"', attrs)
        if not mid:
            continue
        sid = mid.group(1)
        if sid.startswith(('ag-', 'wx-', 'splash')):
            continue
        tail = body[m.end():m.end() + 4000]
        label = ''
        if sid in LABELS:
            label = LABELS[sid]
        elif re.match(r'weeds-', sid):
            label = 'الحشائش'
        if not label:
            h = re.search(r'<h[1-4][^>]*>(.*?)</h[1-4]>', tail, re.S) or \
                re.search(r'<summary[^>]*>(.*?)</summary>', tail, re.S)
            if not h:
                continue
            label = clean(h.group(1))
            label = re.sub(r'^[\u0660-\u0669\d]+\s*', '', label)
        if 2 <= len(label) <= 48:
            used.add(sid)
            out.append((sid, label))
    # 2) plain headings h2 (fallback h3) without an id
    heads = list(re.finditer(r'<h2\b([^>]*)>(.*?)</h2>', body, re.S))
    if len(heads) < 2:
        heads = list(re.finditer(r'<h3\b([^>]*)>(.*?)</h3>', body, re.S))
    for m in heads:
        attrs, inner = m.group(1), m.group(2)
        label = clean(inner)
        if not (2 <= len(label) <= 48):
            continue
        mid = re.search(r'id="([^"]+)"', attrs)
        out.append(('@' + m.group(0), label) if not mid else (mid.group(1), label))
    # de-dup by label
    seen, res = set(), []
    for sid, label in out:
        key = label.strip()
        if key in seen:
            continue
        seen.add(key)
        res.append((sid, label))
    return res[:MAX_PILLS]


def add_ids(body, items, used):
    """Give an id to every landmark that lacks one; return list of (id,label)."""
    final = []
    for sid, label in items:
        if sid.startswith('@'):
            raw = sid[1:]
            new_id = slug(label, used)
            tagged = raw.replace('<h2', '<h2 id="%s"' % new_id, 1).replace('<h3', '<h3 id="%s"' % new_id, 1)
            if body.count(raw) != 1:
                continue
            body = body.replace(raw, tagged, 1)
            final.append((new_id, label))
        else:
            final.append((sid, label))
    return body, final


def process(path):
    try:
        t = io.open(path, encoding='utf-8').read()
    except Exception:
        return None
    if 'class="pgtoc"' in t or '<body' not in t:
        return None
    if '</header>' not in t:
        return None
    body_start = t.find('<body')
    head_end = t.find('</head>')
    body = t[body_start:]
    used = set()
    items = collect(body, used)
    if len(items) < 2:
        return 0
    body, final = add_ids(body, items, used)
    if len(final) < 2:
        return 0
    nav = ['<nav class="pgtoc" aria-label="أقسام الصفحة">']
    for sid, label in final:
        nav.append('<a href="#%s">%s</a>' % (sid, html.escape(label)))
    nav.append('</nav>')
    navhtml = ''.join(nav)
    idx = body.find('</header>') + len('</header>')
    body = body[:idx] + navhtml + body[idx:]
    t = t[:body_start] + body
    if 'pgtoc{' not in t:
        style = '<style>%s</style>' % CSS
        t = t[:head_end] + style + t[head_end:]
    io.open(path, 'w', encoding='utf-8').write(t)
    return len(final)


def main():
    total = ok = 0
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = [d for d in dirnames if d not in ('.git', '_site', 'node_modules', 'scripts', '_queue')]
        for fn in sorted(filenames):
            if not fn.endswith('.html'):
                continue
            if fn in SKIP_NAMES or fn.startswith(SKIP_PREFIX):
                continue
            if fn == 'crops.html':
                continue  # ليها منتقي محاصيل خاص بدل صف الأزرار
            total += 1
            r = process(os.path.join(dirpath, fn))
            if r:
                ok += 1
    print('toc: %d/%d pages got a button row' % (ok, total))


if __name__ == '__main__':
    main()
