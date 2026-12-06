#!/usr/bin/env python3
"""Install a batch of PDF library cards into the Agro Tech site.

Usage:
  python3 install_batch.py spec.json [--apply]

Spec:
{
  "cards": [
    {"id":"c-pest-mango-4", "pdf":"pdf/pest-mango-4.pdf",
     "anchor":"c-mango-10", "after":true,
     "tag":"جدول مبيدات", "title":"المانجو — جدول المبيدات المعتمدة",
     "desc":"...", "dl":"اجرو-تيك-جدول-مبيدات-المانجو.pdf",
     "icon":"table"}
  ]
}
icon: doc | table | book  (default doc)
Page count is read from the PDF with pdfinfo when available, else from --pages in the card.
Dry run by default: reports what would change. --apply writes library.html + sitemap.xml.
"""
import json, os, re, subprocess, sys

REPO = os.environ.get("AGROTECH_REPO", "/downloads/agrotech-repo")
LIB = os.path.join(REPO, "library.html")
SITEMAP = os.path.join(REPO, "sitemap.xml")
BASE = "https://karim-rabie-4172.github.io/agrotech-diagnose/"
SECTIONS = ["veg", "field", "fruit", "general", "fert", "refs"]

ICONS = {
    "doc": '<svg viewBox="0 0 24 24" stroke-linecap="round" stroke-linejoin="round"><path d="M7 3h7l4 4v14H7z"/><path d="M14 3v4h4"/><path d="M9.5 12h6M9.5 16h4"/></svg>',
    "table": '<svg viewBox="0 0 24 24" stroke-linecap="round" stroke-linejoin="round"><path d="M4 5h16v14H4z"/><path d="M4 10h16M9 10v9"/></svg>',
    "book": '<svg viewBox="0 0 24 24" stroke-linecap="round" stroke-linejoin="round"><path d="M4 19V5a2 2 0 0 1 2-2h12v16H6a2 2 0 0 0-2 2z"/><path d="M8 8h8M8 12h6"/></svg>',
}
EYE = '<svg viewBox="0 0 24 24" stroke-linecap="round" stroke-linejoin="round"><path d="M2 12s3.5-7 10-7 10 7 10 7-3.5 7-10 7-10-7-10-7z"/><circle cx="12" cy="12" r="3"/></svg>'
DOWN = '<svg viewBox="0 0 24 24" stroke-linecap="round" stroke-linejoin="round"><path d="M12 4v10"/><path d="m8 11 4 4 4-4"/><path d="M5 19h14"/></svg>'


def pages_word(n):
    if n == 1:
        return "صفحة واحدة"
    if 3 <= n <= 10:
        return f"{n} صفحات"
    return f"{n} صفحة"


def pdf_pages(path, fallback):
    try:
        out = subprocess.run(["pdfinfo", path], capture_output=True, text=True).stdout
        m = re.search(r"^Pages:\s+(\d+)", out, re.M)
        if m:
            return int(m.group(1))
    except FileNotFoundError:
        pass
    return fallback


def card_html(c, n):
    icon = ICONS.get(c.get("icon", "doc"), ICONS["doc"])
    pw = pages_word(n)
    return (
        f'      <div class="lib-card" id="{c["id"]}"><a class="card-open" href="{c["pdf"]}" target="_blank" rel="noopener">\n'
        f'        <div class="lib-top"><span class="ico">{icon}</span><span class="count">{pw}</span></div>\n'
        f'        <span class="tag">{c["tag"]}</span>\n'
        f'        <h3>{c["title"]}</h3>\n'
        f'        <p>{c["desc"]}</p>\n'
        f'        </a><div class="card-actions"><a class="view" href="{c["pdf"]}" target="_blank" rel="noopener">{EYE}<span>عرض</span></a>'
        f'<a class="dl" href="{c["pdf"]}" download="{c["dl"]}">{DOWN}<span>تحميل PDF · {pw}</span></a></div>\n'
        f'      </div>\n'
    )


def section_counts(html):
    """Count lib-cards in each section, keyed by section id."""
    counts = {}
    bounds = []
    for sid in SECTIONS:
        m = re.search(r'<div class="group-head" id="%s">' % sid, html)
        bounds.append((sid, m.start() if m else None))
    for i, (sid, start) in enumerate(bounds):
        if start is None:
            counts[sid] = None
            continue
        end = len(html)
        for _, nxt in bounds[i + 1:]:
            if nxt is not None and nxt > start:
                end = nxt
                break
        counts[sid] = html.count('class="lib-card"', start, end)
    return counts


