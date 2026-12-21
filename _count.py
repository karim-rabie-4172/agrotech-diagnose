import re, json
crops = json.load(open('data/crops.json', encoding='utf-8'))
tot_card = tot_cycle = 0
rows = []
for c in crops:
    k = c['key']; f = 'crop-%s.html' % k
    s = open(f, encoding='utf-8').read()
    n = len(re.findall(r'class="am-card', s))
    t = len(re.findall(r'<article class="t-cycle"', s))
    hdr = re.findall(r'<span class="cnt">([^<]*)</span>', s)
    rows.append((k, n, t, hdr[:2]))
    tot_card += n; tot_cycle += t
print('am-card total:', tot_card, '| t-cycle total:', tot_cycle, '| sum:', tot_card + tot_cycle)
for r in rows[:10]:
    print(r)
print('---- pages with 0 am-card ----')
print([r[0] for r in rows if r[1] == 0])
