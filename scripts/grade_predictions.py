"""Grade the predictions log against the sales series. Append-only.

Files (all in knowledge/):
  predictions.csv          the calls, one per row. Row n is ledger id AP-000n. Rows are appended, never edited
                           or reordered; once a row is settled its hash goes into predictions.lock.
  prediction_meta.csv      per call: subject (car, maker or segment) and direction (bull / bear / neutral), for the export.
  prediction_checks.csv    machine-checkable tests for some calls (pred_id, metric, args, op, target, month).
  predictions_grades.csv   grades, appended by this script (auto) or by hand (with a source). Never edited.
  predictions.lock         sha256 of every settled predictions.csv row; tests fail if a locked row changes.
  creator_grades.csv       export in the shared creator-grades format used by the owner's Asset-Classes and
                           Time-Cycles repositories (ledger_id, channel, item, date, stance, horizon_months, due,
                           status, excess_pct, benchmark, correct), rebuilt from the three files above.

Metrics a check can use (data in knowledge/research/data/):
  fada_units     args = category            units in fada_monthly.csv for `month`
  fada_yoy       args = category            % change on the same month a year earlier, from the month's own release
  oem_share      args = category|OEM name   share of category units, fada_oem_monthly.csv
  oem_rank       args = category|OEM name   rank by units among OEMs (Others excluded)
  rural_share    args = category            fada_rural_share.csv
  model_rank     args = segment|model       rank within the segment, model_sales_monthly.csv
  model_units    args = segment|model       units, model_sales_monthly.csv
  model_ratio    args = segment|model A|model B   units of A / units of B

Run: python3 scripts/grade_predictions.py        (BUILD_DATE=YYYY-MM-DD to grade as of another day)
"""
import csv, datetime, hashlib, os, pathlib, re

K = pathlib.Path("knowledge")
D = K / "research" / "data"
TODAY = datetime.date.fromisoformat(os.environ.get("BUILD_DATE", datetime.date.today().isoformat()))
GRADE_FIELDS = ["pred_id", "graded_on", "method", "outcome", "value", "rule", "source", "note"]
CH_NAME = {"motoroctane": "MotorOctane", "biturbomedia": "Biturbo Media", "autocarindia1": "Autocar India"}


def rd(p):
    return list(csv.DictReader(open(p, encoding="utf-8"))) if pathlib.Path(p).exists() else []


def pred_id(i):
    return f"AP-{i + 1:04d}"


def row_hash(row, fields):
    return hashlib.sha256("\x1f".join(row[f] for f in fields).encode("utf-8")).hexdigest()


def load_predictions():
    with open(K / "predictions.csv", encoding="utf-8") as f:
        r = csv.DictReader(f)
        rows = list(r)
        return rows, r.fieldnames


def month_end(m):
    y, mo = int(m[:4]), int(m[5:7])
    nxt = datetime.date(y + (mo == 12), mo % 12 + 1, 1)
    return nxt - datetime.timedelta(days=1)


