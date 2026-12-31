"""EV reality check, as pre-registered in
knowledge/research/preregistration/2026-12-30-ev-reality-check.md

E1 (6b): do EVs lose value faster than equivalent petrol cars? Published resale reports only.
E2: five-year cost of an EV against a strong hybrid and CNG, in Delhi and Rajasthan, with a
    home/public charging blend (decision rule, no p-value).
E3: state EV policy table (descriptive; the data file is the result).

Stdlib only. Writes knowledge/research/results/2026-12-30-ev-reality-check.json.
The cost model mirrors tco() in scripts/build_research.py; tests/test_ev_reality.py checks that
the constants below still match what build_research.py publishes in data/research.json.
"""
import csv, json, pathlib, random, statistics

D = pathlib.Path("knowledge/research/data")
OUT = pathlib.Path("knowledge/research/results/2026-12-30-ev-reality-check.json")
SEED, NBOOT = 20261230, 10000

# --- the existing cost model's constants (same values as COST in build_research.py) ---
DEP = [0, 21, 27, 33, 37, 41, 45, 49]
INS = [3.5, 2.6, 2.3, 2.1, 1.9, 1.8, 1.7]
EV_EXTRA_DEP_ASSUMED = 10
PRESETS = {  # price (lakh), real efficiency, fuel, service per year
    "CNG": (12.0, 18.0, "CNG", 11000),
    "Strong hybrid": (16.5, 21.8, "Petrol", 11000),
    "EV": (17.5, 6.5, "Electricity", 6000),
}


def rows(name):
    return list(csv.DictReader(open(D / f"{name}.csv", encoding="utf-8")))


def tax_rate(state, price, fuel):
    t = next(r for r in rows("road_tax_states") if r["state"] == state)
    if fuel == "Electricity":
        return float(t["ev_rate_10to20"]) / 100
    s = [float(t[k]) for k in ("petrol_upto5", "petrol_5to10", "petrol_10to20", "petrol_above20")]
    s = s[0 if price <= 5 else 1 if price <= 10 else 2 if price <= 20 else 3]
    return s * float(t["tax_cess_multiplier"]) / 100


def tco(kind, state, fuel_price, km_month, ev_extra_dep, years=5):
    price, eff, fuel, service = PRESETS[kind]
    ex = price * 1e5
    onroad = ex * (1 + tax_rate(state, price, fuel)) + ex * INS[0] / 100 + 15000
    km = km_month * 12 * years
    energy = km / eff * fuel_price[fuel]
    ins = sum(ex * INS[y] / 100 for y in range(1, years))
    dep = onroad * (DEP[years] + (ev_extra_dep if fuel == "Electricity" else 0)) / 100
    return dep + energy + ins + service * years


# ---------- E1 ----------
pairs = rows("ev_resale_published")
gaps = [float(r["petrol_retained_pct"]) - float(r["ev_retained_pct"]) for r in pairs]
n = len(gaps)
E1 = {"n_pairs": n, "gaps": gaps}
if n >= 5:
    obs = statistics.mean(gaps)
    flips = [statistics.mean([g * s for g, s in zip(gaps, [1 if (m >> i) & 1 else -1 for i in range(n)])]) for m in range(2 ** n)]
    p = sum(1 for f in flips if f >= obs - 1e-12) / len(flips)
    rng = random.Random(SEED)
    boots = sorted(statistics.mean(rng.choices(gaps, k=n)) for _ in range(NBOOT))
    E1.update(mean_gap=obs, p=p, ci95=[boots[int(0.025 * NBOOT)], boots[int(0.975 * NBOOT)]],
              verdict="supported" if p < 0.05 and obs > 0 else "rejected")
elif n >= 2:
    obs = statistics.mean(gaps)
    E1.update(mean_gap=obs, verdict="supported" if all(g > 0 for g in gaps) and obs >= 5 else "rejected" if obs <= 0 else "mixed")
else:
    E1.update(verdict="untestable",
              reason=f"{n} qualifying pairs: no published used-car report gives EV and petrol retention (see ev_resale_published.source.txt); the 10-point extra EV depreciation stays an assumption")
ev_extra = E1["mean_gap"] if E1.get("verdict") in ("supported", "rejected", "mixed") else EV_EXTRA_DEP_ASSUMED

