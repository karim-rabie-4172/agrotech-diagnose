# -*- coding: utf-8 -*-
"""يضيف قسم «أمراض مذكورة بالاسم فقط» في آخر صفحة المحصول من data/crop-appendix.json."""
import io, json, os, re

ROOT = os.path.dirname(os.path.abspath(__file__))
MARK = '<!-- appendix:start -->'


def esc(s):
    return (s or '').replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;').replace('"', '&quot;')


def build(app):
    rows = []
    for it in app['items']:
        nm = it.get('name_ar') or it.get('name_en') or ''
        extra = ' · '.join(x for x in [it.get('type') or '', it.get('effect') or '', ('ص ' + str(it.get('pages'))) if it.get('pages') else ''] if x)
        rows.append('<li><b><bdi dir="ltr">%s</bdi></b>%s</li>' % (esc(nm), (' <span class="ap-x">%s</span>' % esc(extra)) if extra else ''))
    return (MARK + '<section class="t-sec" id="appendix"><div class="w">\n'
            '  <h2><span class="num">+</span> أمراض مذكورة بالاسم فقط</h2>\n'
            '  <p class="lead">%s</p>\n'
            '  <ul class="ap-list">%s</ul>\n'
            '</div></section>\n'
            '<style>#appendix .ap-list{list-style:none;padding:0;margin:0;display:grid;gap:6px}'
            '#appendix .ap-list li{background:#fff;border:1px solid #e6e0cf;border-radius:10px;padding:8px 12px;font-size:13px;font-weight:800;color:#0b2e22}'
            '#appendix .ap-x{display:block;font-weight:600;color:#5d6b60;font-size:11.5px;margin-top:2px}</style>'
            '<!-- appendix:end -->') % (esc(app.get('note') or ''), ''.join(rows))


def main():
    app_path = os.path.join(ROOT, 'data', 'crop-appendix.json')
    if not os.path.exists(app_path):
        print('no appendix data')
        return
    app = json.load(io.open(app_path, encoding='utf-8'))
    for key, data in app.items():
        p = os.path.join(ROOT, 'crop-%s.html' % key)
        if not os.path.exists(p):
            print('no page', key)
            continue
        h = io.open(p, encoding='utf-8').read()
        block = build(data)
        if MARK in h:
            h = re.sub(re.escape(MARK) + r'.*?' + re.escape('<!-- appendix:end -->'), block, h, flags=re.S)
        else:
            idx = h.rfind('</details>')
            if idx < 0:
                idx = h.find('<footer')
            if idx < 0:
                idx = h.rfind('</body>')
            h = h[:idx] + '\n' + block + '\n' + h[idx:]
        io.open(p, 'w', encoding='utf-8').write(h)
        print('appendix added to crop-%s.html (%d names)' % (key, len(data['items'])))


if __name__ == '__main__':
    main()
