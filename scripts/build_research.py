"""Build data/research.json: the reality checks behind the dashboard's Reality check, Cost,
Match and Predictions views.

Inputs: knowledge/research/data/*.csv (each with a .source.txt), knowledge/predictions.csv,
data/cars.json (run build_data.py first). Findings and the hypotheses they test are written up
in knowledge/research/findings.md. Hand-coded judgements (verdict sentiment, channel weights,
engine families) live in this file so they can be reviewed in one place.
Run: python3 scripts/build_research.py
"""
import csv, json, math, pathlib, random

R = pathlib.Path("knowledge/research/data")
rd = lambda f: list(csv.DictReader(open(R / f, encoding="utf-8")))
src = lambda f: (R / (f.rsplit(".", 1)[0] + ".source.txt")).read_text().strip()
num = lambda x: float(x) if x not in ("", None) else None
D = json.load(open("data/cars.json"))
MID = {m["id"]: m for m in D["models"]}

def ranks(v, rev=False):
    s = sorted(range(len(v)), key=lambda i: v[i], reverse=rev); rk = [0.0] * len(v); i = 0
    while i < len(s):
        j = i
        while j + 1 < len(s) and v[s[j + 1]] == v[s[i]]: j += 1
        for k in range(i, j + 1): rk[s[k]] = (i + j) / 2 + 1
        i = j + 1
    return rk

def pearson(a, b):
    n = len(a); ma, mb = sum(a) / n, sum(b) / n
    c = sum((x - ma) * (y - mb) for x, y in zip(a, b))
    return c / math.sqrt(sum((x - ma) ** 2 for x in a) * sum((y - mb) ** 2 for y in b))

def perm_p(a, b, two=False, N=50000):
    random.seed(7); obs = pearson(a, b); hit = 0
    for _ in range(N):
        p = b[:]; random.shuffle(p); r = pearson(a, p)
        hit += (abs(r) >= abs(obs)) if two else (r >= obs)
    return round(hit / N, 4)

# ---------- 1. Newness vs reviewer rank vs sales (MotorOctane mid-size SUV test, Oct 2026) ----------
maha = rd("mo_maha_msuv_oct2026.csv")
mo = [float(r["mo_rank"]) for r in maha]
age_rk = ranks([float(r["age_years_oct2026"]) for r in maha])
sal_rk = ranks([float(r["oct2026_sales"]) for r in maha], rev=True)
newness = {
    "rows": [{"model": r["model"], "rank": int(r["mo_rank"]), "launch": r["launch_or_update"], "age": float(r["age_years_oct2026"]),
              "sales": int(r["oct2026_sales"]), "bt": r["biturbo_dependable_rank_note"]} for r in maha],
    "rho_age": round(pearson(mo, age_rk), 2), "p_age": perm_p(mo, age_rk),
    "rho_sales": round(pearson(mo, sal_rk), 2), "p_sales": perm_p(mo, sal_rk, two=True),
    "video": "MqouZVi_Osg", "source": src("msuv_sales_oct2026.csv"),
}