# ---------------- metrics ----------------
class Data:
    def __init__(self):
        self.monthly = {(r["month"], r["category"]): r for r in rd(D / "fada_monthly.csv")}
        self.obs = rd(D / "fada_observations.csv")
        self.oem = rd(D / "fada_oem_monthly.csv")
        self.share = {(r["period"], r["category"]): r for r in rd(D / "fada_rural_share.csv")}
        self.models = rd(D / "model_sales_monthly.csv")

    def value(self, metric, args, month):
        """(value, source_url) or (None, reason)."""
        a = args.split("|")
        if metric == "fada_units":
            r = self.monthly.get((month, a[0]))
            return (int(r["units"]), r["source_url"]) if r else (None, f"no FADA figure for {a[0]} in {month}")
        if metric == "fada_yoy":
            y0 = f"{int(month[:4]) - 1}{month[4:]}"
            own = {o["month"]: int(o["units"]) for o in self.obs if o["release_month"] == month and o["category"] == a[0]}
            if month in own and y0 in own:
                r = self.monthly[(month, a[0])]
                return (round((own[month] / own[y0] - 1) * 100, 2), r["source_url"])
            return (None, f"FADA release for {month} not parsed yet")
        if metric in ("oem_share", "oem_rank"):
            rows = [r for r in self.oem if r["month"] == month and r["category"] == a[0]]
            if not rows: return (None, f"no FADA OEM table for {a[0]} in {month}")
            makers = sorted([r for r in rows if not r["oem"].lower().startswith(("others", "total")) and r.get("level") != "member"], key=lambda r: -int(r["units"]))
            tot = next((int(r["units"]) for r in rows if r["oem"].lower() == "total"), sum(int(r["units"]) for r in rows if r["oem"].lower() != "total" and r.get("level") != "member"))
            hit = [r for r in makers if a[1].lower() in r["oem"].lower()]
            if not hit: return (None, f"{a[1]} not in FADA's {a[0]} table for {month}")
            if metric == "oem_rank": return (makers.index(hit[0]) + 1, hit[0]["source_url"])
            return (round(int(hit[0]["units"]) / tot * 100, 2), hit[0]["source_url"])
        if metric == "rural_share":
            r = self.share.get((month, a[0]))
            return (float(r["rural_pct"]), r["source_url"]) if r else (None, f"no rural share for {a[0]} in {month}")
        if metric in ("model_rank", "model_units", "model_ratio"):
            rows = [r for r in self.models if r["month"] == month and r["segment"] == a[0]]
            if not rows: return (None, f"no model-level sales for {a[0]} in {month} (add them to model_sales_monthly.csv)")
            find = lambda name: next((r for r in rows if r["model"].lower().startswith(name.lower())), None)
            r1 = find(a[1])
            if not r1: return (None, f"{a[1]} not in the {month} table")
            if metric == "model_units": return (int(r1["units"]), r1["source_url"])
            if metric == "model_rank":
                return (sorted(rows, key=lambda r: -int(r["units"])).index(r1) + 1, r1["source_url"])
            r2 = find(a[2])
            if not r2: return (None, f"{a[2]} not in the {month} table")
            return (round(int(r1["units"]) / int(r2["units"]), 3), r1["source_url"])
        raise ValueError("unknown metric " + metric)


OPS = {"<=": lambda v, t: v <= t, ">=": lambda v, t: v >= t, "<": lambda v, t: v < t, ">": lambda v, t: v > t, "==": lambda v, t: v == t}


def run(write=True):
    preds, fields = load_predictions()
    checks = rd(K / "prediction_checks.csv")
    grades = rd(K / "predictions_grades.csv")
    graded = {(g["pred_id"], g["method"]) for g in grades}
    data = Data()
    new, waiting, manual = [], [], []
    ids = {pred_id(i): p for i, p in enumerate(preds)}
    # 1. hand grades already in predictions.csv are carried into the grades file once
    for pid, p in ids.items():
        if p["status"] in ("hit", "miss", "unclear", "partial") and (pid, "hand") not in graded:
            new.append({"pred_id": pid, "graded_on": p.get("checked", "") or TODAY.isoformat(), "method": "hand",
                        "outcome": p["status"], "value": "", "rule": "settled by hand in predictions.csv",
                        "source": p.get("result_source", ""), "note": p.get("result", "")})
    # 2. machine checks, for calls whose check month has ended
    for c in checks:
        pid = c["pred_id"]
        if pid not in ids: raise SystemExit(f"prediction_checks.csv names {pid}, which is not in predictions.csv")
        method = f"auto:{c['metric']}:{c['month']}"
        if (pid, method) in graded: continue
        if month_end(c["month"]) >= TODAY:
            waiting.append((pid, c["month"], "check month not over")); continue
        v, src = data.value(c["metric"], c["args"], c["month"])
        if v is None:
            waiting.append((pid, c["month"], src)); continue
        ok = OPS[c["op"]](v, float(c["target"]))
        new.append({"pred_id": pid, "graded_on": TODAY.isoformat(), "method": method, "outcome": "hit" if ok else "miss",
                    "value": v, "rule": f"{c['metric']}({c['args']}) {c['op']} {c['target']} in {c['month']}",
                    "source": src, "note": c.get("note", "")})
    # 3. due calls with neither a check nor a grade need a person
    have = {g["pred_id"] for g in grades} | {g["pred_id"] for g in new}
    for pid, p in ids.items():
        if pid in have or any(c["pred_id"] == pid for c in checks): continue
        if p["check_by"] and p["check_by"] <= TODAY.isoformat(): manual.append((pid, p["claim"][:70]))
    if write and new:
        exists = (K / "predictions_grades.csv").exists()
        with open(K / "predictions_grades.csv", "a", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=GRADE_FIELDS)
            if not exists: w.writeheader()
            w.writerows(new)
    if write: lock(preds, fields)
    if write: export(preds, checks, rd(K / "predictions_grades.csv"))
    return new, waiting, manual


