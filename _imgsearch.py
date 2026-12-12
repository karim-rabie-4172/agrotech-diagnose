# -*- coding: utf-8 -*-
"""بحث صور Wikimedia Commons لكل مرض ناقص: يطبع مرشحين (عرض + رخصة + مؤلف)."""
import json, subprocess, urllib.parse, sys

UA = 'AgroTechSiteBot/1.0 (https://karim-rabie-4172.github.io/agrotech-diagnose/; kemorabiee115@gmail.com)'

Q = [
 ('lettuce-1', 'damping off seedling Pythium'),
 ('lettuce-1b', 'Pythium ultimum seedling'),
 ('lettuce-4', 'Sclerotinia sclerotiorum lettuce'),
 ('lettuce-4b', 'lettuce drop Sclerotinia'),
 ('lettuce-5', 'Rhizoctonia solani root rot'),
 ('lettuce-6', 'Rhizoctonia solani lettuce'),
 ('lettuce-7', 'Septoria lactucae'),
 ('lettuce-8', 'bacterial soft rot lettuce'),
 ('lettuce-9', 'Lettuce mosaic virus'),
 ('zucchini-1', 'damping off cucumber seedling'),
 ('zucchini-4', 'Didymella bryoniae'),
 ('zucchini-6', 'bacterial soft rot cucurbit'),
 ('zucchini-7', 'Sclerotinia sclerotiorum squash'),
 ('zucchini-8', 'Pythium root rot cucumber'),
 ('zucchini-9', 'Zucchini yellow mosaic virus'),
 ('zucchini-10', 'blossom end rot'),
 ('eggplant-1', 'damping off eggplant'),
 ('eggplant-3', 'Fusarium wilt eggplant'),
 ('eggplant-6', 'powdery mildew eggplant'),
 ('eggplant-7', 'Botrytis cinerea eggplant'),
 ('eggplant-8', 'Rhizoctonia root rot eggplant'),
 ('eggplant-10', 'eggplant mosaic virus'),
 ('cucumber-8', 'Fusarium wilt cucumber'),
 ('cucumber-10', 'Cucumber mosaic virus'),
 ('cucumber-2', 'Pseudoperonospora cubensis cucumber'),
 ('cucumber-4', 'gummy stem blight cucumber'),
]

def api(params):
    url = 'https://commons.wikimedia.org/w/api.php?' + urllib.parse.urlencode(params)
    r = subprocess.run(['curl','-s','-m','40','-A',UA,url], capture_output=True, text=True)
    try:
        return json.loads(r.stdout)
    except Exception:
        return {}

for key, q in Q:
    d = api({'action':'query','format':'json','generator':'search','gsrsearch':'filetype:bitmap ' + q,
             'gsrnamespace':'6','gsrlimit':'8','prop':'imageinfo','iiprop':'url|size|extmetadata','iiurlwidth':'800'})
    pages = (d.get('query') or {}).get('pages') or {}
    print('=' * 6, key, '|', q)
    for p in pages.values():
        ii = (p.get('imageinfo') or [{}])[0]
        md = ii.get('extmetadata') or {}
        lic = (md.get('LicenseShortName') or {}).get('value','')
        art = (md.get('Artist') or {}).get('value','')
        art = subprocess.run(['python3','-c','import sys,re;print(re.sub("<[^>]+>","",sys.argv[1])[:60])',art],capture_output=True,text=True).stdout.strip()
        w = ii.get('width') or 0
        if w < 700:
            continue
        print('  %-58s w=%-5d %-22s %s' % (p.get('title','')[:58], w, lic[:22], art))
        print('     ', ii.get('url',''))