# ---------- 2. Verdict sentiment (hand-coded from the verdict text in build_data.py) ----------
# +2 = the channel's top pick or test winner, +1 = positive, 0 = mixed / middling, -1 = negative or skipped.
SENT = {
 ("altok10","BT"):2, ("kwid","BT"):-1, ("tiago","BT"):1, ("wagonr","BT"):1, ("grandi10","BT"):1, ("swift","BT"):2,
 ("baleno","AC"):2, ("baleno","BT"):1, ("glanza","BT"):2, ("dzire","BT"):1, ("amaze","BT"):2, ("exter","BT"):1,
 ("kylaq","AC"):1, ("kylaq","BT"):1, ("venue","AC"):2, ("venue","MO"):1, ("nexon","MO"):2, ("brezza","BT"):2, ("brezza","MO"):-1,
 ("xuv3xo","AC"):1, ("xuv3xo","MO"):1, ("syros","AC"):1, ("syros","MO"):1, ("slavia","BT"):-1, ("slavia","MO"):1,
 ("virtus","BT"):-1, ("verna","BT"):1, ("city","MO"):2, ("city","BT"):1, ("duster","MO"):1, ("duster","BT"):0,
 ("victoris","AC"):0, ("victoris","BT"):1, ("creta","AC"):1, ("creta","MO"):0, ("seltos","MO"):1, ("seltos","BT"):2, ("seltos","AC"):1,
 ("hyryder","BT"):2, ("hyryder","MO"):-1, ("sierra","MO"):2, ("sierra","AC"):2, ("sierra","BT"):1,
 ("elevate","MO"):1, ("elevate","BT"):1, ("elevate","AC"):1, ("hycross","MO"):-1, ("hycross","BT"):2,
 ("safari","MO"):2, ("xuv7xo","MO"):2, ("tharroxx","MO"):1, ("hilux","AC"):1, ("curvvev","AC"):0, ("harrierev","MO"):1,
 ("xev9e","MO"):0, ("camry","AC"):1, ("gla","AC"):1, ("x1","AC"):0, ("defender","BT"):0,
 # EV Gyan (EG) and Gagan Choudhary (GC), added 2026-12-30 with the same rule, coded from the transcripts
 ("tiagoev","EG"):1, ("cometev","EG"):0, ("punchev","EG"):1, ("windsor","EG"):0, ("sierraev","EG"):2, ("be6","EG"):1,
 ("curvvev","EG"):1, ("xev9e","EG"):1,
 ("triber","GC"):1, ("carens","GC"):1, ("invicto","GC"):0, ("hycross","GC"):1, ("xl6","GC"):1, ("q3","GC"):1, ("q5","GC"):1,
 ("7series","GC"):0, ("eclass","GC"):1, ("fortuner","GC"):0, ("harrier","GC"):1, ("safari","GC"):1, ("alcazar","GC"):1,
 ("kodiaq","GC"):1, ("gls","GC"):0, ("grandvitara","GC"):1,
}
for (mid, ch) in SENT: assert mid in MID and any(v["ch"] == ch for v in MID[mid]["verdicts"]), (mid, ch)
for m in D["models"]:
    for v in m["verdicts"]: assert (m["id"], v["ch"]) in SENT, ("uncoded verdict", m["id"], v["ch"])

agree_rows = []
for m in D["models"]:
    chs = sorted({v["ch"] for v in m["verdicts"]})
    if len(chs) < 2: continue
    s = {c: SENT[(m["id"], c)] for c in chs}
    pos = [c for c in chs if s[c] >= 1]; neg = [c for c in chs if s[c] <= -1]
    kind = "disagree" if pos and neg else ("agree" if len(pos) == len(chs) or len(neg) == len(chs) else "partly")
    agree_rows.append({"id": m["id"], "name": m["name"], "s": s, "kind": kind})
PICKS = [  # each channel's single top pick per segment, from knowledge/channels/*.md
 {"seg": "Compact SUVs", "MO": "Nexon (value)", "AC": "Venue", "BT": "Brezza (dependability)"},
 {"seg": "Mid-size SUVs", "MO": "Sierra (total score)", "AC": "Sierra (beats Creta)", "BT": "Seltos (most people)"},
 {"seg": "Three-row", "MO": "Safari petrol / XUV 7XO diesel", "AC": "—", "BT": "Innova Hycross"},
]

# ---------- 3. Predictions with outcomes ----------
preds = list(csv.DictReader(open("knowledge/predictions.csv", encoding="utf-8")))
# Status shown on the site comes from the append-only grades ledger (latest grade wins), so
# machine-graded calls count too. "partial" is shown as its own outcome.
_grades = {}
for g in csv.DictReader(open("knowledge/predictions_grades.csv", encoding="utf-8")):
    _grades[g["pred_id"]] = g
for i, x in enumerate(preds, 1):
    x["id"] = f"AP-{i:04d}"
    g = _grades.get(x["id"])
    if g:
        x["status"] = g["outcome"]
        if not x.get("result"): x["result"] = f'{g["rule"]} = {g["value"]}'.strip(" =")
        if not x.get("result_source"): x["result_source"] = g["source"]
        x["graded_by"] = g["method"]

# ---------- 4. Real vs claimed mileage ----------
mil = []
for r in rd("mileage_real_vs_claimed.csv"):
    o, c = float(r["overall"]), float(r["claimed"]); ci = num(r["city"])
    mil.append({"model": r["model"], "pt": r["powertrain"], "type": r["type"], "city": ci, "hwy": num(r["highway"]), "real": o, "claimed": c,
                "gap": round((1 - o / c) * 100, 1), "city_gap": round((1 - ci / c) * 100, 1) if ci else None, "src": r["source"]})
