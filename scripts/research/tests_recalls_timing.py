"""Pre-registered tests: recalls vs reviewers (family R) and four timing beliefs (family T).

Plan: knowledge/research/preregistration/2026-12-30-recalls-and-timing.md (committed before this file).
Writes knowledge/research/results/2026-12-30-recalls-and-timing.json and prints a summary.
Stdlib only; deterministic (seed 20261230). Run after build_research.py (it reads data/research.json for the
reviewer sentiment coding).
"""
import csv, itertools, json, math, pathlib, random, re, statistics as st

SEED, N_PERM, N_BOOT = 20261230, 50000, 10000
D = pathlib.Path("knowledge/research/data")
OUT = pathlib.Path("knowledge/research/results/2026-12-30-recalls-and-timing.json")
rd = lambda f: list(csv.DictReader(open(D / f, encoding="utf-8")))

def holm(ps):
    """ps: dict name -> p (None = untestable, left out). Returns dict name -> adjusted p."""
    items = sorted((p, k) for k, p in ps.items() if p is not None)
    m, adj, run = len(items), {}, 0.0
    for i, (p, k) in enumerate(items):
        run = max(run, min(1.0, (m - i) * p)); adj[k] = run
    return adj

def ranks(v):
    o = sorted(range(len(v)), key=lambda i: v[i]); r = [0.0] * len(v); i = 0
    while i < len(v):
        j = i
        while j + 1 < len(v) and v[o[j + 1]] == v[o[i]]: j += 1
        for k in range(i, j + 1): r[o[k]] = (i + j) / 2 + 1
        i = j + 1
    return r

def pearson(a, b):
    ma, mb = sum(a) / len(a), sum(b) / len(b)
    num = sum((x - ma) * (y - mb) for x, y in zip(a, b))
    den = math.sqrt(sum((x - ma) ** 2 for x in a) * sum((y - mb) ** 2 for y in b))
    return num / den if den else 0.0

spearman = lambda a, b: pearson(ranks(a), ranks(b))

# ---------------------------------------------------------------- family R: recalls
BRAND_RX = [("Maruti Suzuki", r"MARUTI"), ("Hyundai", r"HYUNDAI"), ("Tata", r"TATA"), ("Mahindra", r"MAHINDRA"),
            ("Toyota", r"TOYOTA"), ("Kia", r"\bKIA\b"), ("Honda", r"HONDA"), ("Skoda-VW", r"SKODA|VOLKSWAGEN"),
            ("Renault", r"RENAULT"), ("MG", r"\bMG\b"), ("Nissan", r"NISSAN"), ("Mercedes-Benz", r"MERCEDES"),
            ("BMW", r"\bBMW\b"), ("Ford", r"\bFORD\b"), ("Fiat", r"FIAT|FCA|STELLANTIS|PCA AUTO"), ("Volvo", r"VOLVO")]

def fada_brand(oem):
    for b, rx in BRAND_RX:
        if re.search(rx, oem, re.I): return b
    return None

def pv_sales():
    s = {}
    for r in rd("fada_oem_monthly.csv"):
        if r["category"] != "PV" or r["level"] == "member" or not r["units"] or not ("2019-01" <= r["month"] <= "2026-11"): continue
        b = fada_brand(r["oem"])
        if b: s[b] = s.get(b, 0) + float(r["units"])
    return s

RECALLS = [r for r in rd("recalls_siam.csv") if r["segment"] == "pv" and "2019-01-01" <= r["recall_date"] <= "2026-12-30"]
PORTAL_BRANDS = {r["brand"] for r in rd("recalls_siam.csv") if r["segment"] == "pv"}

