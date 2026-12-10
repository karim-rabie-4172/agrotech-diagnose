def hub_page():
    gkeys = [g for g in ('veg', 'fruit', 'field') if g in groups]
    gbtns = ''.join('<button type="button" class="pg-btn pg-group" data-g="%s">%s</button>'
                    % (g, html.escape(groups[g]['name'])) for g in gkeys)
    cropbtns = {}
    secs = ''
    for g in gkeys:
        btns = ''
        for crop in groups[g]['crops']:
            if not photos.get(crop):
                continue
            nm = html.escape(content[crop].get('name_ar', crop))
            items = photos[crop]
            byentry = {}
            for ph in items:
                byentry.setdefault(ph['entry'], []).append(ph)
            cards = ''.join(card(crop, e, ph) for e in byentry for ph in byentry[e])
            kinds = []
            for e in byentry:
                k = entry_of(crop, e)
                kk = (k.get('kind') if k else '') or 'غير محدد'
                kk = {'فطر': 'مرض فطري', 'فطري': 'مرض فطري', 'آفة حيوانية': 'حيوان'}.get(kk, kk)
                if kk not in kinds:
                    kinds.append(kk)
            chips = ''.join('<button type="button" class="pg-chip" data-kf="%s">%s</button>'
                            % (html.escape(k, quote=True), html.escape(k)) for k in kinds)
            btns += ('<button type="button" class="pg-btn pg-crop" data-crop="%s">%s<span>%d صورة</span></button>'
                     % (crop, nm, len(items)))
            secs += SEC_TPL.format(crop=crop, nm=nm, n=len(items), chips=chips, cards=cards)
        if not btns:
            btns = '<p class="pg-soon">الصور بتتضاف على مراحل.</p>'
        cropbtns[g] = btns

    body = '<div class="pg-wrap">'
    body += '<p class="pg-lead"><a href="index.html">الرئيسية</a> · صور الأمراض</p>'
    body += '<h1 style="font-size:21px;margin:0 0 4px">صور الأمراض</h1>'
    body += ('<p class="pg-lead">اختار القسم، بعدها المحصول، بعدها المرض. '
             'اضغط على أي صورة تفتح بالحجم الكامل ومعاها الأعراض ومقترحات المكافحة.</p>')
    body += '<div class="pg-grid">%s</div>' % gbtns
    for g in gkeys:
        body += '<div class="pg-crops" data-g="%s">%s</div>' % (g, cropbtns[g])
    body += '<div class="pg-secs">%s</div>' % secs
    body += LIGHTBOX
    body += HUB_JS
    body += '</div>'
    return head('صور الأمراض', 'صور أمراض المحاصيل مع الأعراض ومقترحات المكافحة.', 'photos.html') + body + TAIL