def main():
    spec_path = sys.argv[1]
    apply = "--apply" in sys.argv
    spec = json.load(open(spec_path, encoding="utf-8"))
    html = open(LIB, encoding="utf-8").read()
    original = html
    report = []

    for c in spec["cards"]:
        pdf_path = os.path.join(REPO, c["pdf"])
        if not os.path.exists(pdf_path):
            print(f"FAIL missing pdf {c['pdf']}")
            return 1
        if f'id="{c["id"]}"' in html:
            print(f"SKIP {c['id']} already present")
            continue
        anchor = c["anchor"]
        anchor_re = re.compile(r'      <div class="lib-card" id="%s">.*?\n      </div>\n' % re.escape(anchor), re.S)
        m = anchor_re.search(html)
        if not m:
            print(f"FAIL anchor {anchor} not found for {c['id']}")
            return 1
        n = pdf_pages(pdf_path, c.get("pages", 0))
        block = card_html(c, n)
        pos = m.end() if c.get("after", True) else m.start()
        html = html[:pos] + block + html[pos:]
        report.append(f"  + {c['id']}  ({pages_word(n)})  {'after' if c.get('after', True) else 'before'} {anchor}")

    counts = section_counts(html)
    total = sum(v for v in counts.values() if v)
    # nav pills line
    nav = re.search(r'(<a href="#veg">الخضر<em>)\d+( ملف</em></a><a href="#field">الحقلية والبقوليات<em>)\d+( ملف</em></a>'
                    r'<a href="#fruit">الفاكهة<em>)\d+( ملف</em></a><a href="#general">مكافحة عامة<em>)\d+( ملف</em></a>'
                    r'<a href="#fert">الأسمدة<em>)\d+( ملف</em></a><a href="#refs">مراجع المبيدات<em>)\d+( ملف</em></a>)', html)
    if nav:
        html = html[:nav.start()] + (
            nav.group(1) + str(counts["veg"]) + nav.group(2) + str(counts["field"]) + nav.group(3)
            + str(counts["fruit"]) + nav.group(4) + str(counts["general"]) + nav.group(5) + str(counts["fert"])
            + nav.group(6) + str(counts["refs"]) + nav.group(7)) + html[nav.end():]
    for sid in SECTIONS:
        html = re.sub(r'(<div class="group-head" id="%s"><h3>[^<]*</h3><span class="group-count">)\d+( ملف</span>)' % sid,
                      lambda m: m.group(1) + str(counts[sid]) + m.group(2), html)

    # sitemap: 3 pages + every pdf in the repo
    pdfs = sorted(f for f in os.listdir(os.path.join(REPO, "pdf")) if f.endswith(".pdf"))
    today = os.popen("date +%Y-%m-%d").read().strip()
    lines = ['<?xml version="1.0" encoding="UTF-8"?>',
             '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for p in ["", "library.html", "camera.html", "spray.html", "actives.html"]:
        lines.append(f"  <url><loc>{BASE}{p}</loc><lastmod>{today}</lastmod></url>")
    for f in pdfs:
        lines.append(f"  <url><loc>{BASE}pdf/{f}</loc><lastmod>{today}</lastmod></url>")
    lines.append("</urlset>")
    sitemap = "\n".join(lines) + "\n"

    print("cards added:")
    print("\n".join(report) if report else "  (none)")
    print(f"section counts: {counts}  total={total}  pdfs={len(pdfs)}")
    print(f"library.html changed: {html != original}")

    # index.html library total
    idx_path = os.path.join(REPO, "index.html")
    idx = open(idx_path, encoding="utf-8").read()
    new_idx = re.sub(r'(كل المكتبة · )\d+( ملف)', lambda m: m.group(1) + str(total) + m.group(2), idx)
    print(f"index.html total updated: {new_idx != idx}")

    if apply:
        open(LIB, "w", encoding="utf-8").write(html)
        open(idx_path, "w", encoding="utf-8").write(new_idx)
        open(SITEMAP, "w", encoding="utf-8").write(sitemap)
        print("written library.html and sitemap.xml")
    else:
        old_sm = open(SITEMAP, encoding="utf-8").read()
        same = [l for l in old_sm.splitlines() if "<loc>" in l] == [l for l in sitemap.splitlines() if "<loc>" in l]
        print(f"dry run: sitemap loc list identical to current: {same}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