def r1(rng):
    sales = pv_sales(); tot = sum(sales.values())
    share = {b: v / tot for b, v in sales.items()}
    elig = sorted(b for b, sh in share.items() if sh >= 0.01 and b in PORTAL_BRANDS)
    left_out = sorted(b for b, sh in share.items() if sh >= 0.01 and b not in PORTAL_BRANDS)
    obs = {b: sum(1 for r in RECALLS if r["brand"] == b) for b in elig}
    veh = {b: sum(int(r["vehicles"] or 0) for r in RECALLS if r["brand"] == b) for b in elig}
    n = sum(obs.values()); w = [share[b] for b in elig]; sw = sum(w); exp = {b: n * share[b] / sw for b in elig}
    chi = lambda o: sum((o[b] - exp[b]) ** 2 / exp[b] for b in elig)
    stat = chi(obs); hits = 0
    for _ in range(N_PERM):
        draw = rng.choices(elig, weights=w, k=n); o = {b: 0 for b in elig}
        for b in draw: o[b] += 1
        hits += chi(o) >= stat
    p = (hits + 1) / (N_PERM + 1)
    table = [{"brand": b, "pv_retail_2019_2026": int(sales[b]), "share_pct": round(share[b] * 100, 2), "campaigns": obs[b],
              "expected_campaigns": round(exp[b], 1), "vehicles_recalled": veh[b],
              "vehicles_per_1000_sold": round(veh[b] / sales[b] * 1000, 2), "campaigns_per_100k_sold": round(obs[b] / sales[b] * 1e5, 2)}
             for b in elig]
    return {"stat_chi2": round(stat, 1), "n_campaigns": n, "p": p, "brands": table, "left_out_not_on_portal": left_out}, table

BITURBO_RANK = {"Toyota": 1, "Honda": 2, "Hyundai": 3.5, "Maruti Suzuki": 3.5, "Renault": 5.5, "Skoda-VW": 5.5, "Tata": 7}

def r3(table):
    rate = {t["brand"]: t["vehicles_per_1000_sold"] for t in table}
    bs = [b for b in BITURBO_RANK if b in rate]
    x = [BITURBO_RANK[b] for b in bs]; y = [rate[b] for b in bs]
    rho = spearman(x, y); perms = list(itertools.permutations(y))
    p = sum(1 for yy in perms if spearman(x, list(yy)) >= rho - 1e-12) / len(perms)
    camp = {t["brand"]: t["campaigns_per_100k_sold"] for t in table}
    return {"n": len(bs), "rho": round(rho, 3), "p": p, "rho_campaign_rate": round(spearman(x, [camp[b] for b in bs]), 3),
            "pairs": [{"brand": b, "biturbo_rank": BITURBO_RANK[b], "vehicles_per_1000_sold": rate[b]} for b in bs]}

# model -> brand on the portal (None = maker not on the portal, so recalls can't be seen)
MODEL_BRAND = [("Maruti Suzuki", r"^Maruti"), ("Hyundai", r"^Hyundai"), ("Tata", r"^Tata"), ("Mahindra", r"^Mahindra"),
               ("Toyota", r"^Toyota"), ("Kia", r"^Kia"), ("Honda", r"^Honda"), ("Skoda-VW", r"^(Skoda|Volkswagen)"),
               ("Renault", r"^Renault"), ("Nissan", r"^Nissan"), ("Mercedes-Benz", r"^Mercedes"), ("BMW", r"^BMW")]
# nameplates first launched in India after 2024-06 (pre-registered exclusion: < 2.5 years of exposure)
LATE = {"victoris": "2025-09", "syros": "2025-02", "kylaq": "2025-02", "sierra": "2025-11", "sierraev": "2026-06",
        "tharroxx": "2024-08", "windsor": "2024-09", "be6": "2024-11", "xev9e": "2024-11", "curvvev": "2024-08",
        "harrierev": "2025-06"}

def r2(rng):
    cars = json.load(open("data/cars.json"))["models"]; sent = json.load(open("data/research.json"))["sent"]
    flagged = {mid for r in RECALLS for mid in r["models"].split(";") if mid}
    rows, excl = [], []
    for m in cars:
        if not m["verdicts"]: continue
        brand = next((b for b, rx in MODEL_BRAND if re.search(rx, m["name"])), None)
        if brand is None: excl.append((m["id"], "maker not on the SIAM portal")); continue
        if m["id"] in LATE: excl.append((m["id"], f"launched {LATE[m['id']]}")); continue
        vals = [v for k, v in sent.items() if k.split("|")[0] == m["id"]]
        rows.append({"id": m["id"], "brand": brand, "mean_sentiment": round(sum(vals) / len(vals), 3), "recalled": m["id"] in flagged})
    a = [r["mean_sentiment"] for r in rows if not r["recalled"]]; b = [r["mean_sentiment"] for r in rows if r["recalled"]]
    diff = lambda a, b: sum(a) / len(a) - sum(b) / len(b)
    obs = diff(a, b); pool = a + b; na = len(a); hits = 0
    for _ in range(N_PERM):
        rng.shuffle(pool); hits += diff(pool[:na], pool[na:]) >= obs - 1e-12
    boots = sorted(diff([rng.choice(a) for _ in a], [rng.choice(b) for _ in b]) for _ in range(N_BOOT))
    return {"n": len(rows), "n_recalled": len(b), "n_not_recalled": len(a), "mean_not_recalled": round(sum(a) / len(a), 3),
            "mean_recalled": round(sum(b) / len(b), 3), "diff": round(obs, 3), "p": (hits + 1) / (N_PERM + 1),
            "ci95": [round(boots[int(0.025 * N_BOOT)], 3), round(boots[int(0.975 * N_BOOT)], 3)], "models": rows, "excluded": excl}

