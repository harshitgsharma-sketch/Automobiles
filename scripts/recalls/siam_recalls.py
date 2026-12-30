"""SIAM voluntary recall portal -> knowledge/research/data/recalls_siam.csv

Source: https://www.siam.in/siam-voluntary-recall (public page; SIAM uploads recall data at the
Ministry of Heavy Industries' request "for information accessible to all stakeholders including
public"). The whole list is served on one page, so one GET is enough; no crawling.

    python3 scripts/recalls/siam_recalls.py           # use cache/siam/recall.html if present
    python3 scripts/recalls/siam_recalls.py --fetch   # download it again first

Writes one row per recall campaign with the portal's own fields, plus:
  segment   pv | 2w (from the manufacturer)
  area      keyword-coded defect area (rules below; committed before any test ran)
  models    ladder model ids named in the recall's Model field (alias table below), ';'-joined
Stdlib only.
"""
import csv, datetime, html.parser, pathlib, re, sys, urllib.request

URL = "https://www.siam.in/siam-voluntary-recall"
CACHE = pathlib.Path("cache/siam/recall.html")
OUT = pathlib.Path("knowledge/research/data/recalls_siam.csv")
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Safari/605.1.15"

TWO_WHEEL = ("Motorcycle", "Kawasaki", "Yamaha", "Royal-Enfield", "H-D Motor", "Triumph", "Suzuki Motorcycle")
BRAND = {  # portal manufacturer -> brand used in the analysis
 "BMW India": "BMW", "Fiat India": "Fiat", "Ford India": "Ford", "General Motors": "Chevrolet",
 "Honda Cars": "Honda", "Hyundai": "Hyundai", "Mahindra": "Mahindra", "Maruti": "Maruti Suzuki",
 "Mercedes": "Mercedes-Benz", "Nissan": "Nissan", "Renault": "Renault", "Skoda": "Skoda-VW",
 "Toyota": "Toyota", "Tata Motors": "Tata", "Kia": "Kia", "Volvo": "Volvo",
}

AREA = [  # first match wins; order matters
 ("airbag/restraint", r"air ?bag|seat ?belt|pretension|restraint|inflator"),
 ("brakes", r"brake|abs\b|caliper|vacuum pump"),
 ("steering/suspension", r"steering|suspension|tie rod|track rod|wheel hub|knuckle|axle|ball joint"),
 ("fuel/engine", r"fuel|engine|injector|turbo|cooling|radiator|oil|camshaft|crankshaft|timing|transmission|gear|clutch|cng|exhaust|catalytic"),
 ("electrical/software", r"software|electric|wiring|harness|ecu|battery|sensor|fuse|connector|motor generator|reflash|update|light|lamp|instrument|display|charger|circuit"),
 ("body/other", r"."),
]

ALIASES = {  # ladder model id -> patterns matched (case-insensitive) in the recall's Model field
 "altok10": r"alto ?k10", "spresso": r"s-?presso", "celerio": r"celerio", "wagonr": r"wagon ?r", "swift": r"\bswift\b(?! ?dzire)",
 "dzire": r"dzire", "baleno": r"baleno", "brezza": r"brezza", "ertiga": r"ertiga", "xl6": r"\bxl6\b", "ciaz": r"ciaz",
 "grandvitara": r"grand vitara", "fronx": r"fronx", "jimny": r"jimny", "invicto": r"invicto", "ignis": r"ignis", "eeco": r"\beeco\b",
 "grandi10": r"grand i10|i10 nios", "i20": r"\bi20\b", "venue": r"\bvenue\b", "verna": r"verna", "creta": r"creta", "alcazar": r"alcazar",
 "tucson": r"tucson", "exter": r"\bexter\b", "aura": r"\baura\b",
 "city": r"\bcity\b", "amaze": r"amaze", "elevate": r"elevate",
 "tiago": r"tiago", "tigor": r"tigor", "nexon": r"nexon", "punch": r"\bpunch\b", "altroz": r"altroz", "harrier": r"harrier", "safari": r"safari", "curvv": r"curvv",
 "xuv3xo": r"xuv ?3xo|xuv ?300", "xuv7xo": r"xuv ?7xo|xuv ?700", "scorpion": r"scorpio", "thar": r"\bthar\b", "bolero": r"bolero",
 "seltos": r"seltos", "sonet": r"sonet", "carens": r"carens", "carnival": r"carnival", "syros": r"syros",
 "slavia": r"slavia", "kushaq": r"kushaq", "kylaq": r"kylaq", "virtus": r"virtus", "taigun": r"taigun",
 "innovacrysta": r"innova crysta|crysta", "hycross": r"hycross", "fortuner": r"fortuner", "hyryder": r"hyryder", "glanza": r"glanza",
 "camry": r"camry",
 # luxury makers on the portal (Mercedes-Benz, BMW, Volvo); added 2026-12-30 before the recall tests ran
 "cclass": r"\bc ?[-–]? ?class|\bc ?2[02]0|\bamg ?c ?63|model 20[56]\b", "eclass": r"\be ?[-–]? ?class|\bamg ?e ?[-]?\d\d|model 21[34]\b|\b(207|213|214)\b",
 "sclass": r"\bs ?[-–]? ?class|\bs ?350|\bs ?63|model 22[23]\b", "maybachs": r"maybach s", "glc": r"\bglc\b", "gle": r"\bgle\b|\bml\b",
 "gls": r"\bgls\b|\bgl\b", "gla": r"\bgla\b", "3series": r"\b3 series|1/3 series", "5series": r"\b5 series|2 & 5 series",
 "7series": r"\b7 series", "x1": r"\bx1\b", "x3": r"\bx3\b|x1/3", "x5": r"\bx5\b|x1/3/5", "x7": r"\bx7\b", "hilux": r"hilux", "kwid": r"\bkwid\b", "kiger": r"kiger", "triber": r"triber", "duster": r"duster", "magnite": r"magnite",
}

