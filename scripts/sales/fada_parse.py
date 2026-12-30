"""Parse FADA's monthly vehicle retail press releases into tidy CSVs.

FADA (Federation of Automobile Dealers Associations) publishes a free press release each month with
national retail (= registration, from the government's Vahan system) by vehicle category, OEM market shares
and, since mid-2024, an urban / rural split. This module reads the text of those PDFs.

Two layers:
  * pure text functions (parse_category_table, parse_oem_tables, parse_rural_growth) that tests can run on
    short text fixtures, and
  * PDF functions (pdf_text, parse_rural_shares) that need pdfplumber and the PDFs in cache/fada/
    (fetched by fada_fetch.py; the cache is not committed).

Run: python3 scripts/sales/fada_parse.py   (writes knowledge/research/data/fada_*.csv)
"""
import csv, datetime, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
CACHE = ROOT / "cache" / "fada"
OUT = ROOT / "knowledge" / "research" / "data"

MONTHS = {m: i + 1 for i, m in enumerate(["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"])}
# A month label as FADA writes it: DEC'19, Nov’26, June'25, JULY'23, Sept'21, May22, Apr'26May'26 (glued in charts).
MONTH_RE = re.compile(r"(?<![A-Za-z])(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\s?['’‘`-]?\s?(\d{2})(?!\d)", re.I)
NUM_RE = re.compile(r"^-?\d{1,3}(,\d{2,3})*$|^-?\d+$|^-$")  # a lone '-' is FADA's "no figure"
# Header typos in FADA's own tables, fixed here so the fix is visible: (release month, printed month) -> real month.
HEADER_TYPOS = {("2023-09", "2022-08"): "2023-08"}

CATEGORY = {  # FADA row label -> our category code
    "2w": "2W", "two-wheeler": "2W", "two wheeler": "2W", "two-wheelers": "2W",
    "3w": "3W", "three-wheeler": "3W", "three wheeler": "3W",
    "pv": "PV", "passenger vehicle": "PV", "passenger vehicles": "PV",
    "cv": "CV", "commercial vehicle": "CV", "commercial vehicles": "CV",
    "trac": "TRAC", "tractor": "TRAC", "tractors": "TRAC",
    "wheeled - ce": "CE", "wheeled-ce": "CE", "ce": "CE", "construction equipment": "CE", "wheeled ce": "CE",
    "lcv": "LCV", "mcv": "MCV", "hcv": "HCV", "total": "Total",
}


def month_key(tok):
    """'Nov’26' -> '2026-11'; None if the token is not a month label."""
    m = MONTH_RE.fullmatch(tok.strip())
    if not m: return None
    return f"20{m.group(2)}-{MONTHS[m.group(1)[:3].lower()]:02d}"


BOILER = re.compile(r"^(Media Contact|www\.fada\.in|FEDERATION OF AUTOMOBILE|\d{3}-\d{3}|New Delhi - 110|T \+91|E fada@|CIN U\d|\f)", re.I)


def header_months(line):
    """Month labels in a CATEGORY header, in column order. Returns [] if any period column is not a month (FY, YTD)."""
    body = line.split(None, 1)[1] if " " in line else ""
    if re.search(r"\b(FY|YTD|CY|Navratri)", body, re.I): return []
    out = [f"20{m.group(2)}-{MONTHS[m.group(1)[:3].lower()]:02d}" for m in MONTH_RE.finditer(body)]
    return list(dict.fromkeys(out))  # 'JUN'19 ... % Chg, JUN'19' names a month twice


def _ints(tokens):
    return [None if t == "-" else int(t.replace(",", "")) for t in tokens if NUM_RE.match(t)]


FLAGGED = set()  # (release, category) rows FADA footnoted; filled by parse_category_table


