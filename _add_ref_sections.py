# -*- coding: utf-8 -*-
"""يضيف أقسام الريفرنس الجديد للنسختين preview-a / preview-b:
أشهر أمراض النبات (كروت أفقية) + طرق المكافحة (4 أيقونات) + رأي خبير + أحدث المقالات.
كل الداتا حقيقية من data/ (amrad.json / diseases-index.json / daily-articles.json).
"""
import io
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
MARK = '<!-- ag:ref-sections -->'

PICKS = [
    ('اللفحة المتأخرة في البطاطس', 'البطاطس'),
    ('البياض الدقيقى في العنب', 'العنب'),
    ('سوسة النخيل الحمراء', 'النخيل'),
    ('دودة الحشد الخريفية في الذرة', 'الذرة'),
    ('البياض الزغبي في الخيار', 'الخيار'),
    ('الصدأ الأصفر في القمح', 'القمح'),
    ('(الأنثراكنوز) لفحة الأزهار في المانجو', 'المانجو'),
    ('نيماتودا تعقد الجذور في بنجر السكر', 'بنجر السكر'),
]

ARTICLES = ['whitefly-biotype-actives', 'trichoderma', 'tuta-program', 'water-hardness']


def clip(s, n=96):
    s = re.sub(r'\s+', ' ', (s or '')).strip()
    if len(s) <= n:
        return s
    cut = s[:n]
    for sep in ('، ', '. ', ' '):
        i = cut.rfind(sep)
        if i > 40:
            return cut[:i].strip() + '…'
    return cut.strip() + '…'


def build_cards():
    cand = {o['name']: o for o in json.load(open('/tmp/discand.json'))}
    cards = []
    for name, crop in PICKS:
        o = cand.get(name)
        if not o:
            sys.exit('missing candidate: ' + name)
        href = o['href'].split('?')[0]
        if not os.path.exists(os.path.join(ROOT, href)):
            sys.exit('missing page: ' + href)
        acts = [a for a in (o.get('actives') or []) if a]
        treat = ''
        if acts and o['rate']:
            treat = acts[0] + ' — ' + o['rate']
        elif o['rate']:
            treat = o['rate']
        elif acts:
            treat = acts[0]
        else:
            treat = o['ctl']
        cards.append(dict(name=o['name'], crop=crop, img=o['img'], href=o['href'],
                          sym=clip(o['sym'], 104), treat=clip(treat, 70)))
    return cards


def build_articles():
    arts = {a['id']: a for a in json.load(open(os.path.join(ROOT, 'data/daily-articles.json')))['articles']}
    out = []
    for aid in ARTICLES:
        a = arts[aid]
        href = 'article-%s.html' % aid
        if not os.path.exists(os.path.join(ROOT, href)):
            sys.exit('missing article page: ' + href)
        out.append(dict(title=a['title'], crop=a['crop'], href=href, lead=clip(a.get('lead', ''), 90)))
    return out


