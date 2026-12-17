"""Canonical statistics and crop classes shared by AgroTech pro pages."""
import json
from pathlib import Path

CATEGORIES = {'veg':'خضروات','fruit':'فواكه','field':'محاصيل حقلية'}
ARABIC = str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩')

def ar(value): return str(value).translate(ARABIC)

def data(name): return json.loads(Path(f'data/{name}.json').read_text(encoding='utf-8'))

def stats():
    return (
        (len(data('crops')), 'محصول'),
        (sum(len(s['cards']) for s in data('amrad')['sections']), 'بطاقة تشخيص'),
        (len(data('actives-ar')), 'مادة فعالة'),
        (len(data('book2026')['products']), 'مستحضر · دليل ٢٠٢٦'),
        (len(list(Path().glob('article-*.html'))), 'مقالة'),
    )

def diagnosis_groups():
    """Keep exact diagnosis destinations, regroup crop keys by canonical categories."""
    groups = {k:{'key':k,'title':label,'crops':[]} for k,label in CATEGORIES.items()}
    nav = {c['key']:c for g in data('amrad-nav')['groups'] for c in g['crops']}
    crops = data('crops')
    assert {c['key'] for c in crops} <= nav.keys(), sorted({c['key'] for c in crops} - nav.keys())
    for c in crops:
        groups[c['section']]['crops'].append(nav[c['key']])
    return list(groups.values())