def parse_category_table(text, release=None):
    """The first national CATEGORY table with month columns -> {(month, category): units}.

    The national table comes before the state annexures in every release, so the first match is national.
    Percentage columns are skipped; the remaining integers line up with the month columns in order.
    """
    lines = text.splitlines()
    for i, ln in enumerate(lines):
        if not re.match(r"^\s*(CATEGORY|Monthly Comparison)\b", ln, re.I): continue
        months = header_months(ln)
        if "w.r.t" in ln and i > 0 and len(months) < 3:  # header split over two lines (Sep'22)
            months = header_months("X " + lines[i - 1])
        if len(months) < 2: continue
        months = [HEADER_TYPOS.get((release, m), m) for m in months]
        out, pending = {}, ""
        for row in lines[i + 1:i + 60]:
            s = row.strip()
            if s.lower().startswith(("source", "disclaimer")): break
            if not s or BOILER.match(s) or "w.r.t" in s: continue  # page break or header continuation
            s = re.sub(r"Wheeled\s*-\s*CE", "Wheeled-CE", s)
            if all(MONTH_RE.fullmatch(t) for t in s.split()): continue  # second header line ('MAY'20 MAY'19')
            toks = s.split()
            nums = [t for t in toks if NUM_RE.match(t)]
            label = " ".join(t for t in toks if not NUM_RE.match(t) and not t.endswith("%")).strip()
            if not nums:  # a wrapped label ("THREE-WHEELER" then "(PASSENGER) 80,380 ...") or a sub-header
                if not label.startswith("(") and label.lower() != "w.r.t":
                    pending = (pending + " " + label).strip()
                continue
            label = (pending + " " + label).strip() if pending else label
            pending = ""
            starred = "*" in label  # FADA footnotes a partial or redefined row with * / **
            code = CATEGORY.get(label.replace("*", "").strip().lower().replace("’", "'"))
            if code and starred: FLAGGED.add((release, code))
            vals = _ints(nums)
            if code and len(vals) >= len(months):
                for mk, v in zip(months, vals[:len(months)]):
                    # first row wins: a wrapped sub-row ('THREE WHEELER' / numbers / '(PERSONAL)') must not overwrite 3W
                    if v is not None and (mk, code) not in out: out[(mk, code)] = v
        if out: return out
    return {}


OEM_HDR = re.compile(r"^(Two-Wheeler|Three-Wheeler|Commercial Vehicle|Passenger Vehicle|PV|Tractor|Construction Equipment)\s+OEM\b(.*)$", re.I)
OEM_CAT = {"two-wheeler": "2W", "three-wheeler": "3W", "commercial vehicle": "CV", "passenger vehicle": "PV", "pv": "PV",
           "tractor": "TRAC", "construction equipment": "CE"}


def parse_oem_tables(text):
    """Monthly OEM tables -> list of (month, category, oem, units). FY tables are skipped.

    Rows look like 'HERO MOTOCORP LTD 11,94,438 35.28% 8,99,822 34.03%'; long names can wrap onto the
    line before and after the numbers ('HONDA MOTORCYCLE AND SCOOTER' / '2,59,935 ...' / 'INDIA (P) LTD').
    """
    rows, lines = [], text.splitlines()
    i = 0
    while i < len(lines):
        h = OEM_HDR.match(lines[i].strip())
        if not h:
            i += 1; continue
        months = [f"20{m.group(2)}-{MONTHS[m.group(1)[:3].lower()]:02d}" for m in MONTH_RE.finditer(h.group(2))]
        cat = OEM_CAT[h.group(1).lower()]
        if re.search(r"\bFY\b", h.group(2)) or len(months) < 1:
            i += 1; continue
        months = list(dict.fromkeys(months))  # headers sometimes repeat the months under 'Share (%)'
        j, prefix = i + 1, ""
        while j < len(lines):
            s = lines[j].strip()
            if not s or s.lower().startswith(("source", "disclaimer")) or OEM_HDR.match(s): break
            toks = s.split()
            nums = [t for t in toks if NUM_RE.match(t)]
            name = " ".join(t for t in toks if not NUM_RE.match(t) and not re.match(r"^-?[\d.]+%$", t)).strip()
            if not nums and not MONTH_RE.sub("", re.sub(r"Market|Share|\(%\),?|%|\(|\)", "", name)).strip():
                j += 1; continue  # a second header line: 'Nov'26 Nov'25' or 'Market Share (%)'
            if not nums or name.startswith("(%)") or "Share" in name:
                prefix = (prefix + " " + name).strip() if nums == [] and not name.startswith(("(%)", "Market")) else prefix
                j += 1; continue
            vals = _ints(nums)
            full = (prefix + " " + name).strip()
            wrapped = not name and prefix  # 'HONDA MOTORCYCLE AND SCOOTER' / numbers / 'INDIA (P) LTD'
            prefix = ""
            # a wrapped name continues on the next line only when the numbers line itself carried no name
            if wrapped and j + 1 < len(lines):
                nxt = lines[j + 1].strip()
                if nxt and not any(NUM_RE.match(t) for t in nxt.split()) and nxt.isupper() and not OEM_HDR.match(nxt):
                    full = (full + " " + nxt).strip(); j += 1
            if full and len(vals) >= len(months):
                for mk, v in zip(months, vals[:len(months)]):
                    if v is not None: rows.append((mk, cat, " ".join(full.replace("*", "").split()), v))
            j += 1
        i = j
    return mark_groups(rows)


