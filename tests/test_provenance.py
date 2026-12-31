"""Every dataset has a source and a date; every price and figure row carries its own provenance where the file has one per row."""
import csv, datetime, pathlib, re

DATA = pathlib.Path("knowledge/research/data")
URL = re.compile(r"https?://\S+")
DATE = re.compile(r"\b20\d{2}-\d{2}-\d{2}\b")


def csvs():
    return sorted(DATA.glob("*.csv"))


def test_there_are_datasets():
    assert len(csvs()) >= 15


def test_every_csv_has_a_source_file_with_url_and_date():
    missing = []
    for f in csvs():
        s = f.with_suffix(".source.txt")
        if not s.exists():
            missing.append(f"{f.name}: no {s.name}"); continue
        t = s.read_text()
        if not URL.search(t): missing.append(f"{s.name}: no URL")
        if not re.search(r"^accessed:", t, re.M) or not DATE.search(t): missing.append(f"{s.name}: no 'accessed:' line with a YYYY-MM-DD date")
    assert not missing, "\n".join(missing)


def rows(name):
    return list(csv.DictReader(open(DATA / name, encoding="utf-8")))


def test_every_price_has_a_source_and_a_date():
    bad = []
    for r in rows("prices.csv"):
        try:
            d = datetime.date.fromisoformat(r["as_of"])
            assert d <= datetime.date.today()
        except Exception:
            bad.append(f"{r['model_id']}: bad as_of {r['as_of']!r}")
        if not (r["source_url"].startswith("http") or r["source_note"].strip()): bad.append(f"{r['model_id']}: no source")
        if r["quality"] not in ("listing", "estimate"): bad.append(f"{r['model_id']}: quality {r['quality']!r}")
        if r["quality"] == "estimate" and "estimate" not in r["source_note"]: bad.append(f"{r['model_id']}: estimate not labelled")
        assert float(r["from_lakh"]) > 0
    assert not bad, "\n".join(bad)


ROW_LEVEL = ["fada_monthly.csv", "fada_oem_monthly.csv", "fada_rural_share.csv", "fada_rural_growth.csv", "model_sales_monthly.csv", "price_changes.csv"]


def test_row_level_sources_on_sales_and_price_series():
    bad = []
    for name in ROW_LEVEL:
        for i, r in enumerate(rows(name)):
            if not r.get("source_url", "").startswith("http"): bad.append(f"{name} row {i + 2}: no source_url")
            if not DATE.fullmatch(r.get("accessed", "")): bad.append(f"{name} row {i + 2}: no accessed date")
    assert not bad, "\n".join(bad[:20])


def test_rows_with_a_source_column_fill_it():
    for f in csvs():
        rr = rows(f.name)
        if rr and "source" in rr[0]:
            empty = [i + 2 for i, r in enumerate(rr) if not r["source"].strip()]
            assert not empty, f"{f.name}: empty source on rows {empty}"
