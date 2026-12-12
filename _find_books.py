import io, os, json

roots = ['.', 'pdf', 'downloads', 'files', 'assets']
found = []
for root, dirs, files in os.walk('.'):
    if any(x in root for x in ('.git', 'node_modules', '_site', 'images')):
        continue
    for f in files:
        if f.lower().endswith(('.pdf', '.zip', '.docx', '.pptx', '.xlsx')):
            p = os.path.join(root, f).replace('./', '')
            try:
                sz = os.path.getsize(p)
            except Exception:
                continue
            found.append((sz, p))
found.sort(reverse=True)
print('total files:', len(found))
tot = sum(s for s, p in found)
print('total size MB: %.1f' % (tot / 1e6))
for sz, p in found[:60]:
    print('%7.2f MB  %s' % (sz / 1e6, p))
