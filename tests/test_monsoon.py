import csv, json, pathlib, subprocess


def first_commit(path):
    out = subprocess.run(["git", "log", "--diff-filter=A", "--format=%ct", "--", path], capture_output=True, text=True).stdout.split()
    return int(out[-1]) if out else None


def test_plan_before_code():
    plan = first_commit("knowledge/research/preregistration/2026-12-30-monsoon-rural-demand.md")
    code = first_commit("scripts/research/monsoon_rural.py")
    if plan and code:
        assert plan <= code


def test_handoff_file_for_curiosity_lab():
    rows = list(csv.DictReader(open("knowledge/research/results/rural_demand_food_year.csv", encoding="utf-8")))
    need = {"food_year", "rural_demand_growth_pct", "monsoon_pct_lpa", "two_wheeler_units_mean", "tractor_units_mean"}
    assert need <= set(rows[0])
    years = [int(r["food_year"]) for r in rows]
    assert years == sorted(years) and len(set(years)) == len(years)
    assert sum(1 for r in rows if r["rural_demand_growth_pct"]) >= 5


def test_verdicts():
    r = json.loads(pathlib.Path("knowledge/research/results/2026-12-30-monsoon-rural-demand.json").read_text())
    for k in ("M1_two_wheelers", "M2_tractors", "M3_passenger_vehicles"):
        assert r[k]["verdict"] in ("supported", "rejected", "untestable")
    assert r["M0_rural_split"]["verdict"] == "untestable"  # FADA's rural split is too short until ~2030