CSS = """
/* ---------- ref sections (diseases / ways / expert / articles) ---------- */
.ag-sec{padding:58px 0}
.ag-dis,.ag-exp{background:var(--bg2)}
.ag-ways,.ag-arts{background:var(--bg)}
.ag-head{display:flex;align-items:flex-end;justify-content:space-between;gap:16px;flex-wrap:wrap;margin-bottom:24px}
.ag-head .tt{max-width:660px}
.ag-head h2{font-size:clamp(23px,2.5vw,33px);color:#fff;line-height:1.32;margin-top:8px}
.ag-head h2 em{font-family:'Amiri',Georgia,serif;font-style:normal;color:var(--gold-l);font-weight:700}
.ag-head p{font-size:13.5px;color:var(--mut);margin-top:8px;line-height:1.9}
.ag-head .viewall{margin-inline-start:auto;font-size:13px;font-weight:900;color:var(--gold-l);display:inline-flex;align-items:center;gap:7px;white-space:nowrap}
.ag-head .viewall svg{width:15px;height:15px;stroke:var(--gold);fill:none;stroke-width:2.4}
.ag-drow{display:flex;gap:14px;overflow-x:auto;scroll-snap-type:x mandatory;padding:2px 2px 14px}
.ag-drow::-webkit-scrollbar{height:6px}
.ag-drow::-webkit-scrollbar-thumb{background:rgba(201,169,97,.35);border-radius:99px}
.ag-dc{flex:0 0 272px;scroll-snap-align:start;display:flex;flex-direction:column;background:linear-gradient(180deg,var(--panel2),var(--panel));border:1px solid var(--line);border-radius:16px;overflow:hidden;transition:border-color .2s,transform .2s}
.ag-dc:hover{border-color:var(--line2);transform:translateY(-3px)}
.ag-dc .im{position:relative;height:150px;overflow:hidden;background:#0c1712}
.ag-dc .im img{width:100%;height:100%;object-fit:cover;transition:transform .4s}
.ag-dc:hover .im img{transform:scale(1.04)}
.ag-dc .im:after{content:"";position:absolute;inset:0;background:linear-gradient(180deg,rgba(10,20,16,0) 45%,rgba(10,20,16,.9) 100%)}
.ag-dc .crop{position:absolute;top:10px;inset-inline-start:10px;z-index:2;font-size:10.5px;font-weight:900;color:var(--gold-l);background:rgba(8,17,12,.8);border:1px solid var(--line2);border-radius:999px;padding:3px 9px}
.ag-dc .bd{padding:13px 14px 15px;display:flex;flex-direction:column;gap:8px;flex:1}
.ag-dc h3{font-size:14.5px;font-weight:900;color:#fff;line-height:1.55;min-height:45px}
.ag-dc .ln{font-size:12px;line-height:1.8;color:var(--txt2)}
.ag-dc .ln b{color:var(--gold-l);font-weight:900}
.ag-dc .tr{font-size:12px;line-height:1.8;color:var(--gold-l);font-weight:800}
.ag-dc .tr b{color:var(--gold);font-weight:900}
.ag-dc .go{margin-top:auto;display:inline-flex;align-items:center;gap:6px;font-size:12px;font-weight:900;color:var(--gold-l)}
.ag-dc .go svg{width:14px;height:14px;stroke:var(--gold);fill:none;stroke-width:2.6}
.ag-wgrid{display:grid;grid-template-columns:repeat(4,1fr);gap:14px}
.ag-w{display:flex;flex-direction:column;gap:10px;padding:20px 18px;border-radius:16px;background:linear-gradient(180deg,var(--panel2),var(--panel));border:1px solid var(--line);transition:border-color .2s,transform .2s}
.ag-w:hover{border-color:var(--line2);transform:translateY(-3px)}
.ag-w .wic{width:52px;height:52px;border-radius:50%;display:flex;align-items:center;justify-content:center;background:rgba(201,169,97,.10);border:1px solid var(--line2)}
.ag-w .wic svg{width:24px;height:24px;stroke:var(--gold-l);fill:none;stroke-width:1.7;stroke-linecap:round;stroke-linejoin:round}
.ag-w b{font-size:14.5px;font-weight:900;color:#fff}
.ag-w span{font-size:12.5px;line-height:1.85;color:var(--mut)}
.ag-x{display:grid;grid-template-columns:auto 1fr auto;align-items:center;gap:22px;padding:26px;border-radius:20px;background:linear-gradient(135deg,rgba(201,169,97,.12),rgba(15,29,22,.9));border:1px solid var(--line2)}
.ag-x .xav{width:86px;height:86px;border-radius:50%;overflow:hidden;border:1px solid var(--line2);background:#0c1712;display:flex;align-items:center;justify-content:center}
.ag-x .xav img{width:100%;height:100%;object-fit:cover}
.ag-x h3{font-size:clamp(17px,1.9vw,22px);color:#fff;line-height:1.45;margin-top:6px}
.ag-x p{font-size:13px;color:var(--txt2);margin-top:8px;line-height:1.9;max-width:62ch}
.ag-x .xby{font-size:12px;font-weight:900;color:var(--gold-l);margin-top:10px}
.ag-x .xbtn{height:48px;padding:0 24px;font-size:14px}
.ag-agrid{display:grid;grid-template-columns:repeat(4,1fr);gap:14px}
.ag-a{display:flex;flex-direction:column;gap:8px;padding:18px;border-radius:16px;background:linear-gradient(180deg,var(--panel2),var(--panel));border:1px solid var(--line);transition:border-color .2s,transform .2s}
.ag-a:hover{border-color:var(--line2);transform:translateY(-3px)}
.ag-a .chip{font-size:10.5px;font-weight:900;color:var(--gold-l);background:rgba(201,169,97,.12);border:1px solid var(--line2);border-radius:999px;padding:3px 9px;align-self:flex-start}
.ag-a h3{font-size:14px;font-weight:900;color:#fff;line-height:1.6;min-height:66px}
.ag-a .go{display:inline-flex;align-items:center;gap:6px;font-size:12px;font-weight:900;color:var(--gold-l);margin-top:auto}
.ag-a .go svg{width:14px;height:14px;stroke:var(--gold);fill:none;stroke-width:2.6}
@media (max-width:1000px){
  .ag-wgrid,.ag-agrid{grid-template-columns:repeat(2,1fr)}
  .ag-x{grid-template-columns:auto 1fr;gap:16px}
  .ag-x .xbtn{grid-column:1/-1;justify-content:center;width:100%}
}
@media (max-width:640px){
  .ag-sec{padding:44px 0}
  .ag-dc{flex:0 0 250px}
  .ag-dc .im{height:140px}
  .ag-wgrid,.ag-agrid{grid-template-columns:1fr}
  .ag-x{grid-template-columns:1fr;text-align:center;padding:22px 18px}
  .ag-x .xav{margin:0 auto}
  .ag-head h2{font-size:22px}
  .ag-dc h3{min-height:0}
  .ag-a h3{min-height:0}
}
"""