gap_by = {}
for x in mil: gap_by.setdefault(x["type"], []).append(x["gap"])
GAP_LABEL = {"diesel": "Diesel", "hybrid": "Strong hybrid", "na_petrol": "Petrol (NA)", "na_petrol_auto": "Petrol automatic", "turbo_auto": "Turbo-petrol automatic"}
mileage = {"rows": mil, "mean_gap": round(sum(x["gap"] for x in mil) / len(mil), 1),
           "by_type": [{"type": GAP_LABEL[k], "gap": round(sum(v) / len(v), 1), "n": len(v)} for k, v in sorted(gap_by.items(), key=lambda kv: sum(kv[1]) / len(kv[1]))],
           "source": "Autocar India road tests and long-term reports (see knowledge/research/data/mileage_real_vs_claimed.csv)"}

# ---------- 5. Badge twins, engine families ----------
twins = [{"pair": r["pair"], "a": r["model_a"], "ma": r["maker_a"], "sa": int(r["sales_2025_a"]), "b": r["model_b"], "mb": r["maker_b"], "sb": int(r["sales_2025_b"]),
          "price": r["price_note"], "shared": r["shared"]} for r in rd("twins_2025.csv")]
TWIN_OF = {"baleno": "glanza", "glanza": "baleno", "fronx": "taisor", "taisor": "fronx", "ertiga": "rumion", "rumion": "ertiga",
           "grandvitara": "hyryder", "hyryder": "grandvitara", "hycross": "invicto", "invicto": "hycross", "slavia": "virtus", "virtus": "slavia",
           "kushaq": "taigun", "taigun": "kushaq"}
# Engine families shared across models on the ladder (well-documented applications; not exhaustive).
ENGINES = [
 {"name": "Maruti 1.2 K-series / Z-series petrol (NA)", "maker": "Maruti Suzuki", "models": ["swift", "dzire", "baleno", "glanza", "fronx", "taisor"], "note": "Long, trouble-light record; Biturbo's dependability picks lean on it. CNG versions widely used."},
 {"name": "Maruti 1.5 K15 petrol (NA, mild hybrid)", "maker": "Maruti Suzuki", "models": ["brezza", "ertiga", "xl6", "rumion", "grandvitara", "hyryder", "victoris"], "note": "Refined and durable, but Autocar's Victoris long termer shows it is underpowered in a mid-size SUV (8.9 km/l city)."},
 {"name": "Toyota 1.5 strong hybrid (e-CVT)", "maker": "Toyota", "models": ["hyryder", "grandvitara", "victoris"], "note": "21.6–22.1 km/l in Autocar's tests, the best real figure of any non-EV here; Biturbo ranks it most dependable."},
 {"name": "Toyota 2.0 strong hybrid", "maker": "Toyota", "models": ["hycross", "invicto"], "note": "Biturbo's most dependable MPV powertrain."},
 {"name": "Hyundai-Kia 1.5 petrol, 1.5 turbo-petrol and 1.5 diesel", "maker": "Hyundai-Kia", "models": ["creta", "seltos", "verna", "alcazar", "carens"], "note": "Biturbo scores these engines among the best in the mid-size class; the turbo-petrol is direct-injection."},
 {"name": "Hyundai-Kia 1.0 turbo / 1.2 petrol / 1.5 diesel (small)", "maker": "Hyundai-Kia", "models": ["venue", "sonet", "syros", "i20", "exter", "grandi10", "aura"], "note": "The Venue diesel manual holds value best among compact SUVs (Autocar-Spinny 2026)."},
 {"name": "VW Group 1.0 TSI and 1.5 TSI (turbo, direct injection)", "maker": "Skoda-VW", "models": ["kushaq", "taigun", "slavia", "virtus", "kylaq"], "note": "Strong and fun; Biturbo avoids them for 10-year ownership because of GDI turbo risk."},
 {"name": "Tata 1.2 petrol (NA and turbo) and 1.5 diesel", "maker": "Tata", "models": ["tiago", "punch", "altroz", "nexon", "curvv"], "note": "Five-star Bharat NCAP across the range; Nexon and Thar depreciate faster than the class (Autocar-Spinny)."},
 {"name": "Tata 1.5 turbo-petrol (direct injection) and 1.5 diesel", "maker": "Tata", "models": ["curvv", "sierra"], "note": "Biturbo: the Sierra turbo feels strong; the NA version 'facing some problems'."},
 {"name": "Tata 2.0 diesel (Fiat-derived)", "maker": "Tata", "models": ["harrier", "safari"], "note": "MotorOctane picks the Safari petrol over it for most buyers."},
 {"name": "Mahindra 2.0 turbo-petrol and 2.2 diesel", "maker": "Mahindra", "models": ["thar", "tharroxx", "scorpion", "xuv7xo"], "note": "MotorOctane's diesel pick (XUV 7XO) for refinement and handling."},
 {"name": "Renault-Nissan 1.0 turbo / 1.3 turbo", "maker": "Renault-Nissan", "models": ["kiger", "magnite", "duster"], "note": "Biturbo: the Duster 1.3 turbo is 'less predictable long term' than NA engines."},
 {"name": "Honda 1.5 i-VTEC petrol (NA)", "maker": "Honda", "models": ["city", "elevate"], "note": "Autocar calls the Elevate's single engine excellent; Biturbo ranks both for the long term."},
]
for e in ENGINES:
    for x in e["models"]: assert x in MID, ("engine model", x)

