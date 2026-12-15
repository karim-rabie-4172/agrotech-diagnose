# -*- coding: utf-8 -*-
"""كريدت صور الهيرو في فوتر كل صفحة فيها هيرو صورة (شرط الترخيص CC BY-SA)."""
import glob, io

CREDIT = ('<div class="wrap"><p class="hero-credits"><b>مصادر صور الهيرو:</b> '
          '<a href="https://commons.wikimedia.org/wiki/File:Spraying_pesticides_in_quinoa_field.JPG" rel="nofollow">Michael Hermann</a> '
          '(<a href="https://creativecommons.org/licenses/by-sa/4.0" rel="nofollow">CC BY-SA 4.0</a>)، '
          '<a href="https://commons.wikimedia.org/wiki/File:Books_on_shelves,_Hendrik_Conscience_Heritage_Library,_Antwerp,_Belgium,_2016-07-26,_2.jpg" rel="nofollow">Saeidpourbabak</a> '
          '(<a href="https://creativecommons.org/licenses/by-sa/4.0" rel="nofollow">CC BY-SA 4.0</a>)، '
          '<a href="https://commons.wikimedia.org/wiki/File:Wheat_fields_in_Ukraine-5965.jpg" rel="nofollow">Raimond Spekking</a> '
          '(<a href="https://creativecommons.org/licenses/by-sa/4.0" rel="nofollow">CC BY-SA 4.0</a>)، '
          '<a href="https://commons.wikimedia.org/wiki/File:Egyptian_farmers.jpg" rel="nofollow">Hbegzee</a> '
          '(<a href="https://creativecommons.org/licenses/by-sa/4.0" rel="nofollow">CC BY-SA 4.0</a>)، '
          '<a href="https://commons.wikimedia.org/wiki/File:Pen_on_a_notebook_(Unsplash).jpg" rel="nofollow">Thomas Martinsen</a> '
          '(CC0) — عبر ويكيميديا كومنز.</p></div>')

SKIP = ('preview-', 'index-v2', 'voicetest', 'prev-', '_one', '_rows')


def main():
    stat = {'added': 0, 'already': 0, 'no-hero': 0, 'no-footer': 0}
    for f in sorted(glob.glob('*.html')):
        if f.startswith(SKIP):
            continue
        s = io.open(f, encoding='utf-8').read()
        if 'class="ph-hero"' not in s:
            stat['no-hero'] += 1
            continue
        if 'hero-credits' in s:
            stat['already'] += 1
            continue
        if '</footer>' in s:
            s = s.replace('</footer>', CREDIT + '\n</footer>', 1)
        elif '</body>' in s:
            s = s.replace('</body>', CREDIT + '\n</body>', 1)
        else:
            stat['no-footer'] += 1
            continue
        io.open(f, 'w', encoding='utf-8').write(s)
        stat['added'] += 1
    print(stat)


if __name__ == '__main__':
    main()
