# -*- coding: utf-8 -*-
"""هيرو جرافيك موحّد (مرجع IMG_5255) — قالب واحد يتطبّق على صفحات الأقسام والفهارس.

الاستخدام:
    python3 _apply_ghero.py            # كل الصفحات المذكورة في data/ghero.json
    python3 _apply_ghero.py library.html

الأرقام في ghero.json بتتوكنات (@amrad, @actives ...) بتتحسب من data/ كل مرة.
"""
import glob, io, json, os, re

CFG_PATH = 'data/ghero.json'
AR = str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩')


def ar(n):
    return str(n).translate(AR)


def counts():
    c = {}
    try:
        cr = json.load(io.open('data/crops.json', encoding='utf-8'))
        c['crops'] = len(cr)
    except Exception:
        c['crops'] = 0
    try:
        c['actives'] = len(json.load(io.open('data/actives-ar.json', encoding='utf-8')))
    except Exception:
        c['actives'] = 0
    try:
        d = json.load(io.open('data/amrad.json', encoding='utf-8'))
        tot = 0
        for s in d['sections']:
            n = len(s.get('cards') or [])
            tot += n
            k = s.get('key', '')
            c['amrad_' + k] = n
        c['amrad'] = tot
    except Exception:
        c['amrad'] = 0
    try:
        c['weeds'] = json.load(io.open('data/weeds-species.json', encoding='utf-8')).get('count', 0)
        c['weeds_groups'] = len(json.load(io.open('data/weeds.json', encoding='utf-8')).get('groups', []))
    except Exception:
        c['weeds'] = c['weeds_groups'] = 0
    try:
        c['recs'] = len(json.load(io.open('data/library.json', encoding='utf-8')))
    except Exception:
        c['recs'] = 0
    c['articles'] = len(glob.glob('article-*.html'))
    c['refs'] = 4
    return c


C = counts()


def num(v):
    """@token أو رقم عادي -> أرقام عربية"""
    if isinstance(v, str) and v.startswith('@'):
        return ar(C.get(v[1:], 0))
    return ar(v) if isinstance(v, int) else str(v)


def build(cfg):
    btns = ''.join('<a class="gh-btn %s" href="%s">%s</a>'
                   % (b.get('kind', 'ghost'), b['href'], b['t']) for b in cfg['btns'])
    stats = ''.join('<span class="gh-st"><b>%s</b><i>%s</i></span>' % (num(s['n']), s['l'])
                    for s in cfg['stats'])
    return ('<section class="ph-hero gh-hero" data-gh="%s">'
            '<span class="gh-glow"></span><span class="gh-arc a1"></span>'
            '<span class="gh-arc a2"></span><span class="gh-dots"></span>'
            '<figure class="gh-chip"><img src="%s" alt="" loading="lazy" decoding="async"%s></figure>'
            '<div class="gh-wrap">'
            '<p class="gh-badge"><i></i>%s</p>'
            '<h1 class="gh-title"><span class="w">%s</span><span class="g">%s</span></h1>'
            '<p class="ph-lead gh-lead">%s</p>'
            '<div class="gh-btns">%s</div>'
            '<div class="gh-stats">%s</div>'
            '</div></section>'
            % (cfg.get('key', ''), cfg['img'], (' style="object-position:%s"' % cfg['imgpos']) if cfg.get('imgpos') else '', cfg['badge'],
               cfg['h1w'], cfg['h1g'], cfg['lead'], btns, stats))


def apply_page(f, cfg):
    s = io.open(f, encoding='utf-8').read()
    new = build(cfg)
    ms = list(re.finditer(r'<section class="ph-hero[^"]*"[\s\S]*?</section>', s))
    if ms:
        out = ''
        last = 0
        for i, m in enumerate(ms):
            out += s[last:m.start()]
            if i == 0:
                out += new
            last = m.end()
        out += s[last:]
        why = 'replaced' if len(ms) == 1 else 'deduped'
    elif 'class="gh-hero"' in s:
        return 'already'
    else:
        m2 = re.search(r'</header>\s*</div>', s)
        if not m2:
            return 'no-shell'
        out = s[:m2.end()] + '\n' + new + s[m2.end():]
        why = 'inserted'
    out = re.sub(r'<header class="([^"]*)"',
                 lambda x: '<header class="%s"' % (x.group(1) if 'hd-trans' in x.group(1)
                                                   else x.group(1) + ' hd-trans'), out, count=1)
    out = re.sub(r'<body\b([^>]*?)class="([^"]*)"',
                 lambda x: '<body%sclass="%s"' % (x.group(1), ' '.join(sorted(set(
                     [c for c in x.group(2).split() if c not in ('hd-dark',)] + ['hd-clear', 'hd-hero', 'hd-gh'])))),
                 out, count=1)
    if out != s:
        io.open(f, 'w', encoding='utf-8').write(out)
    return why


def main(files=None):
    cfg = json.load(io.open(CFG_PATH, encoding='utf-8'))
    stat = {}
    for page, c in cfg.items():
        f = page if page.endswith('.html') else page + '.html'
        if files and f not in files:
            continue
        if not os.path.exists(f):
            stat['missing:' + f] = 1
            continue
        c.setdefault('key', page)
        why = apply_page(f, c)
        stat[why] = stat.get(why, 0) + 1
    print(stat, C)


if __name__ == '__main__':
    import sys
    main(sys.argv[1:] or None)