# ---------- 6. Crash tests ----------
ncap = {}
for r in rd("bharat_ncap.csv"):
    if r["model_id"]:
        assert r["model_id"] in MID, ("ncap id", r["model_id"])
        ncap[r["model_id"]] = {"a": int(r["adult_stars"]), "as": float(r["adult_32"]), "c": int(r["child_stars"]), "cs": float(r["child_49"]), "note": r["note"]}
brand = lambda n: n.split()[0]
mass = [m for m in D["models"] if m["from"] < 30]
by_brand = {}
for m in mass:
    b = by_brand.setdefault(brand(m["name"]), {"brand": brand(m["name"]), "tested": 0, "untested": 0, "untested_models": []})
    if m["id"] in ncap: b["tested"] += 1
    else: b["untested"] += 1; b["untested_models"].append(m["name"])
all_ncap = rd("bharat_ncap.csv")
ncap_summary = {"n": len(all_ncap), "five": sum(1 for r in all_ncap if r["adult_stars"] == "5"),
                "brands": sorted(by_brand.values(), key=lambda b: -(b["tested"] + b["untested"])), "source": src("bharat_ncap.csv")}

# ---------- 7. Discounts, spreads, history ----------
disc = [{"model": r["model"], "rs": int(r["max_benefit_rs"]), "pct": num(r["benefit_pct_of_start"]), "note": r["note"]} for r in rd("discounts_dec2026.csv")]
SPREAD = [  # (model id, base, top, year, label) ex-showroom lakh; sources in findings.md
 ("creta", 8.59, 13.60, 2015, "Hyundai Creta (launch)"), ("seltos", 9.69, 15.99, 2019, "Kia Seltos (launch)"),
 ("creta", 10.96, 20.48, 2026, "Hyundai Creta"), ("seltos", 10.99, 19.99, 2026, "Kia Seltos"), ("victoris", 10.50, 19.99, 2026, "Maruti Victoris"),
 ("nexon", 7.45, 14.57, 2026, "Tata Nexon"), ("brezza", 7.40, 13.55, 2026, "Maruti Brezza"), ("kushaq", 10.69, 18.99, 2026, "Skoda Kushaq"),
 ("duster", 10.49, 18.49, 2026, "Renault Duster"), ("sierra", 11.49, 21.59, 2026, "Tata Sierra (≈ top)"),
]
spreads = [{"id": i, "label": l, "year": y, "base": b, "top": t, "x": round(t / b, 2)} for i, b, t, y, l in SPREAD]
cpi = {int(r["year"]): float(r["multiplier_to_2026"]) for r in rd("cpi_multiplier_to_2026.csv")}
def cpi_at(y):  # log-linear interpolation between the years in the table (2011, 2014, 2018, 2024 are interpolated)
    if y in cpi: return cpi[y]
    lo = max(k for k in cpi if k < y); hi = min(k for k in cpi if k > y)
    return math.exp(math.log(cpi[lo]) + (math.log(cpi[hi]) - math.log(cpi[lo])) * (y - lo) / (hi - lo))
