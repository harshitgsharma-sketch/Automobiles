import json, pathlib, subprocess, sys

sys.path.insert(0, "scripts/research")


def first_commit(path):
    out = subprocess.run(["git", "log", "--diff-filter=A", "--format=%ct", "--", path], capture_output=True, text=True).stdout.split()
    return int(out[-1]) if out else None


def test_plan_committed_before_code():
    plan = first_commit("knowledge/research/preregistration/2026-12-30-ev-reality-check.md")
    code = first_commit("scripts/research/ev_reality.py")
    if plan and code:
        assert plan <= code


def test_cost_constants_match_the_site():
    """ev_reality.py mirrors build_research.py's cost model; fail if they drift apart."""
    src = pathlib.Path("scripts/research/ev_reality.py").read_text()
    ns = {}
    exec(src.split("def rows")[0], ns)  # constants only
    cost = json.loads(pathlib.Path("data/research.json").read_text())["cost"]
    assert ns["DEP"] == cost["dep"] and ns["INS"] == cost["insurance"] and ns["EV_EXTRA_DEP_ASSUMED"] == cost["ev_extra_dep"]
    pre = {p["k"]: p for p in cost["presets"]}
    for k, (price, eff, fuel, svc) in ns["PRESETS"].items():
        assert (pre[k]["price"], pre[k]["eff"], pre[k]["fuel"], pre[k]["service"]) == (price, eff, fuel, svc)


def test_results():
    r = json.loads(pathlib.Path("knowledge/research/results/2026-12-30-ev-reality-check.json").read_text())
    assert r["E1_ev_depreciation_6b"]["verdict"] in ("supported", "rejected", "mixed", "untestable")
    rows = r["E2_five_year_cost"]["rows"]
    assert {(x["state"], x["km_month"]) for x in rows} == {(s, k) for s in ("Delhi", "Rajasthan") for k in (500, 1000, 2000)}
    for x in rows:  # more home charging can only make the EV cheaper
        assert x["lakh_80_20"]["EV"] <= x["lakh_50_50"]["EV"]
