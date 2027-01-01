# Automobiles

> **Part 4 of 6 · [Is it actually true?](https://github.com/harshitgsharma-sketch)**, a series that tests popular beliefs with public data. ← [Asset-Classes](https://github.com/harshitgsharma-sketch/Asset-Classes) · [Ayurveda](https://github.com/harshitgsharma-sketch/Ayurveda) →

**In one line:** car reviewers' dated predictions came true 14 times and missed 3 times (3 are still open). But their comparison rankings mostly follow how new a car is, so pick a reviewer whose priorities match yours.

**Like you're 10:** it's a ladder with every car in India on it, cheapest at the bottom, priciest at the top. For each car you can see what YouTube reviewers said, and we check the reviewers like you'd check a weather forecaster: by looking at whether their past forecasts came true.

### What we found (before you buy)

- **Real mileage** is 26% below the brochure figure on average in Autocar's road tests.
- **Depreciation** is 46% of a petrol SUV's five-year cost, more than its fuel. The price you pay matters more than the mileage.
- **CNG beats petrol** over five years from just 400 km a month. Diesel needs about 1,050, EV 1,200 and a strong hybrid 1,800.
- **Crash tests:** 34 of 36 Bharat NCAP results are 5 stars, but testing is voluntary, so ask whether a car was tested at all.
- **Cars got cheaper:** after inflation, a base Maruti Swift costs 61% less than in 2005.

---

**India Car Ladder** - live at https://harshitgsharma-sketch.github.io/Automobiles/

Every car segment in India from ₹3.5 lakh entry hatchbacks to ₹10 crore ultra-luxury, with approximate starting prices and what YouTube reviewers say about each model.

- **Stories** (landing page) - opens with *Before you buy*, eight data-backed rules from the research (real mileage, depreciation, break-even distance, crash-test self-selection, newness bias, badge twins, year-end offers, real prices), each linking to its evidence; then seven narratives on how the market evolved since 2000 and where it may go by the early 2030s, each with a chart, timeline, three scenarios, signals to watch and sources: volume, the SUV takeover, Maruti and the challengers, the fuel shift, safety rules and prices, used vs luxury cars, and inflation-adjusted prices (cars got cheaper in real terms).
- **Ladder** - 15 segments, 112 models on a log-scale price ladder; filter by fuel and budget; click a model for reviewer verdicts with links to the videos, plus the consensus from `knowledge/cars/`, a Compare button and a reality check (Bharat NCAP result or "not tested", badge twin, shared engine, variant spread, measured mileage, December offer).
- **What can I afford** - EMI-based budget calculator (Biturbo Media's 15%-of-income rule) and the models that fit.
- **Cost** - 5-year cost of ownership for petrol, CNG, diesel, strong hybrid and EV by state: depreciation (Autocar-Spinny curve), fuel at real-world mileage, insurance, service and road tax; break-even km a month; every input editable.
- **Match** - set seven priorities to rank cars and see which reviewer's way of judging is closest to yours.
- **Compare** - up to three models side by side: every verdict, whether reviewers agree, consensus, crash test, real mileage, variant spread, offers, badge twin, engine and Match profile.
- **Reviewers** - how MotorOctane, Biturbo Media and Autocar India judge cars and their biases, with a report card for each (coverage, prediction record, clashes, what it rewards) and every agreement and clash, built from the research data.
- **Reality check** - ten hypotheses about the reviews tested against sales, road tests, crash tests, surveys and prices (newness bias, agreement, real mileage, NCAP self-selection, badge twins, discounts, variant spread, J.D. Power, resale).
- **Predictions** - dated, checkable claims from the videos, settled hit / miss / open with sources.

## Layout

| Path | What |
|---|---|
| `index.html`, `app.js`, `research.js` | The static dashboard (GitHub Pages from `main`); `research.js` holds Cost, Match, Reality check and Predictions; `insights.js` holds the landing rules, Compare and the reviewer report cards |
| `scripts/build_stories.py` | Source of truth for the seven stories; writes `data/stories.json` |
| `scripts/build_data.py` | Source of truth for segments, models, prices and verdicts; writes `data/cars.json` |
| `scripts/build_research.py` | Runs the hypothesis tests and cost / match models from `knowledge/research/data/`; writes `data/research.json` |
| `knowledge/` | Channel notes, per-model consensus files, `predictions.csv`, and `research/` (hypotheses, findings, sourced CSVs) |
| `.claude/skills/youtube-channel-insights/` | The skill that studies a YouTube channel and fills `knowledge/` |

## Updating

```bash
python3 scripts/build_data.py
python3 scripts/build_stories.py
python3 scripts/build_research.py
```

To study another channel, give Claude its @handle; then add the new verdicts to `scripts/build_data.py` and code their sentiment in `SENT` in `scripts/build_research.py` (the build stops if one is missing). Settle predictions in `knowledge/predictions.csv` as their dates pass.

Cost, Match and Compare keep their settings in the address bar (for example `#compare?c=creta,seltos`), so a view can be shared as a link; `#reality-ncap` and similar open a Reality check section directly.

Prices are indicative (sources disagree; `≈` marks estimates). Not financial advice.