hist = []
for r in rd("price_history.csv"):
    y = int(r["year"]); b = float(r["base_lakh"])
    hist.append({"model": r["model"], "year": y, "base": b, "real": round(b * cpi_at(y), 2), "now_model": r["today_equivalent_model"],
                 "now": num(r["today_base_lakh"]), "src": r["source"]})

# ---------- 8. Cost of ownership inputs ----------
tax = [{"state": r["state"], "slabs": [float(r["petrol_upto5"]), float(r["petrol_5to10"]), float(r["petrol_10to20"]), float(r["petrol_above20"])],
        "cess": float(r["tax_cess_multiplier"]), "diesel": float(r["diesel_extra_pts"]), "ev": float(r["ev_rate_10to20"]), "note": r["ev_note"]} for r in rd("road_tax_states.csv")]
resale = rd("resale_study_2026.csv")
COST = {
 "fuel": {"Petrol": 102.12, "Diesel": 95.20, "CNG": 86.98, "Electricity": 8.0},
 "fuel_note": "Delhi, December 2026: petrol and diesel unchanged since 25 May 2026; CNG ₹86.98/kg after the 29 Aug 2026 IGL hike. Home electricity ₹8/kWh is an estimate.",
 "dep": [0, 21, 27, 33, 37, 41, 45, 49],
 "dep_note": "Share of the on-road price lost by age (years 0–7). Years 1, 3, 5 from the Autocar-Spinny Used Car Study 2026; 2 and 4 interpolated; 6–7 extrapolated.",
 "ev_extra_dep": 10,
 "presets": [
  {"k": "Petrol", "price": 11.0, "eff": 13.5, "unit": "km/l", "fuel": "Petrol", "service": 10000, "note": "NA petrol manual mid-size SUV; real efficiency from Autocar tests (claimed ~17–21)"},
  {"k": "CNG", "price": 12.0, "eff": 18.0, "unit": "km/kg", "fuel": "CNG", "service": 11000, "note": "Factory CNG; ~30% below the claimed ~26 km/kg (estimate, like the petrol gap)"},
  {"k": "Diesel", "price": 12.5, "eff": 16.5, "unit": "km/l", "fuel": "Diesel", "service": 13000, "note": "1.5 diesel; Autocar measured 16.3–17.2 km/l on Kia diesels"},
  {"k": "Strong hybrid", "price": 16.5, "eff": 21.8, "unit": "km/l", "fuel": "Petrol", "service": 11000, "note": "Hyryder / Grand Vitara hybrid: Autocar measured 21.6–22.1 km/l; price ≈"},
  {"k": "EV", "price": 17.5, "eff": 6.5, "unit": "km/kWh", "fuel": "Electricity", "service": 6000, "note": "Mid-size EV, ~6.5 km/kWh real (estimate); extra resale loss assumed"},
 ],
 "insurance": [3.5, 2.6, 2.3, 2.1, 1.9, 1.8, 1.7], "insurance_note": "Premium as % of ex-showroom by year (estimate for comprehensive cover; falls with IDV).",
}

def tax_rate(state, price, fuel):
    t = next(x for x in tax if x["state"] == state)
    if fuel == "Electricity": return t["ev"] / 100
    s = t["slabs"][0 if price <= 5 else 1 if price <= 10 else 2 if price <= 20 else 3]
    if fuel == "Diesel": s += t["diesel"]
    return s * t["cess"] / 100

def tco(p, state="Delhi", km_month=1000, years=5):
    ex = p["price"] * 1e5; onroad = ex * (1 + tax_rate(state, p["price"], p["fuel"])) + ex * COST["insurance"][0] / 100 + 15000
    km = km_month * 12 * years
    fuel = km / p["eff"] * COST["fuel"][p["fuel"]]
    ins = sum(ex * COST["insurance"][y] / 100 for y in range(1, years))
    dep_pct = COST["dep"][years] + (COST["ev_extra_dep"] if p["fuel"] == "Electricity" else 0)
    dep = onroad * dep_pct / 100
    svc = p["service"] * years
    return {"onroad": onroad, "dep": dep, "fuel": fuel, "ins": ins, "svc": svc, "total": dep + fuel + ins + svc, "per_km": (dep + fuel + ins + svc) / km}