# ---------- E2 ----------
tar = rows("ev_charging_tariffs")
get = lambda place, kind: next(float(r["rs_per_kwh"]) for r in tar if r["place"].startswith(place) and r["kind"] == kind)
public = (get("India", "public_dc_low") + get("India", "public_dc_high")) / 2
# an EV adds 75-310 kWh a month, so the marginal slab is the higher Delhi "home" row (201-400 units)
home = {"Delhi": max(float(r["rs_per_kwh"]) for r in tar if r["place"] == "Delhi" and r["kind"] == "home"),
        "Rajasthan": get("Rajasthan", "home") + get("Rajasthan", "home_surcharge")}
uf = {r["fuel"]: float(r["rs_per_unit"]) for r in rows("udaipur_fuel")}
FUEL = {"Delhi": {"Petrol": 102.12, "CNG": 86.98},  # build_research COST["fuel"], Dec 2026
        "Rajasthan": {"Petrol": uf["Petrol"], "CNG": uf["CNG"]}}

E2 = {"public_dc_rs_per_kwh": public, "home_rs_per_kwh": home, "ev_extra_dep_pts": ev_extra,
      "fuel": FUEL, "rows": [], "rule": "EV cheapest at a distance only if it beats both the strong hybrid and CNG with 80/20 home/public charging AND is within 5% of the cheapest with 50/50"}
for state in ("Delhi", "Rajasthan"):
    for kmm in (500, 1000, 2000):
        res = {}
        for share_home, tag in ((0.8, "80/20"), (0.5, "50/50")):
            fp = dict(FUEL[state], Electricity=share_home * home[state] + (1 - share_home) * public)
            res[tag] = {k: round(tco(k, state, fp, kmm, ev_extra) / 1e5, 2) for k in PRESETS}
        a, b = res["80/20"], res["50/50"]
        ev_wins = a["EV"] < min(a["Strong hybrid"], a["CNG"]) and b["EV"] <= 1.05 * min(b.values())
        cheapest = min(a, key=a.get)
        E2["rows"].append({"state": state, "km_month": kmm, "lakh_80_20": a, "lakh_50_50": b,
                           "cheapest_80_20": cheapest, "ev_cheapest_robust": ev_wins})
# sensitivity: Udaipur CNG at the higher tracker price
fp = dict(FUEL["Rajasthan"], CNG=uf["CNG_alt"], Electricity=0.8 * home["Rajasthan"] + 0.2 * public)
E2["sensitivity_rajasthan_cng_109"] = {k: round(tco(k, "Rajasthan", fp, 1000, ev_extra) / 1e5, 2) for k in PRESETS}
ev_rob = [r for r in E2["rows"] if r["ev_cheapest_robust"]]
E2["verdict"] = ("supported at " + ", ".join(f"{r['state']} {r['km_month']} km" for r in ev_rob)) if ev_rob else "rejected at every distance"
E2["summary"] = {f"{r['state']} {r['km_month']}": r["cheapest_80_20"] for r in E2["rows"]}

# ---------- E3 ----------
pol = rows("ev_policy_states")
E3 = {"states": len(pol), "zero_road_tax": sum(1 for r in pol if r["ev_road_tax"].startswith("0%")),
      "subsidy_found": sum(1 for r in pol if not r["purchase_subsidy_cars"].startswith("not found"))}


def rnd(x):
    if isinstance(x, float): return round(x, 8)
    if isinstance(x, dict): return {k: rnd(v) for k, v in x.items()}
    if isinstance(x, list): return [rnd(v) for v in x]
    return x


out = rnd({"preregistration": "knowledge/research/preregistration/2026-12-30-ev-reality-check.md",
           "E1_ev_depreciation_6b": E1, "E2_five_year_cost": E2, "E3_state_policies": E3})
OUT.write_text(json.dumps(out, indent=1, ensure_ascii=False))
print("E1", E1["verdict"], E1.get("reason", ""))
for r in E2["rows"]: print("E2", r["state"], r["km_month"], r["lakh_80_20"], "| 50/50", r["lakh_50_50"], "| EV robust:", r["ev_cheapest_robust"])
print("E2 verdict:", E2["verdict"], "| sensitivity CNG 109:", E2["sensitivity_rajasthan_cng_109"])
print("E3", E3)
