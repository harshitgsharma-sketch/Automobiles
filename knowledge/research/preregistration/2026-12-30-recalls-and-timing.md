# Pre-registration: recalls vs reviewers (3c, 3d) and four timing beliefs

Written and committed 2026-12-30. The SIAM recall page has been downloaded but not yet parsed, and no test below has been run. The code that computes these results is committed after this file, and anything that differs from this plan is reported as a deviation in `findings.md`.

Shared method:
- p-values come from permutation tests (50,000 shuffles, seed 20261230). Confidence intervals come from a bootstrap (10,000 resamples, percentile 95%).
- Holm correction is applied within each family below, at α = 0.05.
- Each test ends **supported**, **rejected**, or **untestable** (with the reason).

---

## Family R: recalls (Holm across R1, R2, R3)

**Data.**
- The SIAM voluntary recall portal (https://www.siam.in/siam-voluntary-recall), saved as `knowledge/research/data/recalls_siam.csv`. Passenger-car makers only; two-wheeler makers are dropped. Window: recall date 2019-01-01 to 2026-12-30.
- FADA passenger-vehicle retail by maker, 2019-01 to 2026-11, from `fada_oem_monthly.csv` (PV, level = maker; group subtotals are not counted twice).
- J.D. Power India CSI, from `jdpower_india_csi.csv`.
- Reviewer sentiment: the hand coding in `build_research.py` (`SENT`, −1 to +2), as it stands at the end of this PR's channel work. That coding is done from video transcripts, without looking at recall matches.

**Matching.** A recall counts for a model on the ladder when the recall's *Model* field names that model, by a hand-written alias table committed with the parser (for example "Vitara Brezza" → brezza). Recalls that name only a platform or "various models" count at brand level only.

**Measures.**
- Brand recall rate = vehicles recalled (sum of "Total no. of target Recall Vehicles") ÷ PV retail units, 2019–2026, per 1,000 sold. Recall campaigns per 100,000 sold is reported alongside it.
- Model recall flag = at least one recall 2019–2026 that names the model (0/1). Models launched after 2024-06 are excluded from the model test, because they have had less than 2.5 years in which to be recalled.

| # | Hypothesis | Test | Pass rule |
|---|---|---|---|
| R1 (3d, part 1) | Recalls cluster by brand: brand recall rates differ by more than sales volume explains. | Campaign counts per brand against counts expected from retail share. Chi-square statistic; p from simulating campaigns allocated in proportion to retail volume (multinomial, 50,000 draws). Brands with ≥ 1% PV share, 2019–2026. | **Supported** if the Holm-adjusted p < 0.05. |
| R2 (3c as framed in the brief: "does reviewer praise predict reliability?") | Models reviewers praise more (higher mean sentiment across channels) are less often recalled. | Model level, n = models with ≥ 1 verdict that were on sale before 2024-06. Statistic: difference in mean sentiment (never recalled − recalled), one-sided (> 0), permutation p. Bootstrap CI on the difference. | **Supported** if the Holm-adjusted p < 0.05. If not, 3c's "praise predicts reliability" is **rejected**, which reads as support for 3d part 2 ("recalls are not reflected in verdicts"). |
| R3 ("does Biturbo's service focus hold up?") | Biturbo's service ranking (Toyota > Honda > Hyundai ≈ Maruti > Renault ≈ Skoda > Tata; ties share a rank) predicts brand recall rate: lower-ranked brands have more vehicles recalled per 1,000 sold. | Spearman ρ between Biturbo rank and brand recall rate, one-sided (ρ > 0, worse rank → more recalls), over the 7 ranked brands. Exact permutation (5,040 orderings). | **Supported** if the Holm-adjusted p < 0.05. With n = 7 this test has little power, and that is said with the result. |

Also reported, not in the family:
- Biturbo's ranking against the latest J.D. Power India CSI ranks (descriptive; that is already 3b).
- Recall descriptions coded by area (airbag/restraint, brakes, fuel/engine, electrical/software, steering/suspension, other), by keyword rules committed with the parser.
- The original 3c (owner complaints in areas reviewers skip) needs owner-complaint data this PR does not collect. That part stays **untestable**.

---

## Family T: timing beliefs (Holm across T1, T2, T3; T4 is a decision rule, outside the family)

| # | Belief | Data | Test | Pass rule |
|---|---|---|---|---|
| T1 | "Buy in December": December offers are bigger than other months' offers. | Monthly offer round-ups from the same outlet as `discounts_dec2026.csv` (published monthly discount reports), for at least three non-December months of 2026. Models listed in both December and a comparison month. | Paired difference in maximum benefit as % of starting price (December − mean of the other months), one-sided (> 0), sign-flip permutation. | **Supported** if the Holm-adjusted p < 0.05. **Untestable** if fewer than 8 models can be paired, or the monthly reports can't be reached. |
| T2 | "Prices go up in January". | Text of FADA's monthly retail press releases 2019–2026 (already cached by `fada_fetch.py`). A release "reports a price increase" when its commentary has price-increase wording (`price (hike|increase|rise)`, `increase(d)? prices`, `hike in prices`). The month counted is the month the increase is said to take effect; where none is stated, the release month. | Share of price-increase mentions that fall in January, against 1/12. One-sided exact binomial. | **Supported** if the Holm-adjusted p < 0.05 and January is the most common month. |
| T3 | "Wait for the facelift": an outgoing model is discounted more heavily before its replacement arrives. | `discounts_dec2026.csv`, with each model flagged (before looking at its discount) as *replacement due* if a facelift or new generation was officially announced or launched for 2026-12 to 2027-06, or the offer note says older-spec stock. Flags are committed in a separate column with a source. | Difference in median benefit % (flagged − others), one-sided (> 0), permutation p. | **Supported** if the Holm-adjusted p < 0.05. **Untestable** if fewer than 4 flagged models. |
| T4 | "A December purchase loses resale because it registers a year older." | Depreciation curve from the Autocar India × Spinny study (`resale_study_2026.csv`); December benefits from `discounts_dec2026.csv`. | Decision rule, no p-value. Penalty = one year of extra depreciation at the typical resale age (the 3→5-year slope, % of the original price per year), shown as both a worst case (the buyer values the car a full year older) and a half-year case. Compare it with the median December benefit in the same segments. | **Supported** (the belief holds) if the worst-case penalty exceeds the median December benefit. **Rejected** if even the worst case is smaller. **Mixed** if only the half-year case is smaller. |

T1 and T3 use an offer's *maximum* benefit, which includes exchange and scrappage bonuses that not every buyer gets. That limit applies to both arms equally and is reported.