def areas():
    out = {}
    for r in RECALLS: out[r["area"]] = out.get(r["area"], 0) + 1
    return dict(sorted(out.items(), key=lambda x: -x[1]))

# ---------------------------------------------------------------- family T: timing
def t1():
    dec = {r["model"]: r for r in rd("discounts_dec2026.csv")}
    other = {}
    for r in rd("discounts_monthly_2026.csv"): other.setdefault(r["model"], []).append(float(r["max_benefit_rs"]))
    pairs, skipped = [], []
    for mod, vs in sorted(other.items()):
        d = dec.get(mod)
        if not d or not d["start_price_lakh"]: skipped.append(mod); continue
        start = float(d["start_price_lakh"]) * 1e5
        pairs.append({"model": mod, "dec_pct": round(float(d["max_benefit_rs"]) / start * 100, 2),
                      "other_mean_pct": round(sum(vs) / len(vs) / start * 100, 2), "months": len(vs)})
    diffs = [p["dec_pct"] - p["other_mean_pct"] for p in pairs]; n = len(diffs)
    res = {"n_pairs": n, "skipped_no_start_price": skipped, "pairs": pairs}
    if n < 8: res.update(p=None, verdict="untestable", reason="fewer than 8 paired models"); return res
    obs = sum(diffs) / n
    hits = sum(1 for signs in itertools.product((1, -1), repeat=n) if sum(s * d for s, d in zip(signs, diffs)) / n >= obs - 1e-12)
    res.update(mean_diff_pct_points=round(obs, 2), median_diff=round(st.median(diffs), 2), p=hits / 2 ** n,
               n_december_bigger=sum(1 for x in diffs if x > 0))
    return res

def t2():
    rows = rd("fada_price_mentions.csv"); months = [int(r["effective_month"]) for r in rows]; n, k = len(months), months.count(1)
    p = sum(math.comb(n, i) * (1 / 12) ** i * (11 / 12) ** (n - i) for i in range(k, n + 1))
    by = {m: months.count(m) for m in range(1, 13)}; top = max(by.values())
    return {"n_mentions": n, "n_january": k, "share_january": round(k / n, 3), "p": p, "by_month": by,
            "january_most_common": by[1] == top, "months_tied_top": [m for m, c in by.items() if c == top]}

def t3(rng=None):
    flags = {r["model"]: r["replacement_due"] == "yes" for r in rd("replacement_due_dec2026.csv")}
    dec = [r for r in rd("discounts_dec2026.csv") if r["benefit_pct_of_start"]]
    yes = [float(r["benefit_pct_of_start"]) for r in dec if flags.get(r["model"])]
    no = [float(r["benefit_pct_of_start"]) for r in dec if not flags.get(r["model"])]
    n_flag = sum(flags.values())
    res = {"n_flagged": n_flag, "flagged": [m for m, f in flags.items() if f], "n_flagged_with_pct": len(yes),
           "median_others_pct": round(st.median(no), 2) if no else None}
    if n_flag < 4 or len(yes) < 4:
        res.update(p=None, verdict="untestable", reason=f"{n_flag} flagged model(s) ({len(yes)} with a start price); the pre-registration needs 4")
        return res
    rng = rng or random.Random(SEED); obs = st.median(yes) - st.median(no); pool = yes + no; hits = 0
    for _ in range(N_PERM):
        rng.shuffle(pool); hits += st.median(pool[:len(yes)]) - st.median(pool[len(yes):]) >= obs - 1e-12
    res.update(diff_median=round(obs, 2), p=(hits + 1) / (N_PERM + 1))
    return res