ARROW = '<svg viewBox="0 0 24 24"><path d="M19 12H5"/><path d="m11 6-6 6 6 6"/></svg>'


def sections_html(cards, arts):
    d = []
    for c in cards:
        d.append(
            '<a class="ag-dc" href="%s"><div class="im"><img src="%s" alt="%s" loading="lazy">'
            '<span class="crop">%s</span></div><div class="bd">'
            '<h3>%s</h3>'
            '<div class="ln"><b>أعراض:</b> %s</div>'
            '<div class="tr"><b>العلاج:</b> %s</div>'
            '<span class="go">تفاصيل المرض %s</span></div></a>'
            % (c['href'], c['img'], c['name'], c['crop'], c['name'], c['sym'], c['treat'], ARROW))

    ways = [
        ('actives.html', '<path d="M9 3h6v4l4 11a2 2 0 0 1-1.9 2.6H6.9A2 2 0 0 1 5 18L9 7Z"/><path d="M9.6 13h4.8"/>',
         'المكافحة الكيميائية', 'المادة الفعالة المناسبة للعَرَض، بالجرعة وفترة الأمان المسجّلة.'),
        ('control.html', '<path d="M12 21c0-6 3-10 9-11 0 7-4 11-9 11Z"/><path d="M12 21C12 15 9 11 3 10c0 7 4 11 9 11Z"/>',
         'المكافحة الحيوية', 'مستحضرات حيوية وأعداء طبيعية تقلل الاعتماد على المبيد.'),
        ('camera.html', '<circle cx="11" cy="11" r="7"/><path d="m20 20-3.6-3.6"/>',
         'التشخيص المبكر', 'صورة العَرَض أول ما يظهر توفّر رشة ووقت ومصاري.'),
        ('control.html', '<path d="M12 3l8 4v6c0 4-3.5 7-8 8-4.5-1-8-4-8-8V7Z"/><path d="m9 12 2 2 4-4"/>',
         'الوقاية', 'دورة زراعية، تقاوي سليمة، تهوية، وريّ معتدل بلا غرق.'),
    ]
    w = []
    for href, icon, t, s in ways:
        w.append('<a class="ag-w" href="%s"><span class="wic"><svg viewBox="0 0 24 24">%s</svg></span>'
                 '<b>%s</b><span>%s</span></a>' % (href, icon, t, s))

    a = []
    for x in arts:
        a.append('<a class="ag-a" href="%s"><span class="chip">%s</span><h3>%s</h3>'
                 '<span class="go">اقرأ المقال %s</span></a>' % (x['href'], x['crop'], x['title'], ARROW))

    return MARK + """
<section class="ag-sec ag-dis"><div class="wrap">
  <div class="ag-head">
    <div class="tt"><span class="eyebrow"><i></i> دليل الأمراض</span>
      <h2>أشهر <em>أمراض النبات</em></h2>
      <p>أعراض وتشخيص وعلاج — من بطاقات الدليل المسجّلة، لكل محصول في مصر.</p></div>
    <a class="viewall" href="amrad.html">عرض جميع الأمراض %s</a>
  </div>
  <div class="ag-drow">
    %s
  </div>
</div></section>

<section class="ag-sec ag-ways"><div class="wrap">
  <div class="ag-head">
    <div class="tt"><span class="eyebrow"><i></i> خطط المكافحة</span>
      <h2>طرق <em>المكافحة</em></h2></div>
    <a class="viewall" href="control.html">اكتشف خطط المكافحة %s</a>
  </div>
  <div class="ag-wgrid">%s</div>
</div></section>

<section class="ag-sec ag-exp"><div class="wrap">
  <div class="ag-x">
    <div class="xav"><img src="images/brand/logo-2026-group.jpg" alt="اجرو تيك جروب"></div>
    <div>
      <span class="eyebrow"><i></i> رأي خبير</span>
      <h3>التشخيص الصح أوفر من رشة غلط</h3>
      <p>ابعت صورة العَرَض على واتساب، ونرد عليك بالتشخيص والمادة الفعالة والجرعة من بيانات الدليل.</p>
      <div class="xby">م. كريم ربيع — مهندس مكافحة آفات، الإسكندرية</div>
    </div>
    <a class="b1 xbtn" href="https://wa.me/201101871185">أرسل صورة الآن %s</a>
  </div>
</div></section>

<section class="ag-sec ag-arts"><div class="wrap">
  <div class="ag-head">
    <div class="tt"><span class="eyebrow"><i></i> من المكتبة</span>
      <h2>أحدث <em>المقالات</em></h2>
      <p>مقالات مكتوبة من بيانات الدليل — مكافحة وتسميد وبرامج رش.</p></div>
    <a class="viewall" href="articles.html">كل المقالات %s</a>
  </div>
  <div class="ag-agrid">%s</div>
</div></section>
""" % (ARROW, '\n    '.join(d), ARROW, '\n    '.join(w), ARROW, ARROW, '\n    '.join(a))


