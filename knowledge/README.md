# Automobiles knowledge base

What car YouTube reviewers say, collected with the `youtube-channel-insights` skill (`.claude/skills/youtube-channel-insights/`).

- `channels/` - one file per channel: how it judges cars, recurring likes and dislikes, bias check, videos read.
- `cars/` - one file per model: every reviewer's verdict, then a consensus paragraph. `scripts/build_data.py` copies each consensus into the dashboard's model drawer and Compare view (add a file's mapping to `KFILE` there).
- `predictions.csv` - dated, checkable predictions (launches, prices, sales), including implicit calls, with boldness and a hit/miss/open result and source.
- `research/` - `hypotheses.md` (the research plan: falsifiable hypotheses for each analysis), `findings.md` (results, verdicts and caveats) and `data/` (each CSV with a `.source.txt` naming where it came from). `scripts/build_research.py` reads these.

Rule of thumb: one reviewer's verdict is an opinion; agreement across independent reviewers, and long-term ownership evidence, count for more.

## Channels studied

| Channel | Studied | Videos listed / read | Takeaway |
|---|---|---|---|
| [MotorOctane](channels/motoroctane.md) | 2026-12-06 | ~4.3K / 9 | Checklist MAHA comparisons; practicality and value first; pushes paid consultancy |
| [Biturbo Media](channels/biturbomedia.md) | 2026-12-06 | ~300 / 5 | Reliability and service first; wary of GDI turbos and Tata service |
| [Autocar India](channels/autocarindia1.md) | 2026-12-06 | ~6.6K / 8 | Magazine road tests and long termers; refinement and dynamics weigh more |
| [EV Gyan](channels/evgyann.md) | 2026-12-30 | ~1K / 8 | Hindi, EV-only; enthusiastic drive reviews, the negatives come from owner interviews |
| [Gagan Choudhary](channels/gaganchoudhary.md) | 2026-12-30 | ~3K / 16 | Hindi drive impressions from MPVs to luxury; value at the asking price, Toyota/Maruti reliability up, Tata down |

## Cross-channel view (mid-size and compact SUVs, Dec 2026)

- **Agreement:** the Kia Seltos is the safe all-rounder (best value on MotorOctane, Biturbo's pick for most people, Autocar says it builds on a winning formula). The Victoris is dependable but underpowered.
- **The Tata Sierra splits on ownership, not product:** MotorOctane and Autocar put it at or near the top; Biturbo agrees on the product but discounts Tata service and the NA engine.
- **Showroom checklist vs 10-year view:** Toyota Hyryder comes last on MotorOctane's feature/score test and first on Biturbo's dependability list. Which channel to trust depends on what you value.
- **Compact SUVs:** no consensus: Nexon (value, MotorOctane), Venue (all-round, Autocar), Brezza (dependability, Biturbo), Kylaq (fun, Autocar).

Per-model files: [cars/](cars/). Open predictions: [predictions.csv](predictions.csv).