def mark_groups(rows):
    """FADA prints some makers as a subtotal row followed by its parts ('SKODA AUTO VOLKSWAGEN GROUP' then Skoda,
    VW, Audi; 'MAHINDRA & MAHINDRA LIMITED' then Mahindra Last Mile Mobility and M&M). A row is a group when the
    next two to six rows add up to exactly its units. Returns (month, category, oem, units, level) with level
    'group', 'member' or '' so that totals are not double-counted."""
    by_key = {}
    for k, r in enumerate(rows): by_key.setdefault((r[0], r[1]), []).append(k)
    level = [""] * len(rows)
    for idx in by_key.values():
        for n, k in enumerate(idx):
            if level[k] or rows[k][2].lower().startswith(("others", "total")): continue
            total, members = 0, []
            for m in idx[n + 1:n + 7]:
                if rows[m][2].lower().startswith(("others", "total")): break
                total += rows[m][3]; members.append(m)
                if total >= rows[k][3]: break
            if total == rows[k][3] and rows[k][3] > 0 and (len(members) >= 2 or "GROUP" in rows[k][2].upper()):
                level[k] = "group"
                for m in members: level[m] = "member"
    return [r + (level[k],) for k, r in enumerate(rows)]


GROWTH_HDR = re.compile(r"^Category\s+MoM\s*%\s+YoY\s*%", re.I)


def parse_rural_growth(text):
    """FADA's 'Retail Strength YoY and MoM comparison' table -> {(category, area): (mom_pct, yoy_pct)}.

    The table prints two categories side by side:  '2W CV' / 'Urban 23.63% 20.26% Urban -15.86% 1.78%' / ...
    """
    lines = [l.strip() for l in text.splitlines()]
    out = {}
    for i, ln in enumerate(lines):
        if not GROWTH_HDR.match(ln): continue
        left = right = None
        for s in lines[i + 1:i + 40]:
            if s.lower().startswith(("source", "disclaimer")): break
            toks = s.split()
            if toks and all(CATEGORY.get(t.lower()) for t in toks) and len(toks) <= 2:
                left = CATEGORY[toks[0].lower()]; right = CATEGORY[toks[1].lower()] if len(toks) == 2 else None
                continue
            if s in ("Total",):  # the overall block has a bare 'Total' header
                left, right = "Total", None; continue
            if " - CE" in s or s.startswith("Wheeled"):
                parts = [p for p in re.split(r"\s{1,}", s) if p]
                if parts[0] in ("3W", "2W", "PV", "CV", "TRAC"):
                    left = CATEGORY[parts[0].lower()]; right = "CE"; continue
            m = re.findall(r"(Urban|Rural|Total)\s+(-?[\d.]+)%\s+(-?[\d.]+)%", s)
            for k, (area, mom, yoy) in enumerate(m):
                cat = left if k == 0 else right
                if cat: out[(cat, area)] = (float(mom), float(yoy))
        if out: return out
    return out


def release_month(text):
    """The month a release reports on, from its title line ('FADA Releases Nov’26 Vehicle Retail Data')."""
    for ln in text.splitlines()[:40]:
        if re.search(r"(Retail|Registration) (Sales )?Data", ln, re.I) or re.search(r"Vehicle Retail", ln, re.I):
            ms = [month_key(m.group(0)) for m in MONTH_RE.finditer(ln)]
            ms = [m for m in ms if m]
            if ms: return ms[0]
    return None


def coverage(text):
    """('1,469', '1,470', '04.12.26') from the disclaimer, or Nones."""
    m = re.search(r"gathered from\s+([\d,]+)\s+out of\s+([\d,]+)\s+RTOs", text.replace("\n", " "))
    c = re.search(r"collated as on\s+([\d.]+)", text.replace("\n", " "))
    return (m.group(1).replace(",", "") if m else "", m.group(2).replace(",", "") if m else "", c.group(1) if c else "")


# ---------------- PDF layer (needs pdfplumber; used only when refreshing) ----------------
def pdf_text(path):
    import pdfplumber
    with pdfplumber.open(path) as pdf:
        return "\n".join((pg.extract_text() or "") for pg in pdf.pages)


