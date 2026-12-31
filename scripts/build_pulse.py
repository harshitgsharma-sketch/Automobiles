"""Monthly market pulse: one short note per FADA month, built only from this repo's own data.

  winners and losers  - passenger-vehicle makers' retail share, this month vs the same month last year (fada_oem_monthly.csv)
  the market          - retail growth by category, year on year (fada_monthly.csv)
  predictions settled - grades appended to knowledge/predictions_grades.csv in the month after the data month
  prices              - FADA's price-rise mentions in the month's release, and how many ladder prices are older than 60 days

Writes data/pulse.json (English and Hindi text for the site and the share cards) and pulse.xml (RSS 2.0).
Run after build_data.py and the FADA refresh. Stdlib only; deterministic.
"""
import csv, datetime as dt, json, pathlib
from xml.sax.saxutils import escape

R = pathlib.Path("knowledge/research/data")
SITE = "https://harshitgsharma-sketch.github.io/Automobiles/"
N_NOTES = 3
STALE_DAYS = 60
MON = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
MON_HI = ["जनवरी", "फ़रवरी", "मार्च", "अप्रैल", "मई", "जून", "जुलाई", "अगस्त", "सितंबर", "अक्टूबर", "नवंबर", "दिसंबर"]
CAT = {"PV": ("cars and SUVs", "कारें और SUV"), "2W": ("two-wheelers", "दोपहिया"), "TRAC": ("tractors", "ट्रैक्टर")}
SHORT = {"MARUTI SUZUKI INDIA LTD": "Maruti Suzuki", "MAHINDRA & MAHINDRA LIMITED": "Mahindra", "TATA MOTORS LTD": "Tata",
         "HYUNDAI MOTOR INDIA LTD": "Hyundai", "TOYOTA KIRLOSKAR MOTOR PVT LTD": "Toyota", "KIA INDIA PRIVATE LIMITED": "Kia",
         "JSW MG MOTOR INDIA PVT LTD": "JSW MG", "HONDA CARS INDIA LTD": "Honda", "SKODA AUTO VOLKSWAGEN INDIA PVT LTD": "Skoda-VW",
         "RENAULT INDIA PVT LTD": "Renault", "NISSAN MOTOR INDIA PVT LTD": "Nissan", "BMW INDIA PVT LTD": "BMW",
         "MERCEDES -BENZ INDIA PVT LTD": "Mercedes-Benz", "BYD INDIA PRIVATE LIMITED": "BYD", "VINFAST AUTO INDIA PVT LTD": "VinFast",
         "FORCE MOTORS LIMITED": "Force", "JAGUAR LAND ROVER INDIA LIMITED": "JLR"}


def rows(path):
    return list(csv.DictReader(open(path, encoding="utf-8")))


monthly = {(r["category"], r["month"]): float(r["units"]) for r in rows(R / "fada_monthly.csv")}
oem = rows(R / "fada_oem_monthly.csv")
grades = rows("knowledge/predictions_grades.csv")
preds = {f"AP-{i:04d}": p for i, p in enumerate(rows("knowledge/predictions.csv"), 1)}
mentions = rows(R / "fada_price_mentions.csv")
prices = rows(R / "prices.csv")
releases = {r["release_month"]: r["url"] for r in rows(R / "fada_releases.csv")}


def prev_year(m):
    return f"{int(m[:4]) - 1}{m[4:]}"


def next_month(m):
    y, mo = int(m[:4]), int(m[5:7])
    return f"{y + (mo == 12)}-{(mo % 12) + 1:02d}"


def shares(month):
    t = [r for r in oem if r["category"] == "PV" and r["month"] == month and r["level"] == "" and r["release_month"] == month]
    tot = next((float(r["units"]) for r in t if r["oem"] == "Total"), None)
    if not tot: return {}
    return {SHORT.get(r["oem"], r["oem"].title()): float(r["units"]) / tot * 100 for r in t if r["oem"] not in ("Total", "Others")}


