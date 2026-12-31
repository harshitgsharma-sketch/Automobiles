import csv, pathlib
import sys; sys.path.insert(0, "scripts/recalls")
import siam_recalls as S

def test_parse_fixture():
    rows = S.parse(pathlib.Path("tests/fixtures/siam_recall_excerpt.html").read_text())
    assert len(rows) == 3 and all(len(r) >= 10 for r in rows)
    assert "Maruti" in rows[0][1] and "Motorcycle" in rows[2][1]

def test_coding_rules():
    assert S.area("Possible defect in the driver airbag inflator") == "airbag/restraint"
    assert S.area("Software update for the engine control unit") == "fuel/engine"  # first match wins: documented order
    assert S.area("") == "unknown"
    assert S.models("Vitara Brezza, Swift Dzire") == "dzire;brezza"
    assert S.models("Swift") == "swift" and S.brand("Maruti Suzuki India Ltd") == "Maruti Suzuki"

def test_dataset():
    r = list(csv.DictReader(open("knowledge/research/data/recalls_siam.csv", encoding="utf-8")))
    assert len(r) >= 500
    assert all(x["recall_date"][:4].isdigit() and x["source_url"] and x["accessed"] for x in r)
    assert {x["segment"] for x in r} == {"pv", "2w"}