CHART_CATS = ["2W", "3W", "PV", "CV", "CE", "TRAC", "Total"]


def parse_rural_shares(path):
    """Urban/rural shares from the 'Retail Strength Index' bar charts, read by word position.

    Each bar has two labels that add to 100%; a bar's labels sit in the same x band as its period label
    (FY'25, Apr'26 ...). Charts come two to a row (left, right) under a title row such as '2W 3W' or
    'W - CE TRAC'. Which of the two labels is rural is decided later by checking against the release's own
    rural growth table (see build), so here the pair is returned as (upper label, lower label).
    Returns a list of panels: {"guess": title read off the page, "pairs": {period: (upper_pct, lower_pct)}}.
    """
    import pdfplumber
    panels = {}
    pat_lab = r"(FY\s?['’]?\d{2}|(?:Jan|Feb|Mar|Apr|May|June?|July?|Aug|Sept?|Oct|Nov|Dec)[a-z]*\s?['’]\s?\d{2})"
    with pdfplumber.open(path) as pdf:
        for pg in pdf.pages:
            txt = pg.extract_text() or ""
            if "Urban" not in txt or "Rural" not in txt or "%" not in txt: continue
            words = pg.extract_words(x_tolerance=1.5)
            mid = pg.width / 2

            def spans(pattern):
                res = []
                for w in words:
                    for m in re.finditer(pattern, w["text"]):
                        n = len(w["text"]) or 1
                        x0 = w["x0"] + (w["x1"] - w["x0"]) * m.start() / n
                        x1 = w["x0"] + (w["x1"] - w["x0"]) * m.end() / n
                        res.append({"t": m.group(0), "x": (x0 + x1) / 2, "top": w["top"]})
                return res
            labels, pcts = spans(pat_lab), spans(r"\d{1,3}\.\d%")
            for p in pcts: p["v"] = float(p["t"][:-1])
            titles = [{"t": {"W": "CE"}.get(w["text"], w["text"]), "x": (w["x0"] + w["x1"]) / 2, "top": w["top"]}
                      for w in words if w["text"] in ("2W", "3W", "PV", "CV", "TRAC", "Total", "CE", "W")]
            titles = [t for t in titles if not any(abs(t["top"] - l["top"]) < 3 for l in labels)]  # not the axis rows
            rows = {}
            for l in labels: rows.setdefault(round(l["top"] / 4), []).append(l)
            for _, row in sorted(rows.items()):
                if len(row) < 3: continue
                row.sort(key=lambda l: l["x"])
                ytop = min(l["top"] for l in row)
                gap = min(b["x"] - a["x"] for a, b in zip(row, row[1:]))
                for l in row:
                    cand = [p for p in pcts if abs(p["x"] - l["x"]) < max(gap * 0.5, 6) and 0 < ytop - p["top"] < 170]
                    pair = None
                    for a in cand:
                        for b in cand:
                            if a is not b and abs(a["v"] + b["v"] - 100) < 0.25 and a["top"] < b["top"]:
                                pair = (a, b)
                    if not pair: continue
                    above = [t for t in titles if t["top"] < pair[0]["top"]]
                    trow = []
                    if above:
                        trow_top = max(t["top"] for t in above)
                        trow = [t for t in above if abs(t["top"] - trow_top) < 3]
                    one = len(trow) == 1 and abs(trow[0]["x"] - mid) < pg.width * 0.2  # a centred single chart
                    side = "C" if one else ("L" if l["x"] < mid else "R")
                    guess = (trow[0]["t"] if one else next((t["t"] for t in trow if (t["x"] < mid) == (side == "L")), "?")) if trow else "?"
                    key = (pg.page_number, round(ytop), side)
                    panel = panels.setdefault(key, {"guess": guess, "pairs": {}})
                    panel["pairs"][norm_period(l["t"])] = (pair[0]["v"], pair[1]["v"])
    return list(panels.values())


def norm_period(t):
    t = t.replace("’", "'").replace(" ", "")
    if t.upper().startswith("FY"): return "FY20" + re.sub(r"\D", "", t)[-2:]
    return month_key(t)


def prev_month(m):
    y, mo = int(m[:4]), int(m[5:])
    return f"{y - 1}-12" if mo == 1 else f"{y}-{mo - 1:02d}"


