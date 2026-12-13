#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Fill the فترة الأمان column in amrad crop pages from data/book2026.json
(trade name + crop match, unique value only). Cards where no material has a
recorded PHI lose the whole column. Dry-run by default; --apply writes."""
import json, re, sys, glob, collections

ROOT = '/tmp/agro'
APPLY = '--apply' in sys.argv

AR_D = str.maketrans('٠١٢٣٤٥٦٧٨٩', '0123456789')
FORM = r'(SC|WP|EC|EW|FS|SP|WG|SL|CS|OD|SE|ME|GR|DP|WS|SG|ES|TB|RB|DC|ZZ)'


def norm(s):
    s = str(s or '')
    s = re.sub(r'[\u064B-\u0652\u0670\u0640]', '', s)
    for a, b in (('أ', 'ا'), ('إ', 'ا'), ('آ', 'ا'), ('ى', 'ي'), ('ة', 'ه'), ('ئ', 'ي'), ('ؤ', 'و')):
        s = s.replace(a, b)
    s = re.sub(r'[^\w\u0621-\u064A0-9]', '', s)
    return s.lower()


def norm_trade(s):
    s = str(s or '').translate(AR_D)
    s = re.sub(r'\d+([.,]\d+)?\s*٪?%', '', s)
    s = re.sub(r'٪|%', '', s)
    s = re.sub(FORM, '', s, flags=re.I)
    s = re.sub(r'[0-9]', '', s)
    return norm(s)


book = json.load(open(f'{ROOT}/data/book2026.json', encoding='utf-8'))['products']
IDX = collections.defaultdict(set)
for p in book:
    for c in p.get('crops', []):
        phi = c.get('phi')
        if isinstance(phi, (int, float)) and float(phi).is_integer():
            for tn in (norm_trade(p['trade']), norm(p['trade'])):
                IDX[(tn, norm(c.get('crop')))].add(int(phi))


def lookup(trade, crop):
    cn = norm(crop)
    hits = IDX.get((norm_trade(trade), cn)) or IDX.get((norm(trade), cn)) or set()
    if len(hits) == 1:
        return sorted(hits)[0]
    return None


def fmt(n):
    return f'{n} يوم'


def strip_tags(s):
    return re.sub(r'<[^>]+>', '', s).strip()


DASH = ('—', '-', '', '&mdash;')

stats = collections.Counter()
per_crop = collections.Counter()
removed_cards = []

files = sorted(glob.glob(f'{ROOT}/amrad-crop-*.html'))
for path in files:
    h = open(path, encoding='utf-8').read()
    if '<table class="am-t">' not in h:
        continue
    # split into card blocks, keep the separators intact
    parts = re.split(r'(<article class="am-card"[^>]*>)', h)
    out = [parts[0]]
    i = 1
    while i < len(parts):
        sep, block = parts[i], parts[i + 1] if i + 1 < len(parts) else ''
        i += 2
        m = re.search(r'<span class="am-b"[^>]*>([^<]+)</span>', block)
        crop = m.group(1).strip() if m else ''
        tables = re.findall(r'<table class="am-t">.*?</table>', block, flags=re.S)
        if not tables or not crop:
            out.append(sep + block)
            continue

        rows = []
        for t in tables:
            body = t.split('</thead>', 1)[-1]
            for r in re.findall(r'<tr>(.*?)</tr>', body, flags=re.S):
                cells = re.findall(r'<td[^>]*>(.*?)</td>', r, flags=re.S)
                if len(cells) < 3:
                    continue
                rows.append((strip_tags(cells[0]), strip_tags(cells[2])))

        newphi = {}
        for trade, phi in rows:
            if phi in DASH:
                v = lookup(trade, crop)
                newphi[trade] = fmt(v) if v is not None else None
                if v is not None:
                    stats['filled'] += 1
                    per_crop[crop] += 1
                else:
                    stats['still_dash'] += 1
            else:
                newphi[trade] = phi
                stats['had'] += 1

        keep_col = any(v for v in newphi.values())

        def fix_table(t):
            if keep_col:
                def fix_row(m2):
                    r = m2.group(0)
                    cells = re.findall(r'<td[^>]*>.*?</td>', r, flags=re.S)
                    if len(cells) < 3:
                        return r
                    trade = strip_tags(re.findall(r'<td[^>]*>(.*?)</td>', cells[0], flags=re.S)[0])
                    v = newphi.get(trade)
                    if v and strip_tags(cells[2]) in DASH:
                        r = r.replace(cells[2], f'<td>{v}</td>', 1)
                    return r
                return re.sub(r'<tr>.*?</tr>', fix_row, t, flags=re.S)
            t = t.replace('<th>فترة الأمان</th>', '')
            def drop_row(m2):
                r = m2.group(0)
                cells = re.findall(r'<td[^>]*>.*?</td>', r, flags=re.S)
                if len(cells) >= 3:
                    r = r.replace(cells[2], '', 1)
                return r
            return re.sub(r'<tr>.*?</tr>', drop_row, t, flags=re.S)

        nb = block
        for t in tables:
            nb = nb.replace(t, fix_table(t), 1)
        if not keep_col:
            stats['cols_removed'] += 1
            removed_cards.append((path.split('/')[-1], crop))
        out.append(sep + nb)

    nh = ''.join(out)
    if APPLY and nh != h:
        open(path, 'w', encoding='utf-8').write(nh)
        stats['files_written'] += 1

print('cards/tables had phi already:', stats['had'])
print('rows filled from book2026:', stats['filled'])
print('rows still without source:', stats['still_dash'])
print('columns removed (cards with no PHI at all):', stats['cols_removed'])
print('files written:', stats['files_written'], '(dry run)' if not APPLY else '')
print('--- filled per crop ---')
for k, v in per_crop.most_common():
    print(f'  {k}: {v}')
print('--- removed column examples ---')
for x in removed_cards[:15]:
    print('  ', x)
