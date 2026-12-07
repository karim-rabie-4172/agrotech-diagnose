# -*- coding: utf-8 -*-
"""يبني data/products.json: كل مستحضر (اسم تجاري) مع مادته الفعالة والمحاصيل المسجّل عليها والمعدل وفترة الأمان."""
import json, re, hashlib

def norm(s):
    s = str(s or "")
    s = re.sub(r'[\u064B-\u0652\u0670\u0640]', '', s)
    s = re.sub(r'[\u0623\u0625\u0622\u0671]', 'ا', s)
    s = s.replace('\u0649', 'ي').replace('\u0629', 'ه').replace('\u0624','و').replace('\u0626','ي')
    return re.sub(r'\s+', ' ', s).strip().lower()

def clean_trade(t):
    t = str(t or '')
    t = re.sub(r'[\u0660-\u0669]', '', t)
    t = re.sub(r'\d+(\.\d+)?\s*%', '', t)
    t = re.sub(r'(?<![A-Za-z])(SC|WP|EC|FS|WG|SL|CS|OD|ME|EW|SE|SG|GR|DP|SP|WS|TB|DS)(?![A-Za-z])', '', t, flags=re.I)
    t = re.sub(r'\s+', ' ', t).strip(' -\u2013\u2014%')
    return t

def form_of(t):
    m = re.search(r'(\d+(?:\.\d+)?\s*%)\s*(SC|WP|EC|FS|WG|SL|CS|OD|ME|EW|SE|SG|GR|DP|SP|WS|TB|DS)?', str(t or ''), re.I)
    if not m: return ''
    return (m.group(1) + (' ' + m.group(2).upper() if m.group(2) else '')).strip()

def basekey(part):
    x = re.sub(r'\d+(\.\d+)?\s*%', '', part or '')
    x = x.replace('(', ' ').replace(')', ' ')
    return re.sub(r'\s+', ' ', x).strip().lower()

crops = json.load(open('data/crops.json', encoding='utf-8'))
cropkey = {c['name']: c['key'] for c in crops}
ar = json.load(open('data/actives-ar.json', encoding='utf-8'))
sp = json.load(open('data/spray-program.json', encoding='utf-8'))
lib = json.load(open('data/library.json', encoding='utf-8'))

def active_ar(active):
    parts = []
    for p in (active or '').split('+'):
        v = ar.get(basekey(p))
        if v:
            parts.append(v[0])
    return ' + '.join(parts)

prods = {}

# أعمدة إضافية بتيجي من مصادر جديدة (زي كتاب ٢٠٢٦): رقم تسجيل، شركة، مجموعة
EXTRA_KEYS={
    'reg_no': ['reg_no','registration','registration_no','رقم التسجيل','reg'],
    'company': ['company','agent','distributor','الشركة','الوكيل','التوكيل'],
    'group': ['group','mode_of_action','المجموعة','مجموعة'],
}
def extra_of(d):
    out={}
    if not isinstance(d, dict):
        return out
    for k, aliases in EXTRA_KEYS.items():
        for a in aliases:
            if d.get(a) not in (None, '', '-'):
                out[k]=str(d[a]).strip(); break
    return out

def add(trade, active, form, crop, pest, rate, phi, page, src, file=None, pdf_page=None, extra=None):
    if not trade or not active:
        return
    key = norm(clean_trade(trade)) + '|' + norm(basekey(active))
    p = prods.get(key)
    if not p:
        p = prods[key] = {
            'id': 'p-' + hashlib.sha1(key.encode('utf-8')).hexdigest()[:8],
            'trade': trade.strip(), 'active': active.strip(), 'active_ar': active_ar(active),
            'form': (form or form_of(trade)).strip(), 'crops': [], 'srcs': [],
        }
    if crop and not any(c['crop'] == crop and c.get('rate') == rate for c in p['crops']):
        p['crops'].append({'crop': crop, 'crop_key': cropkey.get(crop, ''), 'pest': pest or '',
                           'rate': rate or '', 'phi': phi if isinstance(phi, int) else None,
                           'page': page, 'src': src, 'file': file or '', 'pdf_page': pdf_page or None})
    if src not in p['srcs']:
        p['srcs'].append(src)
    if not p['form'] and (form or form_of(trade)):
        p['form'] = (form or form_of(trade)).strip()
    if extra:
        x = p.setdefault('x', {})
        for k, v in extra.items():
            if v and not x.get(k):
                x[k] = v

for c in sp['crops']:
    for pest in c['pests']:
        for pr in pest['products']:
            add(pr.get('trade_name'), pr.get('active_ingredient'), pr.get('concentration_formulation'),
                c['crop_ar'], pest['pest_ar'], pr.get('rate'), pr.get('phi_days'), pr.get('page'), 'spray')

for r in lib:
    add(r.get('trade'), r.get('active'), '', r.get('crop'), r.get('pest'), r.get('rate'),
        r.get('phi') if isinstance(r.get('phi'), int) else None, r.get('book_page'), 'library',
        r.get('file'), r.get('pdf_page'))

out = list(prods.values())
for p in out:
    p['n_crops'] = len({c['crop'] for c in p['crops']})
    p['crop_names'] = sorted({c['crop'] for c in p['crops']})
out.sort(key=lambda p: (-p['n_crops'], p['trade']))

meta = {'title_ar': 'دليل المستحضرات',
        'note': 'كل مستحضر هنا منقول من توصيات لجنة المبيدات 2025 المنشورة في مكتبة الموقع. الاسم التجاري والمادة الفعالة والمعدل وفترة الأمان زي ما وردوا في الجداول — راجع ملصق العبوة قبل الاستخدام.',
        'sources': ['data/spray-program.json', 'data/library.json'],
        'updated_at': '2026-12-07', 'count': len(out)}
json.dump({'meta': meta, 'products': out}, open('data/products.json', 'w', encoding='utf-8'),
          ensure_ascii=False, separators=(',', ':'))
print('products', len(out), '| with crops', sum(1 for p in out if p['crops']),
      '| multi-crop', sum(1 for p in out if p['n_crops'] > 1))
print('size KB', round(len(open('data/products.json', encoding='utf-8').read()) / 1024))
print(json.dumps(out[0], ensure_ascii=False)[:600])
