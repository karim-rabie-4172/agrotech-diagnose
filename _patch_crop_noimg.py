import io

p = '_build_crop_page.py'
s = io.open(p, encoding='utf-8').read()

anchor = """    sec_cycle = nav_cycle = ''"""
assert s.count(anchor) == 1
BLOCK = '''    # ---- قسم منفصل: مداخل المحصول اللي ملهاش صورة (أو صورتها أقل من 700) ----
    _noimg = []
    for e in (cc.get('entries') or []):
        if not isinstance(e, dict) or not (e.get('name_ar') or '').strip():
            continue
        _k = '%s|%s' % (key, (e.get('id') or '').strip())
        _ok = any(ok_img(clean_img(c)) for c in (e.get('img'), e.get('img2'), e.get('img3')))
        if not _ok:
            _ok = any(ok_img(clean_img(g.get('src') if isinstance(g, dict) else g)) for g in (e.get('imgs') or []))
        if _ok and _k not in HIDDEN_XC:
            continue
        _noimg.append(e)
    if _noimg:
        _rows = []
        for e in _noimg:
            _ctl = e.get('control') if isinstance(e.get('control'), dict) else {}
            _tb = [str(_ctl(k) or '').strip() if callable(_ctl) else str(_ctl.get(k) or '').strip() for k in ('cultural', 'biological')]
            _t = re.sub(r'\\s+', ' ', ' '.join([x for x in _tb if x]))[:420]
            _ef = efficacy_of(e)
            _ac = ''
            if _ef:
                _bits = []
                for a in _ef['actives'][:12]:
                    nm = (a['ar'] + ((' (%s)' % a['a']) if a['a'] else '')) if a['ar'] else a['a']
                    rt = active_rate(a)
                    line = (nm + (' — ' + rt if rt else '')) if nm else rt
                    if line:
                        _bits.append('<span style="display:block;padding:1px 0">• %s</span>' % esc(line))
                if _bits:
                    _ac = ('<div style="margin-top:6px;font-size:11.5px;background:#eef3ea;border-radius:8px;padding:6px 9px">'
                           '<b style="display:block;margin-bottom:3px">%s</b>%s</div>' % (esc(_ef['title']), ''.join(_bits)))
            _sy = re.sub(r'\\s+', ' ', str(e.get('symptoms') or '')).strip()
            _rows.append('<details class="t-fold"><summary><span style="flex:1">%s</span>'
                         '<span class="num" style="background:#fbe9d6;color:#8a4b1e">من غير صورة</span></summary>'
                         '<div class="t-fold-in">%s%s%s</div></details>' % (
                             esc(e.get('name_ar') or ''),
                             ('<p style="margin:0 0 6px"><b>الأعراض:</b> %s</p>' % esc(_sy[:600])) if _sy else '',
                             ('<p style="margin:0 0 6px;background:#f7f4ec;border:1px solid #e6e0cf;border-radius:8px;padding:6px 9px"><b>العلاج الزراعي والحيوي:</b> %s</p>' % esc(_t)) if _t else '',
                             _ac))
        sec_sym += ('<div class="w" style="margin-top:14px">'
                    '<details class="t-fold" id="noimg"><summary><span style="flex:1">أمراض من غير صورة</span>'
                    '<span class="num" style="background:#8a4b1e;color:#fff">%d</span></summary>'
                    '<div class="t-fold-in"><p style="margin:0 0 10px;font-size:12.5px;color:#6b7a70">'
                    'المداخل دي بياناتها كاملة على الموقع لكن ملهاش صورة على نفس المحصول لحد الآن، فمش ظاهرة في الكروت المصوّرة.</p>%s</div>'
                    '</details></div>' % (len(_noimg), ''.join(_rows)))

    sec_cycle = nav_cycle = \'\''''
s = s.replace(anchor, BLOCK, 1)
io.open(p, 'w', encoding='utf-8').write(s)
print('crop pages: no-image fold added')
