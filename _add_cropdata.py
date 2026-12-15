# -*- coding: utf-8 -*-
"""يضيف بلوك «بيانات المحصول — الموسم والمياه والنصائح» في صفحة المحصول من data/crop-cropdata.json.
كل رقم جنبه مصدره ولينكه. الخانة اللي مالهاش مصدر بتتكتب «مش متاح»."""
import io, json, os

ROOT = os.path.dirname(os.path.abspath(__file__))
START = '<!-- cropdata:start -->'
END = '<!-- cropdata:end -->'

CSS = """<style id="cropdata-css">
#cropdata{margin-top:14px}
#cropdata .cd-box{background:#fff;border:1px solid #e3e8df;border-radius:16px;padding:20px 20px 6px;box-shadow:0 1px 2px rgba(20,40,15,.04)}
#cropdata .cd-h{display:flex;align-items:center;gap:10px;font-size:19px;font-weight:900;color:#1E4620;margin:0 0 4px}
#cropdata .cd-h:before{content:"";width:5px;height:22px;border-radius:3px;background:#E8710A;display:block}
#cropdata .cd-sub{color:#6b7268;font-size:13px;margin:0 0 14px}
#cropdata .cd-row{display:grid;grid-template-columns:96px 1fr;gap:6px 14px;padding:14px 0;border-top:1px solid #eef1ea}
#cropdata .cd-k{align-self:start;background:#F1F6EE;border:1px solid #DFEAD8;color:#1E4620;font-weight:800;font-size:13px;border-radius:999px;padding:5px 12px;text-align:center;white-space:nowrap}
#cropdata .cd-v{font-size:14.5px;color:#2b3327;line-height:1.85}
#cropdata .cd-v ul{margin:0;padding:0 18px 0 0;list-style:none}
#cropdata .cd-v li{position:relative;padding-right:14px;margin-bottom:2px}
#cropdata .cd-v li:before{content:"";position:absolute;right:0;top:11px;width:6px;height:6px;border-radius:50%;background:#7aa05e}
#cropdata .cd-v b{color:#1E4620}
#cropdata .cd-src{grid-column:2;font-size:12px;color:#6b7268;line-height:1.7;margin-top:2px}
#cropdata .cd-src i{font-style:normal;color:#8a8f85}
#cropdata .cd-src a{color:#2A5C2C;text-decoration:underline;word-break:break-word}
#cropdata .cd-foot{font-size:12px;color:#8a8f85;padding:10px 0 14px;border-top:1px solid #eef1ea}
@media(max-width:640px){
#cropdata .cd-box{padding:16px 14px 4px;border-radius:14px}
#cropdata .cd-h{font-size:17px}
#cropdata .cd-row{grid-template-columns:1fr;gap:6px}
#cropdata .cd-src{grid-column:1}
#cropdata .cd-k{justify-self:start}
}
</style>"""

NA = 'مش متاح'


def link(src):
    if not src:
        return NA
    lbl = (src.get('label') or '').strip()
    url = (src.get('url') or '').strip()
    if not lbl:
        return NA
    if url:
        return '%s — <a href="%s" target="_blank" rel="noopener nofollow">الرابط</a>' % (lbl, url)
    return lbl


def build(d, preview=False):
    season = ''.join('<li><b>%s:</b> %s</li>' % (x['k'], x['v']) for x in d.get('season') or [])
    water = d.get('water') or {}
    wv = ''
    if water.get('value'):
        wv = water['value'] + ((' — <b>%s</b>' % water['kind']) if water.get('kind') else '')
    else:
        wv = NA
    tips = ''.join('<li>%s</li>' % t for t in d.get('tips') or [])
    rows = [
        ('الموسم', '<ul>%s</ul>' % season if season else NA, link(d.get('season_src'))),
        ('المياه', wv, link(water.get('src'))),
        ('النصائح', '<ul>%s</ul>' % tips if tips else NA, link(d.get('tips_src'))),
    ]
    body = ''.join(
        '\n  <div class="cd-row">\n    <span class="cd-k">%s</span>\n    <div class="cd-v">%s</div>\n'
        '    <span class="cd-src"><i>المصدر:</i> %s</span>\n  </div>\n' % r for r in rows)
    open_tag = '<section class="wrap" id="cropdata">' if preview else '<section class="t-sec" id="cropdata">'
    wrap = '' if preview else '<div class="w">'
    close = '' if preview else '</div>'
    inner = ('<div class="cd-box">\n'
             '  <h2 class="cd-h">%s</h2>\n'
             '  <p class="cd-sub">كل رقم جنبه نوع مصدره ولينكه. الأرقام اللي مش لها مصدر بتتكتب «مش متاح».</p>\n'
             '%s\n'
             '  <p class="cd-foot">الخانات اللي مالهاش مصدر في البيانات المتاحة: مش متاح.</p>\n'
             '</div>') % (d.get('title') or 'بيانات المحصول', body)
    return START + open_tag + CSS + wrap + inner + close + '</section>' + END + '\n'


def main():
    data = json.load(io.open(os.path.join(ROOT, 'data/crop-cropdata.json'), encoding='utf-8'))
    n = 0
    targets = [(os.path.join(ROOT, 'crop-%s.html' % key), False) for key in data]
    targets += [(os.path.join(ROOT, 'preview', 'crop-%s.html' % key), True) for key in data]
    for path, preview in targets:
        key = os.path.basename(path)[5:-5]
        d = data[key]
        if not os.path.exists(path):
            print('missing page', path); continue
        s = io.open(path, encoding='utf-8').read()
        block = build(d, preview)
        if START in s and END in s:
            a = s.index(START); b = s.index(END) + len(END)
            s = s[:a] + block.rstrip('\n') + s[b:]
        else:
            # remove a hand-inserted block that predates the markers
            if 'id="cropdata"' in s:
                i = s.index('id="cropdata"')
                st = s.rfind('<section', 0, i)
                en = s.find('</section>', i) + len('</section>')
                if 'cropdata:start' not in s[st:en]:
                    s = s[:st] + s[en:]
            anchor = '<section class="wrap pgc">' if preview else '<section class="t-sec" id="symptoms">'
            if anchor in s:
                s = s.replace(anchor, block + anchor, 1)
            else:
                s = s.replace('</main>', block + '</main>', 1)
        io.open(path, 'w', encoding='utf-8').write(s)
        n += 1
    print('cropdata blocks:', n)


if __name__ == '__main__':
    main()
