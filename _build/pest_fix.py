#!/usr/bin/env python3
"""Re-derive the pest name for every rate row from the PDF geometry.

Pest names are section headings rendered in a larger font; each data row
belongs to the nearest heading above it.  Only `pest` is rewritten: the
rate, phi, trade, active and book page keep coming from parse_rates.py.
Rows whose trade name cannot be matched back to the PDF are left with an
empty pest rather than a guess.
"""
import re, html, json, subprocess, os, sys, difflib

REPO = os.environ.get("AGROTECH_REPO", "/downloads/agrotech-repo")
PDF = os.path.join(REPO, "pdf")
RATES = os.path.join(REPO, "data", "rates.json")

HEADER = ("المعتمدة", "الاسم التجاري", "المادة الفعالة", "صفحة", "فترة الأمان",
          "المعدل", "الكتاب", "المصدر", "دليل المحاصيل", "جدول المبيدات",
          "اجرو تيك", "كريم ربيع", "توصيات لجنة")

def unrev(w):
    w = html.unescape(w)
    if re.search(r'[\u0600-\u06FF]', w) and not re.search(r'[A-Za-z0-9]', w):
        return w[::-1]
    return w

def lines_of(pdf, page):
    xml = subprocess.run(['pdftotext','-bbox-layout','-f',str(page),'-l',str(page),pdf,'-'],
                         capture_output=True, text=True).stdout
    out = []
    for m in re.finditer(r'<line xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">(.*?)</line>', xml, re.S):
        x0, y0, x1, y1, body = m.groups()
        ws = [(float(a), float(d) - float(b), unrev(t)) for a, b, c, d, t in
              re.findall(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">(.*?)</word>', body, re.S)]
        if not ws:
            continue
        ws.sort(key=lambda w: -w[0])                     # RTL: rightmost first
        out.append({"y": float(y0), "x0": float(x0), "x1": float(x1),
                    "h": max(h for _, h, _ in ws),
                    "text": " ".join(t for _, _, t in ws).strip(),
                    "nums": [t for _, _, t in ws if re.fullmatch(r'\d+', t)]})
    out.sort(key=lambda l: (l["y"], -l["x1"]))
    return out

def norm_trade(t):
    """Order-insensitive key: split into Arabic runs and latin/digit runs, sort them."""
    t = re.sub(r'[%\u200f\u200e]', ' ', (t or '')).lower()
    chunks = re.findall(r'[\u0600-\u06FF]+|[a-z0-9.]+', t)
    return '|'.join(sorted(chunks))

def page_map(pdf, page):
    """Return [(trade_text, pest)] for the data rows of one page."""
    lines = lines_of(pdf, page)
    heads = [l for l in lines
             if 20 <= l["h"] <= 32 and re.search(r'[\u0600-\u06FF]', l["text"])
             and not re.search(r'[A-Za-z%0-9]', l["text"])
             and not any(w in l["text"] for w in HEADER)]
    # row anchors: a line carrying a small page number on the far left
    anchors = [l for l in lines if l["nums"] and l["x0"] < 70 and l["h"] <= 19
               and not any(w in l["text"] for w in HEADER)]
    cells = {i: [] for i in range(len(anchors))}
    for l in lines:
        if l["x0"] <= 455 or l["h"] > 19 or any(w in l["text"] for w in HEADER):
            continue
        best, bd = None, 99
        for i, a in enumerate(anchors):
            d = abs(l["y"] - a["y"])
            if d < bd:
                best, bd = i, d
        if best is not None and bd <= 18:
            cells[best].append(l)
    rows = []
    for i, a in enumerate(anchors):
        cell = sorted(cells[i], key=lambda l: l["y"])
        trade = " ".join(l["text"] for l in cell).strip()
        if not trade:
            continue
        prev = [h for h in heads if h["y"] < a["y"] - 2]
        rows.append((trade, prev[-1]["text"] if prev else ""))
    return rows, heads

# Three rows whose trade name is split across two lines in the PDF: the section
# heading above them was read directly from the page text and is set here.
OVERRIDE = {
    ("pest-potato-11.pdf", 3, "كورنر"): "معاملة بذرة",
    ("pest-strawberry-11.pdf", 2, "ساندوشين جولد SC%42.47"): "العنكبوت الأحمر",
    ("pest-strawberry-11.pdf", 3, "فاست ماكس سوبر SC%8.4"): "العنكبوت الأحمر",
}

def main():
    rows = json.load(open(RATES, encoding="utf-8"))
    by_file = {}
    for r in rows:
        by_file.setdefault(r["file"], []).append(r)
    changed, blank, missed = 0, [], []
    for fn, frows in by_file.items():
        pdf = os.path.join(PDF, fn)
        for pg in sorted({r["pdf_page"] for r in frows}):
            geo, heads = page_map(pdf, pg)
            prows = [r for r in frows if r["pdf_page"] == pg]
            gmap = {norm_trade(t): p for t, p in geo}
            for r in prows:
                k = norm_trade(r["trade"])
                pest = gmap.get(k)
                if pest is None:
                    # fall back to containment: one key holds the other's chunks
                    ka = set(k.split('|'))
                    for gk, gp in gmap.items():
                        gb = set(gk.split('|'))
                        if len(ka & gb) >= max(2, min(len(ka), len(gb)) - 1) and (ka & gb):
                            pest = gp
                            break
                if pest is None:
                    cand = difflib.get_close_matches(k, list(gmap), n=1, cutoff=0.7)
                    pest = gmap[cand[0]] if cand else None
                if pest is None:
                    pest = OVERRIDE.get((r["file"], r["pdf_page"], r["trade"]))
                if pest is None:
                    missed.append((r, len(geo)))
                    continue
                pest = pest.strip()
                if not pest:
                    blank.append(r)
                if r.get("pest") != pest:
                    r["pest"] = pest
                    changed += 1
    print("changed:", changed, "| blank:", len(blank), "| unmatched:", len(missed))
    if "--apply" in sys.argv and not missed:
        json.dump(rows, open(RATES, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print("wrote", RATES)
    for r, n in missed[:12]:
        print("MISS", r["file"], "p"+str(r["pdf_page"]), "geo_rows", n, "|", r["trade"])
    for r in blank[:12]:
        print("BLANK", r["file"], "p"+str(r["pdf_page"]), r["trade"])

if __name__ == "__main__":
    main()