class T(html.parser.HTMLParser):
    def __init__(s):
        super().__init__(); s.rows, s.row, s.cell, s.inc = [], None, None, False
    def handle_starttag(s, tag, a):
        if tag == "tr": s.row = []
        elif tag in ("td", "th") and s.row is not None: s.cell, s.inc = [], True
    def handle_endtag(s, tag):
        if tag in ("td", "th") and s.inc:
            s.row.append(re.sub(r"\s+", " ", "".join(s.cell)).strip()); s.inc = False
        elif tag == "tr" and s.row is not None:
            s.rows.append(s.row); s.row = None
    def handle_data(s, d):
        if s.inc: s.cell.append(d)

def iso(d):
    for f in ("%d-%b-%Y", "%d/%m/%Y", "%d-%b-%y", "%d.%m.%Y"):
        try: return datetime.datetime.strptime(d.strip(), f).date().isoformat()
        except ValueError: pass
    return ""

def brand(mfr):
    for k, v in BRAND.items():
        if k.lower() in mfr.lower(): return v
    return mfr

def area(desc):
    if not desc.strip(): return "unknown"
    for name, rx in AREA:
        if re.search(rx, desc, re.I): return name

def models(model_field):
    return ";".join(mid for mid, rx in ALIASES.items() if re.search(rx, model_field, re.I))

def fetch():
    CACHE.parent.mkdir(parents=True, exist_ok=True)
    req = urllib.request.Request(URL, headers={"User-Agent": UA})
    CACHE.write_bytes(urllib.request.urlopen(req, timeout=60).read())
    (CACHE.parent / "accessed.txt").write_text(datetime.date.today().isoformat())

def parse(text):
    p = T(); p.feed(text)
    return [r for r in p.rows if len(r) >= 10 and r[0].isdigit()]

def build(accessed=None):
    accessed = accessed or (CACHE.parent / "accessed.txt").read_text().strip()
    rows = parse(CACHE.read_text(encoding="utf-8", errors="replace"))
    out = []
    for r in rows:
        n, mfr, date, model, variant, status, units, mfrom, mto, desc = r[:10]
        u = re.sub(r"[^\d]", "", units)
        out.append({"portal_no": n, "manufacturer": mfr, "brand": brand(mfr),
                    "segment": "2w" if any(k in mfr for k in TWO_WHEEL) else "pv",
                    "recall_date": iso(date), "recall_date_raw": date, "model": model, "variant": variant, "status": status,
                    "vehicles": int(u) if u else "", "mfd_from": mfrom, "mfd_to": mto, "description": desc,
                    "area": area(desc), "models": models(model), "source_url": URL, "accessed": accessed})
    with OUT.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
    return out

if __name__ == "__main__":
    if "--fetch" in sys.argv or not CACHE.exists(): fetch()
    out = build()
    pv = [r for r in out if r["segment"] == "pv"]
    print(f"{len(out)} recalls ({len(pv)} PV); dated {sum(1 for r in out if r['recall_date'])}; "
          f"PV with a ladder model {sum(1 for r in pv if r['models'])}")
