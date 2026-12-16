# -*- coding: utf-8 -*-
"""يطبّق الهيدر الشفاف فوق الهيرو على أي صفحة لسه مش متطبق عليها.
بيتشغّل بعد سكربتات البيلد عشان الصفحات المولّدة (زي صفحات المحاصيل) متفقدش التصميم."""
import io, re, glob, os

SKIP = ('preview-', 'index-v2', 'voicetest', 'prev-', 'prev.', 'about.html', 'sections.html')
HERO_PHOTO = ('class="t-hero', 'class="cd-hero', 'class="crop-hero',
              'class="v2-hero', 'class="ir-hero')
CSS_LINK = '<link rel="stylesheet" href="hd-clear.css?v=1">\n'
BASE_CSS = ('<link rel="stylesheet" href="shop.css">\n'
            '<link rel="stylesheet" href="shell-fix.css">\n'
            '<link rel="stylesheet" href="shell.css?v=1">\n')
JS_LINK = '<script src="js/hd-stuck.js?v=1" defer></script>\n'


def wrap_shell(s):
    """يحط الهيدر جوه .shell-top لو مش متغلف."""
    if 'class="shell-top"' in s:
        return s
    m = re.search(r'<header class="hd hd-v3"[\s\S]*?</header>', s)
    if not m:
        return s
    return s[:m.start()] + '<div class="shell-top">\n' + m.group(0) + '\n</div>' + s[m.end():]


def add_class(s, cls):
    m = re.search(r'<body([^>]*)>', s)
    if not m:
        return s
    attrs = m.group(1)
    mc = re.search(r'class="([^"]*)"', attrs)
    if mc:
        if cls.split()[0] in mc.group(1).split():
            return s
        new = attrs.replace(mc.group(0), 'class="%s %s"' % (mc.group(1), cls), 1)
    else:
        new = attrs + ' class="%s"' % cls
    return s[:m.start()] + '<body' + new + '>' + s[m.end():]


def move_dayblk(s):
    """بلوك «مرض النهارده» لازم يقعد بعد الهيرو مش قبله."""
    m = re.search(r'<details class="hd-dayblk"[\s\S]*?</details>', s)
    if not m:
        return s
    blk = m.group(0)
    rest = s[:m.start()] + s[m.end():]
    for pat in HERO_PHOTO + ('class="page-hero', 'class="hero"', 'class="ph-hero', 'class="phero-band'):
        k = rest.find(pat)
        if k < 0:
            continue
        j = rest.rfind('<', 0, k)
        tag = re.match(r'<(section|div|header)', rest[j:])
        if not tag:
            continue
        name = tag.group(1)
        depth = 0
        end = None
        for t in re.finditer(r'<%s\b|</%s>' % (name, name), rest[j:]):
            if t.group(0).startswith('</'):
                depth -= 1
                if depth == 0:
                    end = j + t.end()
                    break
            else:
                depth += 1
        if end:
            return rest[:end] + '\n' + blk + rest[end:]
    return s


def css_last(s):
    """hd-clear.css لازم يكون آخر ستايل عشان يغلب قواعد shell.css/home-header-v3.css."""
    link = '<link rel="stylesheet" href="hd-clear.css?v=1">'
    if link in s:
        s = s.replace(link + '\n', '', 1).replace(link, '', 1)
    return s.replace('</head>', link + '\n</head>', 1)


def patch(f):
    s = io.open(f, encoding='utf-8').read()
    before = s
    if 'hd-v3' not in s:
        return 'no-v3'
    s = wrap_shell(s)
    if any(c in s for c in HERO_PHOTO):
        cls = 'hd-clear hd-hero'
    else:
        cls = 'hd-clear hd-dark'
    s = add_class(s, cls)
    if 'hd-clear.css' not in s:
        s = s.replace('</head>', CSS_LINK + '</head>', 1)
    if 'hd-stuck.js' not in s:
        s = s.replace('</body>', JS_LINK + '</body>', 1)
    for href in ('shop.css', 'shell-fix.css', 'shell.css'):
        if href not in s:
            s = s.replace('</head>', '<link rel="stylesheet" href="%s">\n</head>' % href, 1)
    s = move_dayblk(s)
    s = css_last(s)
    if s == before:
        return 'already'
    io.open(f, 'w', encoding='utf-8').write(s)
    return 'ok'


if __name__ == '__main__':
    res = {}
    for f in sorted(glob.glob('*.html')):
        b = os.path.basename(f)
        if b.startswith(SKIP) or b in ('index.html','crops.html','amrad.html','library.html'):
            res['skip'] = res.get('skip', 0) + 1
            continue
        r = patch(f)
        res[r] = res.get(r, 0) + 1
    print(res)
