import io, re, subprocess

for key in ('maize', 'wheat', 'tomato', 'apple'):
    out = '/tmp/live_%s.html' % key
    subprocess.run(['curl', '-s', 'https://karim-rabie-4172.github.io/agrotech-diagnose/crop-%s.html?cb=%d' % (key, 999)], stdout=io.open(out, 'wb'), check=False)
    s = io.open(out, encoding='utf-8').read()
    cards = s.count('class="t-card"')
    rates = len(re.findall(r'— [0-9]', s))
    m = s.find('مواد فعالة بتكافح')
    snippet = re.sub(r'<[^>]+>', ' | ', s[m:m + 420])[:380] if m > 0 else 'NO EFFICACY BLOCK'
    print('== %s cards=%d rate-ish=%d' % (key, cards, rates))
    print('   ', snippet)
