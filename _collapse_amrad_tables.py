# -*- coding: utf-8 -*-
"""الجداول الطويلة في كروت amrad بتتفتح على «عرض كل المستحضرات» من غير ما يتشال أي صف.

بيتطبق على amrad.html بعد أي حزمة:  python3 _collapse_amrad_tables.py .
"""
import io, os, re, sys

VISIBLE_ROWS = 5
STYLE = ('<style id="am-more-style">.am-more>summary{cursor:pointer;font-weight:900;color:#0b2e22;'
         'padding:8px 0;font-size:13.5px}.am-more[open]>summary{margin-bottom:6px}</style>')


def fix_tables(html):
    def repl(m):
        table = m.group(0)
        body = re.search(r'<tbody>(.*?)</tbody>', table, re.S)
        if not body:
            return table
        rows = re.findall(r'<tr>.*?</tr>', body.group(1), re.S)
        if len(rows) <= VISIBLE_ROWS + 2:
            return table
        head = re.search(r'<thead>.*?</thead>', table, re.S)
        head = head.group(0) if head else ''
        first = ''.join(rows[:VISIBLE_ROWS])
        rest = ''.join(rows[VISIBLE_ROWS:])
        return ('<table class="fg-table">%s<tbody>%s</tbody></table>'
                '<details class="am-more"><summary>عرض كل المستحضرات (%d)</summary>'
                '<table class="fg-table">%s<tbody>%s</tbody></table></details>'
                % (head, first, len(rows), head, rest))

    return re.sub(r'<table class="fg-table">.*?</table>', repl, html, flags=re.S)


def main(root):
    p = os.path.join(root, 'amrad.html')
    if not os.path.exists(p):
        print('amrad.html مش موجود')
        return
    s = io.open(p, encoding='utf-8').read()
    n_before = s.count('<details class="am-more">')
    s = fix_tables(s)
    if 'am-more-style' not in s:
        s = s.replace('</head>', STYLE + '</head>', 1)
    io.open(p, 'w', encoding='utf-8').write(s)
    print('tables collapsed:', s.count('<details class="am-more">') - n_before)


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else '.')
