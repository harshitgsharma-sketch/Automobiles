import json, pathlib, subprocess

PLAN = "knowledge/research/preregistration/2026-12-30-recalls-and-timing.md"
RES = pathlib.Path("knowledge/research/results/2026-12-30-recalls-and-timing.json")

def first_commit(path):
    out = subprocess.run(["git", "log", "--diff-filter=A", "--format=%ct", "--", path], capture_output=True, text=True).stdout.split()
    return int(out[-1]) if out else None

def test_plan_committed_before_code():
    plan, code = first_commit(PLAN), first_commit("scripts/research/tests_recalls_timing.py")
    if plan is None or code is None:  # shallow clone or not yet committed
        return
    assert plan <= code

def test_results_have_verdicts():
    r = json.loads(RES.read_text())
    keys = [k for k in r if k[:2] in ("R1", "R2", "R3", "T1", "T2", "T3", "T4")]
    assert len(keys) == 7
    for k in keys:
        assert r[k]["verdict"] in ("supported", "rejected", "untestable", "mixed")
        if r[k]["verdict"] != "untestable" and k[:2] != "T4":
            assert 0 <= r[k]["p_holm"] <= 1 and r[k]["p_holm"] >= r[k]["p"] - 1e-12

def test_holm():
    import sys; sys.path.insert(0, "scripts/research")
    import tests_recalls_timing as T
    adj = T.holm({"a": 0.01, "b": 0.04, "c": 0.03, "d": None})
    assert adj == {"a": 0.03, "c": 0.06, "b": 0.06}