def panel_fits(panel, release, units, growth):
    """How well a chart panel matches each category, by FADA's own numbers.

    For every category c with units for the release month M and M-1 and a reported urban/rural MoM growth,
    and for both readings (upper label = urban, or upper label = rural), compute the urban and rural MoM growth
    the shares imply and compare with the growth FADA printed. Returns [(error_pts, category, upper_is_rural,
    margin_pts)], where margin is how much worse the other reading of the same category fits (a small margin
    means the shares barely moved and the orientation cannot be told apart). Empty if the panel lacks M or M-1.
    """
    M, P = release, prev_month(release)
    if M not in panel["pairs"] or P not in panel["pairs"]: return []
    fits = []
    for c in sorted({k[1] for k in units}):
        if (M, c) not in units or (P, c) not in units or (c, "Rural") not in growth or (c, "Urban") not in growth: continue
        errs = {}
        for upper_rural in (False, True):
            def share(period, area):
                up, lo = panel["pairs"][period]
                return (up if upper_rural else lo) if area == "Rural" else (lo if upper_rural else up)
            err = 0
            for area in ("Rural", "Urban"):
                imp = (share(M, area) * units[(M, c)]) / (share(P, area) * units[(P, c)]) * 100 - 100
                err += abs(imp - growth[(c, area)][0])
            errs[upper_rural] = err
        for o in (False, True):
            fits.append((round(errs[o], 2), c, o, round(errs[not o] - errs[o], 2)))
    return sorted(fits)


