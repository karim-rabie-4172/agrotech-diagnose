import glob, re
CHIP = '<a class="wx-btn" id="wx-chip" href="today.html?v=542"><span>طقس اليوم</span><b id="wx-chip-t">—</b></a>'
SCRIPT = '<script src="js/wx-chip.js?v=542" defer></script>'
n = 0
skipped = []
for p in sorted(glob.glob('*.html')):
    if p == 'index.html':
        continue
    s = open(p, encoding='utf-8').read()
    if 'wx-chip' in s:
        skipped.append(p); continue
    if '<div class="nav-right">' not in s:
        skipped.append(p); continue
    m = re.search(r'(<div class="nav-right">)(.*?)(\n\s*</div>)', s, re.S)
    if not m:
        skipped.append(p); continue
    inner = m.group(2)
    if '<button class="read-btn"' in inner:
        new_inner = inner.replace('<button class="read-btn"', CHIP + '\n      <button class="read-btn"', 1)
    else:
        new_inner = inner + '\n      ' + CHIP
    s = s[:m.start(2)] + new_inner + s[m.end(2):]
    if 'wx-chip.js' not in s:
        i = s.rfind('</body>')
        s = s[:i] + SCRIPT + '\n' + s[i:]
    open(p, 'w', encoding='utf-8').write(s)
    n += 1
print('updated', n, 'skipped', len(skipped), skipped[:8])
