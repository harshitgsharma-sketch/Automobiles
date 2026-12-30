"""The predictions ledger is append-only, and the creator-grades export matches the shared format."""
import csv, pathlib
import grade_predictions as G

K = pathlib.Path("knowledge")
SHARED = ["ledger_id", "channel", "item", "date", "stance", "horizon_months", "due", "status", "excess_pct", "benchmark", "correct"]


def test_locked_rows_unchanged():
    preds, fields = G.load_predictions()
    lock = [l.split() for l in (K / "predictions.lock").read_text().splitlines() if l.strip()]
    assert lock, "no locked rows"
    for pid, h in lock:
        i = int(pid.split("-")[1]) - 1
        assert i < len(preds), f"{pid} is locked but the row is gone (rows may only be appended)"
        assert G.row_hash(preds[i], fields) == h, f"{pid} was edited after it was settled"


def test_every_settled_row_is_locked():
    preds, _ = G.load_predictions()
    locked = {l.split()[0] for l in (K / "predictions.lock").read_text().splitlines() if l.strip()}
    for i, p in enumerate(preds):
        if p["status"] != "open": assert G.pred_id(i) in locked, G.pred_id(i)


def test_grades_reference_real_calls_and_are_unique():
    preds, _ = G.load_predictions()
    ids = {G.pred_id(i) for i in range(len(preds))}
    grades = list(csv.DictReader(open(K / "predictions_grades.csv")))
    keys = [(g["pred_id"], g["method"]) for g in grades]
    assert len(keys) == len(set(keys)), "a call was graded twice by the same method"
    for g in grades:
        assert g["pred_id"] in ids
        assert g["outcome"] in ("hit", "miss", "unclear", "partial")
        if g["method"].startswith("auto"): assert g["source"].startswith("http")


def test_checks_are_well_formed():
    preds, _ = G.load_predictions()
    for c in csv.DictReader(open(K / "prediction_checks.csv")):
        assert int(c["pred_id"].split("-")[1]) <= len(preds)
        assert c["op"] in G.OPS
        float(c["target"])


def test_dry_run_and_export_format():
    G.run(write=False)
    with open(K / "creator_grades.csv") as f:
        r = csv.DictReader(f)
        assert r.fieldnames == SHARED
        rows = list(r)
    preds, _ = G.load_predictions()
    assert len(rows) == len(preds)
    for row in rows:
        assert row["ledger_id"].startswith("automobiles:AP-")
        assert row["correct"] in ("", "0", "1")
        assert row["stance"] in ("", "-1", "0", "1")


def test_every_call_has_kind_and_boldness():
    preds, _ = G.load_predictions()
    for i, p in enumerate(preds):
        assert p["kind"] in ("explicit", "implicit"), G.pred_id(i)
        assert p["boldness"] in ("low", "medium", "high"), G.pred_id(i)


def test_auto_grading_metrics():
    d = G.Data()
    v, src = d.value("fada_units", "PV", "2026-11")
    assert v == 473673 and src.startswith("https://fada.in/")
    v, _ = d.value("fada_yoy", "PV", "2026-11")
    assert abs(v - 10.74) < 0.01
    v, _ = d.value("model_rank", "Mid-size SUV (4.2-4.5 m)|Hyundai Creta", "2026-10")
    assert v == 1
    v, _ = d.value("model_rank", "Mid-size SUV (4.2-4.5 m)|Tata Sierra", "2026-10")
    assert v == 6
    v, _ = d.value("oem_rank", "2W|HERO", "2026-11")
    assert v == 1