def build(write=True):
    """Parse every cached PDF and write the CSVs. Needs pdfplumber and cache/fada/ (see fada_fetch.py)."""
    fetched = [l.split("\t") for l in (CACHE / "fetched.tsv").read_text().splitlines() if l.strip()]
    txt_dir = CACHE / "txt"; txt_dir.mkdir(exist_ok=True)
    releases, obs, oem_rows, growth_rows, panels_out = [], [], [], [], []
    units_by_release, growth_by_release, panels_by_release = {}, {}, {}
    for name, url, accessed in fetched:
        pdf = CACHE / "pdf" / name
        if not pdf.exists(): continue
        tf = txt_dir / (pdf.stem + ".txt")
        if not tf.exists(): tf.write_text(pdf_text(pdf))
        t = tf.read_text()
        rm = release_month(t)
        cat = parse_category_table(t, rm) if rm else {}
        if not rm or not cat: continue
        if rm in units_by_release: continue  # a duplicate upload of the same release
        rto, rto_all, coll = coverage(t)
        releases.append({"release_month": rm, "file": name, "url": url, "accessed": accessed,
                         "rtos_reporting": rto, "rtos_total": rto_all, "collated_on": coll})
        units_by_release[rm] = cat
        for (m, c), v in sorted(cat.items()):
            obs.append({"release_month": rm, "month": m, "category": c, "units": v,
                        "footnoted": "yes" if (rm, c) in FLAGGED else ""})
        for m, c, o, v, lvl in parse_oem_tables(t):
            oem_rows.append({"release_month": rm, "month": m, "category": c, "oem": o, "units": v, "level": lvl})
        g = parse_rural_growth(t); growth_by_release[rm] = g
        for (c, area), (mom, yoy) in sorted(g.items()):
            growth_rows.append({"month": rm, "category": c, "area": area, "mom_pct": mom, "yoy_pct": yoy, "release_month": rm})
        if g or "Strength Index" in t:
            panels_by_release[rm] = parse_rural_shares(pdf)

    rel = {r["release_month"]: r for r in releases}
    # ---- one value per month and category: the month's own release first, else the nearest later release
    monthly = []
    for (m, c) in sorted({(o["month"], o["category"]) for o in obs}):
        cands = [o for o in obs if o["month"] == m and o["category"] == c]
        own = [o for o in cands if o["release_month"] == m]
        pick = own[0] if own else min(cands, key=lambda o: o["release_month"])
        r = rel[pick["release_month"]]
        monthly.append({"month": m, "category": c, "units": pick["units"],
                        "basis": "own release" if own else "comparison column of a later release",
                        "release_month": pick["release_month"], "rtos_reporting": r["rtos_reporting"], "rtos_total": r["rtos_total"],
                        "footnoted": pick["footnoted"], "source_url": r["url"], "accessed": r["accessed"]})
    # ---- OEM: the month's own release first
    # whole tables, never mixed: names and groupings change between releases, so each (month, category) table
    # comes from one release (its own, else the nearest later one)
    pick = {}
    for o in oem_rows:
        k = (o["month"], o["category"]); cand = (o["release_month"] != o["month"], o["release_month"])
        if k not in pick or cand < pick[k]: pick[k] = cand
    oem_out = [{**o, "source_url": rel[o["release_month"]]["url"], "accessed": rel[o["release_month"]]["accessed"]}
               for o in oem_rows if (pick[(o["month"], o["category"])][1] == o["release_month"])]
    oem_out.sort(key=lambda o: (o["month"], o["category"], -o["units"]))
    # ---- rural shares: identify each chart panel by FADA's own growth table, learn the orientation per category
    ident, learned = {}, {}
    for rm, panels in panels_by_release.items():
        fits = sorted((f, i) for i, p in enumerate(panels) for f in panel_fits(p, rm, units_by_release[rm], growth_by_release.get(rm, {})))
        used_p, used_c = set(), set()
        for (err, c, o, margin), i in fits:  # one category per panel and one panel per category, best fits first
            if err > 1.5 or i in used_p or c in used_c: continue
            used_p.add(i); used_c.add(c)
            if margin >= 0.5:
                ident[(rm, i)] = (c, o, f"matched FADA's urban/rural MoM growth (error {err} pts)")
                learned.setdefault(c, []).append(o)
            else:
                ident[(rm, i)] = (c, None, f"matched FADA's growth (error {err} pts); orientation from other months")
    orient = {c: sum(v) * 2 > len(v) for c, v in learned.items() if len(v) >= 3 and abs(sum(v) * 2 - len(v)) >= len(v) * 0.6}
    for k, (c, o, how) in list(ident.items()):
        if o is None:
            if c in orient: ident[k] = (c, orient[c], how)
            else: del ident[k]
    for rm, panels in panels_by_release.items():
        taken = {ident[(rm, i)][0] for i in range(len(panels)) if (rm, i) in ident}
        for i, p in enumerate(panels):
            if (rm, i) in ident or p["guess"] not in orient or p["guess"] in taken: continue
            ident[(rm, i)] = (p["guess"], orient[p["guess"]], "chart title; orientation learned from matched panels")
            taken.add(p["guess"])
    shares = {}
    for (rm, i), (c, upper_rural, how) in ident.items():
        for period, (up, lo) in panels_by_release[rm][i]["pairs"].items():
            rural = up if upper_rural else lo
            row = {"period": period, "category": c, "rural_pct": rural, "urban_pct": round(100 - rural, 1),
                   "release_month": rm, "method": how, "source_url": rel[rm]["url"], "accessed": rel[rm]["accessed"]}
            k = (period, c)
            # prefer the period's own release, then the latest release that shows it
            if k not in shares or (rm == period) or (shares[k]["release_month"] != period and rm > shares[k]["release_month"]):
                shares[k] = row
    share_out = sorted(shares.values(), key=lambda r: (r["period"], r["category"]))
    for g in growth_rows:
        g["source_url"] = rel[g["release_month"]]["url"]; g["accessed"] = rel[g["release_month"]]["accessed"]
    if write:
        def w(fname, rows):
            with open(OUT / fname, "w", newline="", encoding="utf-8") as f:
                wr = csv.DictWriter(f, fieldnames=list(rows[0].keys())); wr.writeheader(); wr.writerows(rows)
        w("fada_releases.csv", sorted(releases, key=lambda r: r["release_month"]))
        w("fada_observations.csv", obs)
        w("fada_monthly.csv", monthly)
        w("fada_oem_monthly.csv", oem_out)
        w("fada_rural_growth.csv", growth_rows)
        w("fada_rural_share.csv", share_out)
    return {"releases": releases, "monthly": monthly, "oem": oem_out, "growth": growth_rows, "shares": share_out,
            "panels": panels_by_release, "ident": ident, "orient": orient}


if __name__ == "__main__":
    res = build()
    ms = sorted({r["month"] for r in res["monthly"]})
    print(len(res["releases"]), "releases;", len(res["monthly"]), "month-category values,", ms[0], "to", ms[-1])
    print(len(res["oem"]), "OEM rows;", len(res["growth"]), "urban/rural growth rows;", len(res["shares"]), "urban/rural shares")
    print("orientation (upper label is rural):", res["orient"])
    unid = [(rm, i, p["guess"]) for rm, ps in res["panels"].items() for i, p in enumerate(ps) if (rm, i) not in res["ident"]]
    print("chart panels not identified:", len(unid), unid[:12])
