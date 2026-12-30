# Monthly refresh routine

Run this in the second week of every month, after FADA publishes the previous month's retail data (usually between the 3rd and the 8th). It takes about an hour. CI checks the result on the pull request.

## 1. Sales series (FADA)

```bash
python3 -m pip install pdfplumber          # once; only the refresh needs it, CI does not
python3 scripts/sales/fada_fetch.py        # downloads new press-release PDFs into cache/fada/ (not committed)
python3 scripts/sales/fada_parse.py        # rewrites knowledge/research/data/fada_*.csv
```

Check the printout. It should report one more release than last month and **0 chart panels not identified** for the new release. If a new release fails to parse, FADA has changed its layout: fix the parser and add the new layout's lines to `tests/fixtures/`.

## 2. Prices (`knowledge/research/data/prices.csv`)

`python3 scripts/build_data.py` prints the prices older than 60 days; the site marks them ⏱.

For each flagged row:

1. Open the maker's own price page first, then a launch report if the price changed.
2. Update `from_lakh`, `as_of` (the date you checked) and `source_url`. Use `quality=estimate` only if no current price can be found, and say so in `source_note`.
3. Add the old and new price to `knowledge/research/data/price_changes.csv` (append only).

### January price rises

Most makers raise prices from 1 January, and several announce it in December. In its November 2026 release, FADA wrote that manufacturers had "announced fresh price increases from January" ([FADA, 7 Dec 2026](https://fada.in/press-release-list.php)). So:

- **First week of January:** recheck every price, not just the flagged ones. Log every change in `price_changes.csv` with the announced date.
- **Mid-January:** check that no model still shows a December offer price as its starting price.
- The when-to-buy test (hypothesis 6b-T2, "prices go up in January") reads `price_changes.csv`, so log both the announcement and the effective date.

## 3. Predictions

```bash
python3 scripts/grade_predictions.py       # grades due rows against the sales series; appends, never edits
```

Read the printout. Rows it cannot grade automatically are listed as "needs a person": settle them by appending a grading row in `knowledge/predictions_grades.csv` with a source.

## 4. Build and check

```bash
python3 scripts/build_data.py && python3 scripts/build_stories.py && python3 scripts/build_research.py
python3 -m pytest -q
```

Open a pull request; CI runs the same commands.

## Monthly market pulse (after the FADA refresh)

1. Refresh FADA (`scripts/sales/fada_fetch.py`, then `fada_parse.py`) and run the grader (`scripts/grade_predictions.py`).
2. Run `python3 scripts/build_pulse.py`. It rewrites `data/pulse.json` (English and Hindi notes for the last three FADA months) and `pulse.xml` (RSS).
3. Run `python3 scripts/research/monsoon_rural.py` once a year, after October's FADA release. That completes the previous food year and updates `knowledge/research/results/rural_demand_food_year.csv`, the series CURIOSITY-LAB's M3 link reads.
4. Share cards are drawn in the browser (Pulse tab → "Image for chats" / "Image for WhatsApp status"), so no image files are committed.