def note(m):
    y, mo = int(m[:4]), int(m[5:7])
    en_m, hi_m = f"{MON[mo - 1]} {y}", f"{MON_HI[mo - 1]} {y}"
    market = []
    for c in ("PV", "2W", "TRAC"):
        a, b = monthly.get((c, m)), monthly.get((c, prev_year(m)))
        if a and b: market.append({"cat": c, "units": int(a), "yoy_pct": round((a / b - 1) * 100, 1)})
    s_now, s_then = shares(m), shares(prev_year(m))
    moves = sorted(((k, round(s_now[k] - s_then[k], 2), round(s_now[k], 1)) for k in s_now if k in s_then), key=lambda x: -x[1])
    winners = [{"maker": k, "share": s, "change_pts": d} for k, d, s in moves[:3] if d > 0]
    losers = [{"maker": k, "share": s, "change_pts": d} for k, d, s in moves[::-1][:3] if d < 0]
    pub = next_month(m)
    settled = []
    for g in grades:
        if g["graded_on"][:7] == pub:
            p = preds.get(g["pred_id"], {})
            settled.append({"id": g["pred_id"], "channel": p.get("channel", ""), "claim": p.get("claim", "")[:140], "outcome": g["outcome"], "method": g["method"]})
    rises = [x for x in mentions if x["release_month"] == m]
    cutoff = dt.date(int(pub[:4]), int(pub[5:7]), 1) + dt.timedelta(days=27)
    stale = sum(1 for p in prices if (cutoff - dt.date.fromisoformat(p["as_of"])).days > STALE_DAYS)
    src = releases.get(m, "")

    # ---- English ----
    mk = "; ".join(f"{CAT[x['cat']][0]} {x['yoy_pct']:+.1f}%" for x in market)
    en = [f"Retail sales in {en_m}, against {MON[mo - 1]} {y - 1}: {mk}."]
    if winners: en.append("Share gained (cars and SUVs): " + ", ".join(f"{w['maker']} {w['change_pts']:+.1f} pts to {w['share']}%" for w in winners) + ".")
    if losers: en.append("Share lost: " + ", ".join(f"{w['maker']} {w['change_pts']:+.1f} pts to {w['share']}%" for w in losers) + ".")
    if not moves: en.append("Maker-by-maker figures are not in this month's release.")
    if mo in (10, 11): en.append("October and November swings mostly reflect when Diwali falls (20 Oct in 2025, 8 Nov in 2026).")
    en.append(f"Predictions settled: {len(settled)}" + (" (" + ", ".join(f"{s['id']} {s['outcome']}" for s in settled[:6]) + ")" if settled else "") + ".")
    en.append(f"Price rises mentioned in FADA's release: {len(rises)}. Ladder prices older than {STALE_DAYS} days: {stale} of {len(prices)}.")
    # ---- Hindi (brand names stay in Latin script) ----
    out_hi = {"hit": "सही", "miss": "ग़लत", "partial": "आंशिक", "open": "खुला", "unclear": "अस्पष्ट"}
    mk_hi = "; ".join(f"{CAT[x['cat']][1]} {x['yoy_pct']:+.1f}%" for x in market)
    hi = [f"{hi_m} में खुदरा बिक्री, {MON_HI[mo - 1]} {y - 1} की तुलना में: {mk_hi}।"]
    if winners: hi.append("हिस्सेदारी बढ़ी (कारें और SUV): " + ", ".join(f"{w['maker']} {w['change_pts']:+.1f} अंक, अब {w['share']}%" for w in winners) + "।")
    if losers: hi.append("हिस्सेदारी घटी: " + ", ".join(f"{w['maker']} {w['change_pts']:+.1f} अंक, अब {w['share']}%" for w in losers) + "।")
    if not moves: hi.append("इस महीने की रिलीज़ में कंपनीवार आंकड़े नहीं हैं।")
    if mo in (10, 11): hi.append("अक्टूबर-नवंबर का उतार-चढ़ाव ज़्यादातर दिवाली की तारीख़ से आता है (2025 में 20 अक्टूबर, 2026 में 8 नवंबर)।")
    hi.append(f"तय हुईं भविष्यवाणियाँ: {len(settled)}" + (" (" + ", ".join(f"{s['id']} {out_hi.get(s['outcome'], s['outcome'])}" for s in settled[:6]) + ")" if settled else "") + "।")
    hi.append(f"FADA की रिलीज़ में दाम बढ़ने के ज़िक्र: {len(rises)}। {STALE_DAYS} दिन से पुरानी कीमतें: {len(prices)} में से {stale}।")
    return {"month": m, "published": pub, "title_en": f"Market pulse: {en_m}", "title_hi": f"बाज़ार की नब्ज़: {hi_m}",
            "market": market, "winners": winners, "losers": losers, "settled": settled, "price_rises": len(rises),
            "stale_prices": stale, "n_prices": len(prices), "en": en, "hi": hi, "source": src}


months = sorted({m for (c, m) in monthly if c == "PV"})
notes = [note(m) for m in months[-N_NOTES:]][::-1]
pathlib.Path("data/pulse.json").write_text(json.dumps({"notes": notes}, ensure_ascii=False, indent=1))

items = []
for n in notes:
    y, mo = int(n["published"][:4]), int(n["published"][5:7])
    date = dt.datetime(y, mo, 1, 9, 0).strftime("%a, %d %b %Y %H:%M:%S +0530")
    body = escape(" ".join(n["en"]))
    items.append(f"""  <item>
   <title>{escape(n['title_en'])}</title>
   <link>{SITE}#pulse-{n['month']}</link>
   <guid isPermaLink="false">pulse-{n['month']}</guid>
   <pubDate>{date}</pubDate>
   <description>{body}</description>
  </item>""")
pathlib.Path("pulse.xml").write_text(f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0">
 <channel>
  <title>India Car Ladder: monthly market pulse</title>
  <link>{SITE}#pulse</link>
  <description>Winners and losers, settled predictions and price changes, from FADA retail data. One note a month.</description>
  <language>en-in</language>
{chr(10).join(items)}
 </channel>
</rss>
""", encoding="utf-8")
for n in notes: print(n["month"], "|", " ".join(n["en"])[:400])