TB_CSS = """
.tb{background:#08110c;border-bottom:1px solid rgba(255,255,255,.07);font-size:11.5px;position:relative;z-index:70}
.tb .in{display:flex;align-items:center;justify-content:space-between;gap:14px;min-height:38px}
.tb .r,.tb .l{display:flex;align-items:center;gap:16px;flex-wrap:wrap}
.tb a,.tb span{display:inline-flex;align-items:center;gap:6px;color:#9FB0A2;font-weight:700}
.tb a:hover{color:var(--gold-l)}
.tb svg{width:13px;height:13px;stroke:var(--gold-d);fill:none;stroke-width:1.9}
.tb .soc a{width:24px;height:24px;border-radius:50%;border:1px solid rgba(255,255,255,.14);display:flex;align-items:center;justify-content:center;padding:0}
.tb .soc a:hover{border-color:var(--gold)}
.tb .soc svg{width:12px;height:12px}
@media (max-width:820px){.tb .r{display:none}.tb .in{justify-content:center}}
"""

TB_HTML = """<div class="tb"><div class="wrap"><div class="in">
  <div class="r">
    <a href="tel:01101871185"><svg viewBox="0 0 24 24"><path d="M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2 2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1.9.3 1.8.6 2.6a2 2 0 0 1-.5 2.1L8.1 9.6a16 16 0 0 0 6 6l1.2-1.2a2 2 0 0 1 2.1-.4c.8.3 1.7.5 2.6.6a2 2 0 0 1 1.7 2Z"/></svg>01101871185</a>
    <a href="mailto:kemorabiee4@gmail.com"><svg viewBox="0 0 24 24"><rect x="2" y="4" width="20" height="16" rx="2"/><path d="m2 7 10 6 10-6"/></svg>kemorabiee4@gmail.com</a>
    <span><svg viewBox="0 0 24 24"><path d="M20 10c0 6-8 12-8 12S4 16 4 10a8 8 0 0 1 16 0Z"/><circle cx="12" cy="10" r="2.6"/></svg>الإسكندرية — مصر</span>
  </div>
  <div class="l soc">
    <a href="https://wa.me/201101871185" aria-label="واتساب"><svg viewBox="0 0 24 24"><path d="M12 2a10 10 0 0 0-8.6 15L2 22l5.2-1.4A10 10 0 1 0 12 2Z"/></svg></a>
    <a href="tel:01101871185" aria-label="اتصال"><svg viewBox="0 0 24 24"><path d="M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2 2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1.9.3 1.8.6 2.6a2 2 0 0 1-.5 2.1L8.1 9.6a16 16 0 0 0 6 6l1.2-1.2a2 2 0 0 1 2.1-.4c.8.3 1.7.5 2.6.6a2 2 0 0 1 1.7 2Z"/></svg></a>
    <a href="mailto:kemorabiee4@gmail.com" aria-label="إيميل"><svg viewBox="0 0 24 24"><rect x="2" y="4" width="20" height="16" rx="2"/><path d="m2 7 10 6 10-6"/></svg></a>
  </div>
</div></div></div>

"""


