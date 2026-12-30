import datetime, json, os, subprocess, sys


def test_stale_flag_uses_60_days(tmp_path):
    import importlib.util
    os.environ["BUILD_DATE"] = "2027-02-20"  # 68 days after the 2026-12-14 prices
    try:
        out = subprocess.run([sys.executable, "scripts/build_data.py"], capture_output=True, text=True, env={**os.environ}, check=True).stdout
        d = json.load(open("data/cars.json"))
        assert all(m["price_stale"] for m in d["models"] if m["price_as_of"] == "2026-12-14")
        assert "prices older than 60 days: 112" in out
        os.environ["BUILD_DATE"] = "2027-02-12"  # 60 days: not stale yet
        subprocess.run([sys.executable, "scripts/build_data.py"], capture_output=True, env={**os.environ}, check=True)
        d = json.load(open("data/cars.json"))
        assert not any(m["price_stale"] for m in d["models"])
        assert {m["price_age_days"] for m in d["models"]} == {60}
    finally:
        os.environ.pop("BUILD_DATE", None)
        subprocess.run([sys.executable, "scripts/build_data.py"], capture_output=True, check=True)


def test_every_model_has_a_price_row():
    d = json.load(open("data/cars.json"))
    assert len(d["models"]) == 112
    for m in d["models"]:
        assert m["from"] > 0 and m["price_as_of"] and "price_stale" in m
