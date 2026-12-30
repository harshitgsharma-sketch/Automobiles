"""Price-increase mentions in FADA's monthly retail press releases -> knowledge/research/data/fada_price_mentions.csv

Rule from the pre-registration (knowledge/research/preregistration/2026-12-30-recalls-and-timing.md, T2):
a release "reports a price increase" when its text matches PRICE_UP. The month counted is the month the
increase is said to take effect (a month name after from/effective/in/since/w.e.f. in the same sentence);
where none is stated, the release month. Each distinct (release, effective month) is one row.

Needs the PDF text cache written by fada_parse.py (cache/fada/txt). Stdlib only.
"""
import csv, pathlib, re

PRICE_UP = re.compile(r"price (hike|increase|rise)s?|increase(d)? (in )?(their |vehicle |car )?prices|hike in prices|price hikes?", re.I)
MONTHS = ["january", "february", "march", "april", "may", "june", "july", "august", "september", "october", "november", "december"]
EFFECTIVE = re.compile(r"\b(?:from|effective|in|since|w\.e\.f\.?|starting)\s+(?:the\s+)?(?:month\s+of\s+)?(" + "|".join(MONTHS) + r")\b", re.I)
TXT = pathlib.Path("cache/fada/txt")
OUT = pathlib.Path("knowledge/research/data/fada_price_mentions.csv")

def sentences(text):
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+|\n\s*\n", re.sub(r"[ \t]+", " ", text)) if s.strip()]

def mentions(text, release_month):
    out = []
    for s in sentences(text):
        if not PRICE_UP.search(s): continue
        eff = [m.lower() for m in EFFECTIVE.findall(s)]
        months = sorted({MONTHS.index(m) + 1 for m in eff}) or [int(release_month[5:7])]
        for mo in months:
            out.append((mo, "stated" if eff else "release month", " ".join(s.split())[:160]))
    return out

def build():
    rows, seen = [], set()
    for r in csv.DictReader(open("knowledge/research/data/fada_releases.csv", encoding="utf-8")):
        tf = TXT / (pathlib.Path(r["file"]).stem + ".txt")
        if not tf.exists(): continue
        for mo, basis, excerpt in mentions(tf.read_text(encoding="utf-8", errors="replace"), r["release_month"]):
            if (r["release_month"], mo) in seen: continue
            seen.add((r["release_month"], mo))
            rows.append({"release_month": r["release_month"], "effective_month": mo, "basis": basis, "excerpt": excerpt,
                         "source_url": r["url"], "accessed": r["accessed"]})
    with OUT.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["release_month", "effective_month", "basis", "excerpt", "source_url", "accessed"])
        w.writeheader(); w.writerows(rows)
    return rows

if __name__ == "__main__":
    rows = build()
    print(f"{len(rows)} price-increase mentions in {len({r['release_month'] for r in rows})} releases")
