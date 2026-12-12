import io, os, re
from collections import defaultdict

files = []
for root, dirs, fs in os.walk('.'):
    if any(x in root for x in ('.git', 'node_modules', '_site')):
        continue
    for f in fs:
        if f.lower().endswith(('.pdf', '.zip')):
            p = os.path.join(root, f).replace('./', '')
            files.append((p, os.path.getsize(p)))

def cat(p):
    b = os.path.basename(p)
    if b.startswith('section-'):
        return 'ملخصات كتب المبيدات (section-*)'
    if b.startswith('pest-'):
        return 'جداول مبيدات المحاصيل (pest-*)'
    if re.search(r'-guide-\d+\.pdf$', b):
        return 'أدلة زراعة المحاصيل (guide)'
    if '/zips/' in p:
        return 'ملفات مضغوطة (zips)'
    if b.startswith('book') or b.startswith('vegetables') or b.startswith('field'):
        return 'كتب مرجعية كبيرة'
    return 'ملفات تانية'

g = defaultdict(list)
for p, s in files:
    g[cat(p)].append((p, s))

print('%-38s %5s %10s %8s' % ('category', 'files', 'total MB', 'over10MB'))
for k, v in sorted(g.items(), key=lambda x: -sum(s for _, s in x[1])):
    over = [p for p, s in v if s > 10 * 1e6]
    print('%-38s %5d %10.1f %8d' % (k, len(v), sum(s for _, s in v) / 1e6, len(over)))

print('\n--- section books (ملخصات الكتب)')
for p, s in sorted(g['ملخصات كتب المبيدات (section-*)'], key=lambda x: -x[1]):
    print('  %6.2f MB  %s' % (s / 1e6, p))

print('\n--- biggest reference books')
for p, s in sorted(g['كتب مرجعية كبيرة'], key=lambda x: -x[1])[:12]:
    print('  %6.2f MB  %s' % (s / 1e6, p))

print('\n--- over 10MB (need splitting/compression)')
for p, s in sorted(files, key=lambda x: -x[1]):
    if s > 10 * 1e6:
        print('  %6.1f MB  %s' % (s / 1e6, p))

print('\n--- guides count:', len(g['أدلة زراعة المحاصيل (guide)']), 'pest tables:', len(g['جداول مبيدات المحاصيل (pest-*)']))
print('downloads/ exists:', os.path.isdir('downloads'))