def patch(path, add_tb):
    s = io.open(path, encoding='utf-8').read()
    if MARK in s:
        s = s[:s.index(MARK)]
        s = s.rstrip() + '\n'
        # remove old css block too
        s = re.sub(r'\n/\* ---------- ref sections.*?\n(?=</style>)', '\n', s, flags=re.S)
    if 'fonts/cairo.css' not in s:
        s = s.replace('<link rel="stylesheet" href="fonts/rubik.css">',
                      '<link rel="stylesheet" href="fonts/rubik.css">\n<link rel="stylesheet" href="fonts/cairo.css">', 1)
    if '</style>' in s:
        s = s.replace('</style>', CSS + '</style>', 1)
    if add_tb and 'class="tb"' not in s:
        s = s.replace('</style>', TB_CSS + '</style>', 1)
        s = s.replace('<header class="hd">', TB_HTML + '<header class="hd">', 1)
        s = s.replace('.hd{position:absolute;top:0;', '.hd{position:absolute;top:38px;', 1)
    s = s.replace('<footer class="ft">', sections_html(CARDS, ARTS) + '\n<footer class="ft">', 1)
    io.open(path, 'w', encoding='utf-8').write(s)
    return path


CARDS = build_cards()
ARTS = build_articles()
if '--dry' in sys.argv:
    for c in CARDS:
        print(c['crop'], '|', c['name'], '|', c['sym'], '|', c['treat'])
    for a in ARTS:
        print('ART', a['crop'], '|', a['title'])
    sys.exit(0)
print(patch(os.path.join(ROOT, 'preview-a.html'), True))
print(patch(os.path.join(ROOT, 'preview-b.html'), False))
