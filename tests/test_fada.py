"""FADA parser: text fixtures from real releases, and checks on the committed series."""
import collections, csv, pathlib
import fada_parse as F

FX = pathlib.Path("tests/fixtures")
DATA = pathlib.Path("knowledge/research/data")


def test_month_labels():
    assert F.month_key("Nov’26") == "2026-11"
    assert F.month_key("DEC'19") == "2019-12"
    assert F.month_key("June'25") == "2025-06"
    assert F.month_key("FY'26") is None
    assert F.header_months("CATEGORY JUN'21 JUN'20 YoY % JUN'19 % Chg, JUN'19") == ["2021-06", "2020-06", "2019-06"]
    assert F.header_months("CATEGORY YTD FY'27 YTD FY’26 Growth %") == []


def test_category_table_nov_2026():
    c = F.parse_category_table((FX / "fada_2026-11_excerpt.txt").read_text(), "2026-11")
    assert c[("2026-11", "2W")] == 3385408 and c[("2025-11", "2W")] == 2644230
    assert c[("2026-11", "PV")] == 473673 and c[("2026-10", "PV")] == 507768
    assert c[("2026-11", "TRAC")] == 78226 and c[("2026-11", "CE")] == 6784
    assert c[("2026-11", "3W")] == 128376  # the parent row, not a sub-type
    assert c[("2026-11", "Total")] == 4172236


def test_category_table_split_header_and_wrapped_subrows():
    c = F.parse_category_table((FX / "fada_2022-09_excerpt.txt").read_text(), "2022-09")
    assert sorted({m for m, _ in c}) == ["2019-09", "2020-09", "2021-09", "2022-09"]
    assert c[("2022-09", "3W")] == 63915  # was 49 (the wrapped '3W personal' row) before the first-row-wins fix
    assert c[("2019-09", "PV")] == 180347


def test_oem_tables_and_wrapped_names():
    rows = F.parse_oem_tables((FX / "fada_2020-09_oem_excerpt.txt").read_text())
    names = {r[2] for r in rows}
    assert "HONDA MOTORCYCLE AND SCOOTER INDIA (P) LTD" in names and "HERO MOTOCORP LTD" in names
    hero = {r[0]: r[3] for r in rows if r[2] == "HERO MOTOCORP LTD"}
    assert all(len(r) == 5 for r in rows)
    assert hero == {"2020-09": 342940, "2019-09": 385851}
    rows = F.parse_oem_tables((FX / "fada_2026-11_excerpt.txt").read_text())
    assert ("2026-11", "2W", "HERO MOTOCORP LTD", 1194438, "") in rows


def test_group_rows_marked():
    rows = [("2026-11", "PV", "MARUTI", 100, ), ("2026-11", "PV", "SKODA AUTO VOLKSWAGEN GROUP", 30), ("2026-11", "PV", "SKODA INDIA", 25),
            ("2026-11", "PV", "AUDI AG", 5), ("2026-11", "PV", "HONDA", 10)]
    lv = [r[4] for r in F.mark_groups(rows)]
    assert lv == ["", "group", "member", "member", ""]


def test_oem_tables_add_up_to_category_totals():
    rows = list(csv.DictReader(open(DATA / "fada_oem_monthly.csv")))
    g = collections.defaultdict(list)
    for r in rows: g[(r["month"], r["category"])].append(r)
    off = []
    for k, v in g.items():
        tot = [int(r["units"]) for r in v if r["oem"].lower() == "total"]
        s = sum(int(r["units"]) for r in v if r["oem"].lower() != "total" and r["level"] != "member")
        if tot and abs(s / tot[0] - 1) > 0.01: off.append((k, s, tot[0]))
    assert len(off) <= len(g) * 0.05, off[:10]


def test_rural_growth_table():
    g = F.parse_rural_growth((FX / "fada_2026-11_excerpt.txt").read_text())
    assert g[("2W", "Rural")] == (65.58, 33.77)
    assert g[("TRAC", "Urban")] == (-4.71, -49.52)
    assert g[("CE", "Rural")] == (-9.76, 13.84)
    assert g[("Total", "Rural")] == (48.5, 26.55)


def test_panel_fit_picks_category_and_orientation():
    units = {("2026-11", "PV"): 473673, ("2026-10", "PV"): 507768, ("2026-11", "2W"): 3385408, ("2026-10", "2W"): 2321419}
    growth = {("PV", "Urban"): (-8.29, 6.77), ("PV", "Rural"): (-4.18, 17.49), ("2W", "Urban"): (23.63, 20.26), ("2W", "Rural"): (65.58, 33.77)}
    pv = {"pairs": {"2026-11": (60.7, 39.3), "2026-10": (61.7, 38.3)}}
    err, cat, upper_rural, margin = F.panel_fits(pv, "2026-11", units, growth)[0]
    assert (cat, upper_rural) == ("PV", False) and err < 0.5 and margin > 0.5


def test_series_adds_up():
    """Each release's categories add up to its own total (within 0.5%), except one FADA misprint we document."""
    known = {("2023-09", "2023-08")}  # FADA's Sep'23 release printed Aug'23 Total as 17,70,181; its Aug'23 release says 18,18,647
    g = collections.defaultdict(dict)
    for o in csv.DictReader(open(DATA / "fada_observations.csv")):
        g[(o["release_month"], o["month"])][o["category"]] = int(o["units"])
    for k, v in g.items():
        if "Total" not in v or k in known: continue
        parts = sum(v.get(c, 0) for c in ("2W", "3W", "PV", "CV", "TRAC", "CE"))
        assert abs(parts / v["Total"] - 1) < 0.005, (k, parts, v["Total"])


def test_monthly_series_coverage():
    rows = list(csv.DictReader(open(DATA / "fada_monthly.csv")))
    for cat in ("2W", "PV", "TRAC", "Total"):
        have = {r["month"] for r in rows if r["category"] == cat}
        want = [f"{y}-{m:02d}" for y in range(2019, 2027) for m in range(1, 13) if f"{y}-{m:02d}" <= "2026-11"]
        missing = [m for m in want if m not in have]
        assert set(missing) <= {"2019-03", "2020-03", "2020-04"}, (cat, missing)
    assert all(int(r["units"]) > 0 for r in rows)


def test_rural_shares_plausible():
    rows = list(csv.DictReader(open(DATA / "fada_rural_share.csv")))
    assert len(rows) > 150
    for r in rows:
        v = float(r["rural_pct"])
        lo, hi = {"TRAC": (70, 90), "PV": (30, 50), "2W": (45, 70)}.get(r["category"], (30, 75))
        assert lo <= v <= hi, r
