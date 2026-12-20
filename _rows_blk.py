# -*- coding: utf-8 -*-
"""group-* pages: split .blk sections into reference pill rows (h2 = name, note/chips = sub + body)."""
import glob, re, sys, html as H

def find_blocks(h):
    """return list of (start, end) spans of <div class="blk...">...</div> with balanced divs."""
    spans = []
    for m in re.finditer(r'<div class="blk[^"]*"[^>]*>', h):
        i = m.start(); depth = 0; j = i
        while j < len(h):
            nxt_open = h.find('<div', j)
            nxt_close = h.find('</div>', j)
            if nxt_close == -1: break
            if nxt_open != -1 and nxt_open < nxt_close:
                depth += 1; j = nxt_open + 4
            else:
                depth -= 1; j = nxt_close + 6
                if depth == 0: break
        spans.append((i, j))
    return spans

def txt(s):
    return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', s)).strip()

def split_sections(inner):
    parts = re.split(r'(?=<h2[^>]*>)', inner)
    out = []
    for p in parts:
        if not p.strip(): continue
        m = re.match(r'<h2[^>]*>(.*?)</h2>', p, re.S)
        if m:
            out.append((m.group(1).strip(), p[m.end():]))
        else:
            out.append(('', p))
    return out

def subline(content):
    m = re.search(r'<p class="note">(.*?)</p>', content, re.S)
    if m:
        t = txt(m.group(1))
        return (t[:78] + '…') if len(t) > 80 else t
    chips = re.findall(r'<div class="chips">(.*?)</div>', content, re.S)
    if chips:
        n = len(re.findall(r'<span', chips[0]))
        if n: return '%d عنصر' % n
    return ''

def conv_file(f, dry=False):
    h = open(f, encoding='utf-8').read()
    if 'ct-rows' in h and 'blk' not in h:
        return 0
    spans = find_blocks(h)
    if not spans: return 0
    out = []; last = 0; nrows = 0
    for a, b in spans:
        out.append(h[last:a])
        inner = h[a:b]
        inner = re.sub(r'^<div class="blk[^"]*"[^>]*>', '', inner)
        inner = re.sub(r'</div>$', '', inner)
        secs = split_sections(inner)
        rows = []
        for name, content in secs:
            if not name:
                if content.strip():
                    rows.append('<div class="ct-row plain"><div class="ct-sum"><span class="ct-t"><i>%s</i></span></div></div>' % content.strip())
                continue
            sub = subline(content)
            body = content.strip()
            nrows += 1
            if body:
                rows.append('<details class="ct-row"><summary class="ct-sum"><span class="ct-t"><b>%s</b><i>%s</i></span>'
                            '<span class="ct-tog" aria-hidden="true"></span></summary><div class="ct-body">%s</div></details>'
                            % (name, sub, body))
            else:
                rows.append('<div class="ct-row plain"><div class="ct-sum"><span class="ct-t"><b>%s</b><i>%s</i></span></div></div>' % (name, sub))
        out.append('<div class="ct-rows">' + ''.join(rows) + '</div>')
        last = b
    out.append(h[last:])
    h2 = ''.join(out)
    if not dry:
        open(f, 'w', encoding='utf-8').write(h2)
    return nrows

files = 0; rows = 0
dry = '--dry' in sys.argv
for f in sorted(glob.glob('group-*.html')):
    if f.startswith('_'): continue
    n = conv_file(f, dry)
    if n: files += 1; rows += n
print('dry' if dry else 'written', 'files', files, 'rows', rows)
