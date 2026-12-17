# -*- coding: utf-8 -*-
"""يبني home-2026.html من قالب كريم: يفك صور base64 ويحط بيانات حقيقية ولينكات المحاصيل."""
import io, json, os, re, base64

ROOT = '/downloads/hv2'
SRC = '/downloads/template-agrotech-5541b84e.html'
OUT = os.path.join(ROOT, 'home-2026.html')
IMGDIR = os.path.join(ROOT, 'images/home2026')
os.makedirs(IMGDIR, exist_ok=True)

s = io.open(SRC, encoding='utf-8').read()

# ---------- 1) base64 → files ----------
counter = {'n': 0}


def repl_img(m):
    counter['n'] += 1
    fn = 'i%02d.jpg' % counter['n']
    with open(os.path.join(IMGDIR, fn), 'wb') as f:
        f.write(base64.b64decode(m.group(1)))
    return 'src="images/home2026/%s"' % fn


s = re.sub(r'src="data:image/\w+;base64,([A-Za-z0-9+/=]+)"', repl_img, s)
if 'url(data:image' in s:
    print('WARN: في صور base64 جوه CSS')
count = counter['n']

# ---------- 2) بيانات حقيقية ----------
idx = json.load(io.open(os.path.join(ROOT, 'data/amrad/index.json'), encoding='utf-8'))
cards_by_key = {}
for c in idx['crops']:
    p = os.path.join(ROOT, 'data/amrad/%s.json' % c['key'])
    if os.path.exists(p):
        cards_by_key[c['key']] = json.load(io.open(p, encoding='utf-8'))
total_cards = sum(len(v) for v in cards_by_key.values())
n_crops = len([c for c in idx['crops'] if c['key'] in cards_by_key and c['key'] not in ('x00',)])
pest = json.load(io.open(os.path.join(ROOT, 'data/pesticides.json'), encoding='utf-8'))
n_rows = len(pest['rows'])
n_acts = len({r[1] for r in pest['rows']})

print('cards', total_cards, 'crops', n_crops, 'pest rows', n_rows, 'actives', n_acts, 'imgs extracted', count)


def crop_card(key, title_prefix, tag):
    cs = cards_by_key.get(key, [])
    ar = next((c['ar'] for c in idx['crops'] if c['key'] == key), '')
    picks = [c for c in cs if c.get('images')]
    picks = picks[:4] if len(picks) >= 4 else cs[:4]
    lis = ''.join(
        '<li data-edit><a href="amrad-crop-%s.html#%s" style="color:inherit;text-decoration:none">%s</a></li>'
        % (key, c.get('id_hint', ''), c['name']) for c in picks)
    return ('<h3 data-edit><a href="crop-%s.html" style="color:inherit;text-decoration:none">%s %s</a></h3>'
            '<p data-edit>%d مرض وآفة على %s — بصور الأعراض والمكافحة والمواد الفعالة المسجّلة.</p>'
            '<ul>%s</ul>'
            '<p style="margin-top:10px"><a href="crop-%s.html" style="color:var(--gold2,#c8a24a);font-weight:900">صفحة %s كاملة ←</a></p>'
            % (key, title_prefix, ar, len(cs), ar, lis, key, ar))


def replace_card(seg, index, new_inner):
    arts = list(re.finditer(r'<article class="dcard">.*?</article>', seg, re.S))
    if index >= len(arts):
        return seg
    a = arts[index]
    old = a.group(0)
    # نحافظ على الصورة والـtag، نغيّر النصوص فقط
    img = re.search(r'<div class="ph">.*?</div>', old, re.S).group(0)
    new = '<article class="dcard">' + img + '<div class="bd">' + new_inner + '</div></article>'
    return seg[:a.start()] + new + seg[a.end():]


i0 = s.find('id="diseases"'); i1 = s.find('id="pests"')
seg = s[i0:i1]
seg = replace_card(seg, 0, crop_card('tomato', 'أمراض', 'خضروات'))
seg = replace_card(seg, 1, crop_card('mango', 'أمراض', 'فواكه'))
seg = replace_card(seg, 2, crop_card('cucumber', 'أمراض', 'خضروات'))
s = s[:i0] + seg + s[i1:]

# ---------- 3) آفات القطن: أسماء حقيقية + لينك ----------
j0 = s.find('id="pests"'); j1 = s.find('id="crops"')
pseg = s[j0:j1]
cotton = [c for c in cards_by_key.get('cotton', []) if c.get('sec') == 'insects'][:4]
if cotton:
    items = ''.join('<div><b data-edit>%s</b><span data-edit>%s</span></div>'
                    % (c['name'], (c.get('symptoms') or '')[:110].split('،')[0]) for c in cotton)
    pseg = re.sub(r'<div class="pest-list">.*?</div>\s*</div>',
                  '<div class="pest-list">' + items + '</div>'
                  '<p style="margin-top:12px"><a href="crop-cotton.html" style="color:#c8a24a;font-weight:900">كل آفات وأمراض القطن ←</a></p></div>',
                  pseg, count=1, flags=re.S)
    s = s[:j0] + pseg + s[j1:]

# ---------- 4) أرقام حقيقية في قسم about ----------
stats = ('<div class="real-stats" style="display:flex;flex-wrap:wrap;gap:14px;margin-top:18px">'
         '<div style="background:rgba(255,255,255,.06);border:1px solid rgba(255,255,255,.14);border-radius:12px;padding:10px 14px"><b style="display:block;font-size:1.4rem;color:#e5c263">%d</b><span style="font-size:.85rem;color:#c9ddcf">كارت مرض وآفة</span></div>'
         '<div style="background:rgba(255,255,255,.06);border:1px solid rgba(255,255,255,.14);border-radius:12px;padding:10px 14px"><b style="display:block;font-size:1.4rem;color:#e5c263">%d</b><span style="font-size:.85rem;color:#c9ddcf">محصول</span></div>'
         '<div style="background:rgba(255,255,255,.06);border:1px solid rgba(255,255,255,.14);border-radius:12px;padding:10px 14px"><b style="display:block;font-size:1.4rem;color:#e5c263">%d</b><span style="font-size:.85rem;color:#c9ddcf">مستحضر مسجّل</span></div>'
         '<div style="background:rgba(255,255,255,.06);border:1px solid rgba(255,255,255,.14);border-radius:12px;padding:10px 14px"><b style="display:block;font-size:1.4rem;color:#e5c263">%d</b><span style="font-size:.85rem;color:#c9ddcf">مادة فعالة</span></div>'
         '</div>') % (total_cards, n_crops, n_rows, n_acts)
k = s.find('id="about"')
k2 = s.find('</section>', k)
s = s[:k2] + stats + s[k2:]

io.open(OUT, 'w', encoding='utf-8').write(s)
print('wrote', OUT, os.path.getsize(OUT) // 1024, 'KB')