tco_results = []
for kmm in (500, 1000, 2000):
    row = {"km_month": kmm}
    for p in COST["presets"]: row[p["k"]] = round(tco(p, km_month=kmm)["total"] / 1e5, 2)
    tco_results.append(row)
base = tco(COST["presets"][0])
COST["checks"] = {"delhi_5yr": tco_results,
                  "petrol_breakdown": {k: round(v / 1e5, 2) for k, v in base.items() if k != "per_km"},
                  "dep_share": round(base["dep"] / base["total"] * 100)}

# ---------- 9. Match: transparent weights ----------
DIMS = [("space", "Space and features"), ("reliability", "Reliability and service"), ("driving", "Driving and refinement"),
        ("running", "Running cost"), ("safety", "Crash safety"), ("value", "Value for money")]
CH_W = {  # from knowledge/channels/*.md "How it judges cars" (judgement; shown on the page)
 "MO": {"space": 0.30, "reliability": 0.05, "driving": 0.10, "running": 0.10, "safety": 0.15, "value": 0.30},
 "BT": {"space": 0.10, "reliability": 0.45, "driving": 0.05, "running": 0.25, "safety": 0.05, "value": 0.10},
 "AC": {"space": 0.20, "reliability": 0.10, "driving": 0.40, "running": 0.10, "safety": 0.10, "value": 0.10},
}
SERVICE = {"Toyota": 1.0, "Honda": 0.85, "Hyundai": 0.7, "Maruti": 0.7, "Kia": 0.65, "Mahindra": 0.5, "MG": 0.5, "Renault": 0.4, "Skoda": 0.4, "Volkswagen": 0.4, "Nissan": 0.4, "Tata": 0.25}
SERVICE_NOTE = "Biturbo's service order (Toyota > Honda > Hyundai ≈ Maruti > Renault ≈ Skoda > Tata); Kia, Mahindra, MG and Nissan are placed by us and marked as such."
RESALE_BRAND = {"Maruti": 0.8, "Hyundai": 0.8, "Kia": 0.8, "Mahindra": 0.75, "Toyota": 0.7, "Honda": 0.6, "Tata": 0.55, "Renault": 0.5, "Skoda": 0.45, "Volkswagen": 0.45, "MG": 0.35, "Nissan": 0.45}
FUELRUN = {"EV": 1.0, "Hybrid": 0.9, "CNG": 0.85, "Diesel": 0.65, "Petrol": 0.4}
def attrs(m):
    s = {c: SENT[(m["id"], c)] for c in {v["ch"] for v in m["verdicts"]}}
    norm = lambda x: (x + 1) / 3  # -1..2 -> 0..1
    avg = (sum(s.values()) / len(s)) if s else None
    b = brand(m["name"])
    rel = SERVICE.get(b, 0.5)
    if "BT" in s: rel = 0.5 * rel + 0.5 * norm(s["BT"])
    nc = ncap.get(m["id"])
    return {
     "space": norm(s["MO"]) if "MO" in s else (norm(avg) if avg is not None else None),
     "driving": norm(s["AC"]) if "AC" in s else None,
     "reliability": round(rel, 3),
     "running": max(FUELRUN[f] for f in m["fuels"]),
     "safety": round(min(1, max(0, (nc["as"] - 22) / 10)), 3) if nc else None,
     "value": norm(s["MO"]) if "MO" in s else None,
     "resale": RESALE_BRAND.get(b, 0.5),
    }
match_models = []
for m in D["models"]:
    if m["from"] > 30 or m["seg"] in ("ultra",): continue
    a = attrs(m)
    match_models.append({"id": m["id"], "a": a})
def score(a, w):
    tot = 0; wt = 0
    for k, x in w.items():
        v = a.get(k); v = 0.45 if v is None else v  # unknown counts as slightly below average
        tot += x * v; wt += x
    return tot / wt
