"""Monsoon -> rural vehicle demand, as pre-registered in
knowledge/research/preregistration/2026-12-30-monsoon-rural-demand.md

Writes
  knowledge/research/results/2026-12-30-monsoon-rural-demand.json  (M0-M3 results)
  knowledge/research/results/rural_demand_food_year.csv            (CURIOSITY-LAB M3 hand-off series)
Stdlib only; exact permutation, so no seed is needed.
"""
import csv, itertools, json, pathlib

D = pathlib.Path("knowledge/research/data")
RES = pathlib.Path("knowledge/research/results")
PLAN = "knowledge/research/preregistration/2026-12-30-monsoon-rural-demand.md"
MIN_MONTHS, MIN_PAIRS = 10, 6
COVID = {2019, 2020}

rain = {int(r["year"]): float(r["jjas_pct_lpa"]) for r in csv.DictReader(open(D / "imd_monsoon_lpa.csv", encoding="utf-8"))}
monthly = {}
for r in csv.DictReader(open(D / "fada_monthly.csv", encoding="utf-8")):
    monthly[(r["category"], r["month"])] = float(r["units"])


def food_year(month):
    y, m = int(month[:4]), int(month[5:7])
    return y - (m < 10)


def fy_means(cat, series=None):
    series = series or {m: u for (c, m), u in monthly.items() if c == cat}
    by = {}
    for m, u in series.items():
        by.setdefault(food_year(m), []).append(u)
    return {y: (sum(v) / len(v), len(v)) for y, v in by.items() if len(v) >= MIN_MONTHS}


def growth(means):
    return {y: means[y][0] / means[y - 1][0] - 1 for y in means if y - 1 in means}


def ranks(v):
    o = sorted(range(len(v)), key=lambda i: v[i]); r = [0.0] * len(v); i = 0
    while i < len(o):
        j = i
        while j + 1 < len(o) and v[o[j + 1]] == v[o[i]]: j += 1
        for k in range(i, j + 1): r[o[k]] = (i + j) / 2 + 1
        i = j + 1
    return r


def spearman(x, y):
    rx, ry = ranks(x), ranks(y); n = len(x); mx = my = (n + 1) / 2
    num = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    den = (sum((a - mx) ** 2 for a in rx) * sum((b - my) ** 2 for b in ry)) ** 0.5
    return num / den if den else 0.0


def test(g, drop=()):
    yrs = sorted(y for y in g if y in rain and y not in drop)
    if len(yrs) < MIN_PAIRS:
        return {"n": len(yrs), "years": yrs, "verdict": "untestable", "p": None,
                "reason": f"{len(yrs)} paired food years; the plan needs {MIN_PAIRS}"}
    x = [rain[y] for y in yrs]; y = [g[k] for k in yrs]
    rho = spearman(x, y)
    perms = list(itertools.permutations(y))
    p = sum(1 for q in perms if spearman(x, list(q)) >= rho - 1e-12) / len(perms)
    return {"n": len(yrs), "years": yrs, "rho": rho, "p": p,
            "pairs": [{"food_year": k, "monsoon_pct_lpa": rain[k], "growth_pct": round(g[k] * 100, 2)} for k in yrs]}


def holm(ps):
    items = sorted((p, k) for k, p in ps.items() if p is not None); m = len(items); out = {}; run = 0
    for i, (p, k) in enumerate(items):
        run = max(run, min(1.0, (m - i) * p)); out[k] = run
    return out


out = {"preregistration": PLAN}
cats = {"M1_two_wheelers": "2W", "M2_tractors": "TRAC", "M3_passenger_vehicles": "PV"}
means = {c: fy_means(c) for c in cats.values()}
for key, c in cats.items():
    out[key] = test(growth(means[c]))
    out[key]["sensitivity_without_covid_years"] = test(growth(means[c]), drop=COVID)
adj = holm({k: out[k]["p"] for k in cats})
for k in cats:
    t = out[k]
    if t.get("verdict") == "untestable":
        continue
    t["p_holm"] = adj[k]
    t["verdict"] = "supported" if adj[k] < 0.05 and t["rho"] > 0 else "rejected"
    s = t["sensitivity_without_covid_years"]
    if s.get("p") is not None: s["direction"] = "positive" if s["rho"] > 0 else "negative"

# ---------- M0: rural units from FADA's rural share ----------
share = {r["period"]: float(r["rural_pct"]) / 100 for r in csv.DictReader(open(D / "fada_rural_share.csv", encoding="utf-8"))
         if r["category"] == "2W" and len(r["period"]) == 7}
rural_2w = {m: monthly[("2W", m)] * s for m, s in share.items() if ("2W", m) in monthly}
rm = fy_means("2W", rural_2w)
rg = growth(rm)
out["M0_rural_split"] = {"rural_2w_mean_monthly_units": {y: round(v[0]) for y, v in rm.items()}, "growth": {y: round(g * 100, 2) for y, g in rg.items()},
                         "verdict": "untestable" if len(rg) < MIN_PAIRS else "see sensitivity",
                         "reason": f"FADA's rural split starts in 2024: {len(rm)} complete food years, {len(rg)} growth pair(s); the plan needs {MIN_PAIRS}"}

# ---------- hand-off CSV for CURIOSITY-LAB ----------
rows = []
for y in sorted(set(means["2W"]) | set(means["TRAC"])):
    w, t, p = means["2W"].get(y), means["TRAC"].get(y), means["PV"].get(y)
    comb = (w[0] + t[0]) if w and t else None
    prev = (means["2W"].get(y - 1), means["TRAC"].get(y - 1))
    g = (comb / (prev[0][0] + prev[1][0]) - 1) * 100 if comb and all(prev) else None
    sm = [share[m] for m in share if food_year(m) == y]
    rshare = sum(sm) / len(sm) if len(sm) >= MIN_MONTHS else None  # only food years FADA's rural split fully covers
    rows.append({"food_year": y, "two_wheeler_units_mean": round(w[0]) if w else "", "tractor_units_mean": round(t[0]) if t else "",
                 "pv_units_mean": round(p[0]) if p else "", "months_2w": w[1] if w else 0, "months_trac": t[1] if t else 0,
                 "rural_demand_growth_pct": round(g, 3) if g is not None else "",
                 "rural_share_2w_pct": round(rshare * 100, 2) if rshare else "", "monsoon_pct_lpa": rain.get(y, "")})
with open(RES / "rural_demand_food_year.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)


def rnd(x):
    if isinstance(x, float): return round(x, 8)
    if isinstance(x, dict): return {str(k): rnd(v) for k, v in x.items()}
    if isinstance(x, list): return [rnd(v) for v in x]
    return x


(RES / "2026-12-30-monsoon-rural-demand.json").write_text(json.dumps(rnd(out), indent=1, ensure_ascii=False))
for k in cats:
    t = out[k]; s = t["sensitivity_without_covid_years"]
    print(k, t["verdict"], "n", t["n"], "rho", round(t.get("rho", 0), 3), "p", t.get("p"), "holm", t.get("p_holm"), "| no-covid rho", round(s.get("rho", 0), 3), "n", s["n"])
print("M0", out["M0_rural_split"])
print("hand-off rows", len(rows), rows[-2:])
