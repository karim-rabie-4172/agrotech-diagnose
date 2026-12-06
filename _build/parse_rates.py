#!/usr/bin/env python3
"""Parse the approved pesticide tables (pdf/pest-*.pdf) into data/rates.json.

Each row: crop, pest, trade name, active ingredient, rate text, normalised rate
(value + unit + basis), pre-harvest interval (days), source book page, pdf file/page.
"""
import json, os, re, subprocess, sys

REPO = os.environ.get("AGROTECH_REPO", "/downloads/agrotech-repo")
PDF = os.path.join(REPO, "pdf")
OUT = os.path.join(REPO, "data", "rates.json")
BIDI = dict.fromkeys(map(ord, "\u202a\u202b\u202c\u202d\u202e\u200e\u200f\u2066\u2067\u2068\u2069"), None)

def crop_from_pdf(path):
    """Crop name from the PDF's own title line: '<crop> — جدول المبيدات'."""
    txt = subprocess.run(["pdftotext", "-f", "1", "-l", "1", path, "-"],
                         capture_output=True, text=True).stdout.translate(BIDI)
    for ln in txt.splitlines():
        c = ln.strip()
        if "جدول المبيدات" in c and "—" in c:
            name = c.split("—")[0].strip()
            if name:
                return name
    return None


def discover_pdfs():
    """Every pest table in pdf/, crop name read from the PDF itself."""
    out = {}
    for fn in sorted(os.listdir(PDF)):
        if not (fn.startswith("pest-") and fn.endswith(".pdf")):
            continue
        crop = crop_from_pdf(os.path.join(PDF, fn))
        if crop:
            out[fn] = crop
    return out

SKIP_PREFIX = ("صفحة", "اجرو تيك", "المصدر", "الطماطم", "البطاطس", "الفلفل", "الباذنجان",
               "الخيار", "الكوسة", "البامية", "فترة الأمان", "المعدل", "(يوم)", "جدول",
               "المعتمدة", "ملاحظات")


def clean(s):
    return s.translate(BIDI).strip()


def parse_rate(raw):
    """Return dict(value, unit, basis, note) from a rate string."""
    t = raw.replace("\u200f", "").replace("\u200e", "")
    t = re.sub(r"\s+", " ", t).strip()
    note = ""
    if "صوب" in t:
        note = "صوب"
    m = re.search(r"(\d+(?:[.,]\d+)?)\s*(كجم|جم|سم3|سم|لتر|مل)", t)
    if not m:
        m2 = re.search(r"(\d+(?:[.,]\d+)?)", t)
        if not m2:
            return None
        return {"value": float(m2.group(1).replace(",", ".")), "unit": "", "basis": "", "note": note, "raw": t}
    value = float(m.group(1).replace(",", "."))
    unit = m.group(2)
    if unit == "سم":
        unit = "سم3"
    if re.search(r"100\s*/\s*لتر|/\s*100\s*لتر|100لتر", t):
        basis = "per100L"
    elif "فدان" in t:
        basis = "perFeddan"
    elif "لتر" in t:
        basis = "per100L"
    else:
        basis = ""
    return {"value": value, "unit": unit, "basis": basis, "note": note, "raw": t}


def parse_pdf(path, crop):
    txt = subprocess.run(["pdftotext", "-layout", path, "-"], capture_output=True, text=True).stdout
    pages = txt.split("\f")
    rows, pest, pending = [], None, None
    for pi, page in enumerate(pages, 1):
        if not page.strip():
            continue
        for ln in page.splitlines():
            c = clean(ln)
            if not c:
                continue
            parts = [x.strip() for x in re.split(r"\s{2,}", c) if x.strip()]
            if not parts:
                continue
            joined = " ".join(parts)
            # pest heading: a short single-part line that is not a known header
            if len(parts) == 1 and not parts[0].startswith(SKIP_PREFIX) and len(parts[0]) < 40 \
                    and not re.match(r"^\d", parts[0]):
                pest = parts[0]
                continue
            if joined.startswith(SKIP_PREFIX):
                continue
            if len(parts) >= 5 and parts[0].isdigit() and parts[1].isdigit():
                rate = parse_rate(parts[2])
                if rate is None:
                    continue
                rows.append({
                    "crop": crop, "pest": pest or "", "trade": parts[4], "active": parts[3],
                    "rate": rate, "phi": int(parts[1]), "book_page": parts[0],
                    "file": os.path.basename(path), "pdf_page": pi,
                })
                pending = None
            elif len(parts) == 3 and parts[0].isdigit() and parts[1].isdigit():
                rate = parse_rate(parts[2])
                if rate is None:
                    continue
                act, trade = "", ""
                if pending and len(pending) >= 2:
                    act, trade = pending[0], pending[-1]
                rows.append({
                    "crop": crop, "pest": pest or "", "trade": trade, "active": act,
                    "rate": rate, "phi": int(parts[1]), "book_page": parts[0],
                    "file": os.path.basename(path), "pdf_page": pi,
                })
                pending = None
            elif len(parts) == 2 and not parts[0].isdigit():
                pending = parts
    return rows


def main():
    all_rows = []
    crops = discover_pdfs()
    print("pest tables found:", len(crops))
    for fn, crop in crops.items():
        p = os.path.join(PDF, fn)
        if not os.path.exists(p):
            print("missing", fn)
            continue
        rows = parse_pdf(p, crop)
        print(f"{fn}: {len(rows)} rows")
        all_rows.extend(rows)
    all_rows = [r for r in all_rows if r["trade"] or r["active"]]
    print("total rows:", len(all_rows))
    no_rate = [r for r in all_rows if r["rate"]["basis"] == ""]
    no_trade = [r for r in all_rows if not r["trade"]]
    print("rows without basis:", len(no_rate), "without trade name:", len(no_trade))
    if "--apply" in sys.argv:
        json.dump(all_rows, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print("wrote", OUT)
    return 0


if __name__ == "__main__":
    sys.exit(main())