def lock(preds, fields):
    """Append the hash of every settled row that is not yet locked."""
    path = K / "predictions.lock"
    have = {l.split()[0] for l in path.read_text().splitlines() if l.strip()} if path.exists() else set()
    with open(path, "a") as f:
        for i, p in enumerate(preds):
            if p["status"] != "open" and pred_id(i) not in have:
                f.write(f"{pred_id(i)} {row_hash(p, fields)}\n")


def horizon_months(p):
    try:
        d0 = datetime.date.fromisoformat(p["date"] + "-01") if len(p["date"]) == 7 else datetime.date.fromisoformat(p["date"])
        d1 = datetime.date.fromisoformat(p["check_by"])
        return max(1, round((d1 - d0).days / 30.44))
    except ValueError:
        return ""


STANCE = {"bull": 1, "bear": -1, "neutral": 0}


def export(preds, checks, grades):
    """creator_grades.csv in the shared format. One row per call; the latest grade wins (auto over hand if both)."""
    rows, meta = [], {m["pred_id"]: m for m in rd(K / "prediction_meta.csv")}
    for i, p in enumerate(preds):
        pid = pred_id(i)
        p = {**p, **{k: v for k, v in meta.get(pid, {}).items() if k != "pred_id"}}
        gs = [g for g in grades if g["pred_id"] == pid]
        g = sorted(gs, key=lambda g: (g["method"] != "hand", g["graded_on"]))[-1] if gs else None
        if g and g["outcome"] in ("hit", "miss"):
            status, correct = "graded", "1" if g["outcome"] == "hit" else "0"
        elif g:
            status, correct = f"not graded: {g['outcome']}", ""
        else:
            status, correct = ("pending" if not p["check_by"] or p["check_by"] > TODAY.isoformat() else "not graded: due, awaiting data"), ""
        ck = next((c for c in checks if c["pred_id"] == pid), None)
        rows.append({"ledger_id": f"automobiles:{pid}", "channel": CH_NAME.get(p["channel"].lower(), p["channel"]),
                     "item": p.get("subject", "") or subject(p["claim"]), "date": p["date"],
                     "stance": STANCE.get(p.get("direction", ""), ""), "horizon_months": horizon_months(p),
                     "due": p["check_by"][:7], "status": status, "excess_pct": "",
                     "benchmark": (ck["metric"] + " (" + ck["args"] + ")") if ck else "event or figure named in the claim, checked by hand",
                     "correct": correct})
    with open(K / "creator_grades.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)


def subject(claim):
    m = re.match(r"((?:\d{4} )?(?:Maruti|Hyundai|Tata|Kia|Mahindra|Toyota|Honda|Renault|Skoda|MG|VW|Volkswagen|Nissan|BYD)?\s?[A-Z][\w-]+(?: [A-Z0-9][\w-]+)?)", claim)
    return m.group(1).strip() if m else claim[:30]


if __name__ == "__main__":
    new, waiting, manual = run()
    print(f"{len(new)} new grades appended (as of {TODAY})")
    for g in new: print("  ", g["pred_id"], g["method"], g["outcome"], g["value"])
    print(f"{len(waiting)} checks waiting:"); [print("  ", *w) for w in waiting]
    print(f"{len(manual)} due calls need a person:"); [print("  ", *m) for m in manual]