repro = []
for seg_id, ids, picks in [("csuv", None, {"MO": "nexon", "AC": "venue", "BT": "brezza"}), ("msuv", None, {"MO": "sierra", "AC": "sierra", "BT": "seltos"})]:
    pool = [x for x in match_models if MID[x["id"]]["seg"] == seg_id]
    for ch, pick in picks.items():
        ranked = sorted(pool, key=lambda x: -score(x["a"], CH_W[ch]))
        pos = [x["id"] for x in ranked].index(pick) + 1
        repro.append({"seg": seg_id, "ch": ch, "pick": MID[pick]["name"], "pos": pos, "of": len(pool), "top": MID[ranked[0]["id"]]["name"]})

# ---------- channel report cards and headline numbers (for the Reviewers tab and the landing page) ----------
def break_even(p, state="Delhi", years=5):
    base = COST["presets"][0]
    for k in range(100, 5001, 50):
        if tco(p, state, k, years)["total"] < tco(base, state, k, years)["total"]: return k
    return None
BREAK_EVEN = {p["k"]: break_even(p) for p in COST["presets"][1:]}
cards = {}
for ch in D["channels"]:
    vals = [(mid, v) for (mid, c), v in SENT.items() if c == ch]
    segs = {}
    for mid, _ in vals: segs[MID[mid]["seg"]] = segs.get(MID[mid]["seg"], 0) + 1
    pr = [x for x in preds if x["channel"].lower() == D["channels"][ch]["handle"].lower()]
    cards[ch] = {
     "n": len(vals), "mean": round(sum(v for _, v in vals) / len(vals), 2),
     "top": sum(1 for _, v in vals if v == 2), "neg": sum(1 for _, v in vals if v < 0),
     "segs": segs, "negs": [mid for mid, v in vals if v < 0],
     "clashes": [r["id"] for r in agree_rows if r["kind"] == "disagree" and ch in r["s"]],
     "pred": {k: sum(1 for x in pr if x["status"] == k) for k in ("hit", "miss", "partial", "open", "unclear")},
    }

# ---------- Pre-registered tests (results written by scripts/research/*.py; plans in knowledge/research/preregistration/) ----------
PREREG = []
for f in sorted(pathlib.Path("knowledge/research/results").glob("*.json")):
    RES = json.load(open(f, encoding="utf-8"))
    def row(key, claim, stat):
        x = RES.get(key)
        if x: PREREG.append({"id": key.split("_")[0], "claim": claim, "verdict": x["verdict"], "stat": stat(x),
                             "plan": RES["preregistration"], "file": str(f)})
    pfmt = lambda x: f"Holm p = {x['p_holm']:.3g}" if x.get("p_holm") is not None else x.get("reason", "")
    row("R1_recalls_cluster_by_brand", "Recalls cluster by brand beyond sales volume (3d)", lambda x: f"χ² = {x['stat_chi2']}, {x['n_campaigns']} campaigns; {pfmt(x)}")
    row("R2_praise_predicts_fewer_recalls", "Models reviewers praise more are recalled less (3c)", lambda x: f"sentiment gap {x['diff']:+} (95% CI {x['ci95'][0]} to {x['ci95'][1]}), n = {x['n']}; {pfmt(x)}")
    row("R3_biturbo_service_rank_vs_recalls", "Biturbo's service ranking predicts recall rates", lambda x: f"ρ = {x['rho']}, n = {x['n']} brands; {pfmt(x)}")
    row("T1_december_offers_bigger", "December offers are bigger than other months'", lambda x: f"+{x['mean_diff_pct_points']} points of the start price, {x['n_december_bigger']} of {x['n_pairs']} models; {pfmt(x)}")
    row("T2_prices_rise_in_january", "Prices go up in January", lambda x: f"{x['n_january']} of {x['n_mentions']} FADA price-rise mentions in January; {pfmt(x)}")
    row("T3_discount_before_replacement", "Outgoing models are discounted more before a replacement", lambda x: x.get("reason") or pfmt(x))
    row("E1_ev_depreciation_6b", "EVs lose value faster than equivalent petrol cars (6b)", lambda x: x.get("reason") or f"mean gap {x.get('mean_gap')} points, n = {x['n_pairs']}")
    if "E2_five_year_cost" in RES:
        e = RES["E2_five_year_cost"]
        PREREG.append({"id": "E2", "claim": "An EV is the cheapest five-year choice against a strong hybrid and CNG", "verdict": "rejected" if e["verdict"].startswith("rejected") else "mixed",
                       "stat": "cheapest with 80/20 charging: " + "; ".join(f"{k} km/month: {v}" for k, v in e["summary"].items()) + f". EV robustly cheapest: {e['verdict'].replace('supported at ', '')}",
                       "plan": RES["preregistration"], "file": str(f)})
    for k, nm in (("M1_two_wheelers", "two-wheeler"), ("M2_tractors", "tractor"), ("M3_passenger_vehicles", "passenger-vehicle")):
        row(k, f"A wetter monsoon is followed by faster {nm} retail growth", lambda x: x.get("reason") or f"ρ = {x['rho']:.2f} over {x['n']} food years; {pfmt(x)}")
    row("T4_december_registration_resale", "A December purchase loses more at resale than it saves", lambda x: f"median December offer {x['median_december_benefit_pct']}% vs one-year resale penalty {x['median_penalty_worst_pct']}% (worst case)")

