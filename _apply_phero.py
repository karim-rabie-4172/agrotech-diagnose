# -*- coding: utf-8 -*-
"""شريط هيرو غامق لكل صفحة مفيهاش هيرو: العنوان + السطر التوضيحي + المسار لو موجود.
آمن: بيتخطى الصفحات اللي فيها هيرو أصلًا، والـfragments، وملفات المعاينة."""
import glob, io, re, sys

SKIP = ('preview-', 'index-v2', 'voicetest', 'prev-', '_one', '_rows', 'ghersa-preview', 'about.html', 'sections.html')
HERO_RE = re.compile(r'class="[^"]*(page-hero|\bhero\b|ph-hero|phero-band)')
BAND = ('<section class="phero-band"><div class="pw">%s</div></section>\n')
# صفحات بتتبني من سكربت ومفيهاش h1: بنحط لها عنوان ثابت
FALLBACK = {
    'search.html': ('البحث في أجروتك', 'اكتب اسم محصول أو مرض أو حشرة أو مستحضر، وشوف النتيجة من كل صفحات الموقع في مكان واحد.'),
    'library-diseases.html': ('مكتبة الأمراض', 'كل الأمراض والآفات اللي في الداتا، بالصور والمصادر، مقسّمة بالمحصول والنوع.'),
}


def find_shell_end(s):
    m = re.search(r'</header>\s*</div>', s)
    return m.end() if m else -1


def build(s, f=''):
    if '<html' not in s.lower():
        return s, 'fragment'
    if 'hd-clear' not in s:
        return s, 'no-clear'
    if HERO_RE.search(s):
        return s, 'has-hero'
    p = find_shell_end(s)
    if p < 0:
        return s, 'no-shell'
    i = s.find('<h1', p)
    if i < 0 or i - p > 800:
        fb = FALLBACK.get(f)
        if fb:
            band = BAND % ('<h1>%s</h1>\n<p>%s</p>' % fb)
            return s[:p] + '\n' + band + s[p:], 'ok-fallback'
        return s, 'no-h1' if i < 0 else 'h1-far'
    j = s.find('</h1>', i)
    if j < 0:
        return s, 'bad-h1'
    j += 5
    # المسار (breadcrumb) لو ملزوق بالعنوان
    start = i
    back = s[max(p, i - 400):i]
    m = re.search(r'<(nav|div)[^>]*class="[^"]*crumb[^"]*"[^>]*>', back)
    if m:
        start = max(p, i - 400) + m.start()
        # نقفل عنصر المسار: ناخده لحد آخر </nav> أو </div> قبله
        seg = s[start:i]
        close = max(seg.rfind('</nav>'), seg.rfind('</div>'))
        if close > 0:
            start = start + close + (6 if seg[close:close + 6] == '</nav>' else 6)
    # السطر التوضيحي بعد العنوان
    k = j
    mm = re.match(r'\s*<p[^>]*>', s[j:j + 400])
    if mm:
        j2 = s.find('</p>', j)
        if j2 > 0:
            j2 += 4
        else:
            j2 = j
    else:
        j2 = j
    inner = s[start:j2].strip()
    if '<h1' not in inner:
        return s, 'bad-inner'
    rest = s[:start] + s[j2:]
    p2 = find_shell_end(rest)
    if p2 < 0:
        return s, 'no-shell2'
    out = rest[:p2] + '\n' + (BAND % inner) + rest[p2:]
    return out, 'ok'


def main():
    stat = {}
    for f in sorted(glob.glob('*.html')):
        if f.startswith(SKIP) or f in ('index.html','amrad.html','library.html'):
            continue
        s = io.open(f, encoding='utf-8').read()
        out, why = build(s, f)
        stat[why] = stat.get(why, 0) + 1
        if why.startswith('ok') and out != s:
            io.open(f, 'w', encoding='utf-8').write(out)
    print(stat)


if __name__ == '__main__':
    main()