SEG = {"Tata Nexon": "Compact SUV", "Hyundai Venue": "Compact SUV", "Kia Sonet": "Compact SUV", "Kia Syros": "Compact SUV",
       "Hyundai Creta petrol": "Midsize SUV", "Hyundai Creta N Line": "Midsize SUV", "Kia Seltos": "Midsize SUV",
       "Tata Sierra": "Midsize SUV", "Tata Curvv": "Midsize SUV"}

def t4():
    res = {r["segment"]: r for r in rd("resale_study_2026.csv")}
    slope = {s: (float(res[s]["dep_5yr_pct"]) - float(res[s]["dep_3yr_pct"])) / 2 for s in sorted(set(SEG.values()))}
    dec = [r for r in rd("discounts_dec2026.csv") if r["model"] in SEG and r["benefit_pct_of_start"]]
    rows = [{"model": r["model"], "segment": SEG[r["model"]], "dec_benefit_pct": float(r["benefit_pct_of_start"]),
             "penalty_worst_pct": round(slope[SEG[r["model"]]], 2), "penalty_half_pct": round(slope[SEG[r["model"]]] / 2, 2)} for r in dec]
    med_b = st.median(x["dec_benefit_pct"] for x in rows); med_w = st.median(x["penalty_worst_pct"] for x in rows)
    med_h = st.median(x["penalty_half_pct"] for x in rows)
    verdict = "supported" if med_w > med_b else ("rejected" if med_w <= med_b and med_h <= med_b and med_w < med_b else "mixed")
    return {"segment_slope_pct_per_year": {k: round(v, 2) for k, v in slope.items()}, "rows": rows, "median_december_benefit_pct": med_b,
            "median_penalty_worst_pct": med_w, "median_penalty_half_pct": med_h, "verdict": verdict,
            "note": "penalty is % of the original on-road price, benefit % of the ex-showroom start price; on-road is higher, so the penalty in ex-showroom terms is somewhat larger than shown"}

def run():
    rng = random.Random(SEED)
    R1, table = r1(rng); R2 = r2(rng); R3 = r3(table)
    adjR = holm({"R1": R1["p"], "R2": R2["p"], "R3": R3["p"]})
    for k, x in (("R1", R1), ("R2", R2), ("R3", R3)):
        x["p_holm"] = adjR[k]; x["verdict"] = "supported" if adjR[k] < 0.05 else "rejected"
    T1, T2, T3, T4 = t1(), t2(), t3(), t4()
    adjT = holm({"T1": T1.get("p"), "T2": T2["p"], "T3": T3.get("p")})
    if T1.get("p") is not None:
        T1["p_holm"] = adjT["T1"]; T1["verdict"] = "supported" if adjT["T1"] < 0.05 else "rejected"
    T2["p_holm"] = adjT["T2"]; T2["verdict"] = "supported" if adjT["T2"] < 0.05 and T2["january_most_common"] else "rejected"
    out = {"preregistration": "knowledge/research/preregistration/2026-12-30-recalls-and-timing.md", "seed": SEED,
           "R1_recalls_cluster_by_brand": R1, "R2_praise_predicts_fewer_recalls": R2, "R3_biturbo_service_rank_vs_recalls": R3,
           "recall_areas_2019_2026": areas(), "T1_december_offers_bigger": T1, "T2_prices_rise_in_january": T2,
           "T3_discount_before_replacement": T3, "T4_december_registration_resale": T4}
    OUT.parent.mkdir(parents=True, exist_ok=True)
    def rnd(x):  # 8 decimals: identical output across Python versions (float sums differ in the last bits)
        if isinstance(x, float): return round(x, 8)
        if isinstance(x, dict): return {k: rnd(v) for k, v in x.items()}
        if isinstance(x, list): return [rnd(v) for v in x]
        return x
    out = rnd(out)
    OUT.write_text(json.dumps(out, indent=1, ensure_ascii=False))
    return out

if __name__ == "__main__":
    o = run()
    for k, v in o.items():
        if isinstance(v, dict) and "verdict" in v:
            print(k, "|", v["verdict"], "| p", v.get("p"), "| holm", v.get("p_holm"), "|",
                  {kk: v[kk] for kk in ("stat_chi2", "rho", "diff", "ci95", "mean_diff_pct_points", "n_pairs", "share_january", "n_mentions", "median_december_benefit_pct", "median_penalty_worst_pct", "reason") if kk in v})