# ---------- EV reality + Udaipur page ----------
def _csv(n): return list(csv.DictReader(open(f"knowledge/research/data/{n}.csv", encoding="utf-8")))
_evp = pathlib.Path("knowledge/research/results/2026-12-30-ev-reality-check.json")
EV = json.load(open(_evp, encoding="utf-8")) if _evp.exists() else None
_raj = next(r for r in csv.DictReader(open("knowledge/research/data/road_tax_states.csv", encoding="utf-8")) if r["state"] == "Rajasthan")
UDAIPUR = {"tax": _raj, "tax_source": src("road_tax_states.csv"), "fuel": _csv("udaipur_fuel"), "fuel_source": src("udaipur_fuel.csv"),
           "service": _csv("udaipur_service_centres"), "service_source": src("udaipur_service_centres.csv"),
           "heat_hill": _csv("heat_hill_effects"), "tariffs": _csv("ev_charging_tariffs"),
           "ev_rows": [r for r in EV["E2_five_year_cost"]["rows"] if r["state"] == "Rajasthan"] if EV else []}
EVOUT = {"result": EV, "policy": _csv("ev_policy_states"), "policy_source": src("ev_policy_states.csv")} if EV else None

out = {
 "newness": newness, "agreement": {"rows": agree_rows, "picks": PICKS,
   "counts": {k: sum(1 for r in agree_rows if r["kind"] == k) for k in ("agree", "partly", "disagree")}},
 "mileage": mileage, "twins": twins, "twin_of": TWIN_OF, "engines": ENGINES,
 "ncap": ncap, "ncap_summary": ncap_summary,
 "discounts": {"rows": disc, "source": src("discounts_dec2026.csv")},
 "spreads": spreads, "history": hist, "cpi_source": src("cpi_multiplier_to_2026.csv"),
 "tax": tax, "tax_source": src("road_tax_states.csv"), "resale": resale, "resale_source": src("resale_study_2026.csv"),
 "cost": COST, "match": {"dims": DIMS, "channels": CH_W, "models": match_models, "service_note": SERVICE_NOTE, "repro": repro},
 "jdpower": rd("jdpower_india_csi.csv"),
 "predictions": preds,
 "sent": {f"{mid}|{ch}": v for (mid, ch), v in SENT.items()},
 "cards": cards, "break_even": BREAK_EVEN,
 "prereg": PREREG, "ev": EVOUT, "udaipur": UDAIPUR,
}
pathlib.Path("data/research.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
print("newness rho age", newness["rho_age"], "p", newness["p_age"], "| rho sales", newness["rho_sales"], "p", newness["p_sales"])
print("agreement", out["agreement"]["counts"], "| mileage mean gap", mileage["mean_gap"])
print("TCO Delhi 5yr (lakh):", tco_results)
print("petrol breakdown", COST["checks"]["petrol_breakdown"], "dep share %", COST["checks"]["dep_share"])
print("break-even (Delhi, 5 yrs):", BREAK_EVEN)
print("cards:", {c: (x["n"], x["mean"], x["pred"]) for c, x in cards.items()})
print("match reproduction:", [(r["seg"], r["ch"], r["pick"], f'{r["pos"]}/{r["of"]}', r["top"]) for r in repro])
