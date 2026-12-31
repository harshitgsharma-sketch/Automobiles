# Pre-registration: EV reality check (6b and the five-year cost)

Written and committed 2026-12-30, before any EV resale, charging-cost or policy data was collected for this PR. The code that computes the results is committed after this file, and anything that differs from this plan is reported as a deviation in `findings.md`.

## E1 (6b): EVs lose value faster than equivalent petrol cars

**Data, published sources only.** Resale or valuation figures for EVs and their closest petrol equivalents must come from published used-car reports, valuation studies or platform reports: a named outlet or platform, with a date and a URL. Listing scrapes and our own estimates are not allowed. Each figure goes into `knowledge/research/data/ev_resale_published.csv` with its source.

**Pairs.** An EV and the petrol model on the same body, or the nearest same-maker, same-segment petrol model, at the same age in years, from the same source:
- Nexon EV / Nexon
- Tiago EV / Tiago
- Punch EV / Punch
- ZS EV / Astor
- Kona Electric / Creta
- Comet / no pair
- XUV400 / XUV 3XO

When a source gives a segment-level figure ("EVs" versus "petrol" at an age), it counts as one pair.

**Statistic.** Gap = (% of original price retained by the petrol car) − (% retained by the EV), same age, same source.

| Case | Test | Supported if | Rejected if |
|---|---|---|---|
| n ≥ 5 pairs | One-sided sign-flip permutation (exact) on the mean gap. Bootstrap 95% CI. | p < 0.05 and mean gap > 0 | p ≥ 0.05 |
| 2 ≤ n < 5 pairs | Descriptive only | every pair has gap > 0 and the mean gap is ≥ 5 points | the mean gap is ≤ 0 |
| n < 2 | — | — | — |

If none of these rules applies, the result is **mixed** (n ≥ 2) or **untestable** (n < 2).

This is a single hypothesis in its own family, so no correction applies.

## E2: five-year cost of an EV against a strong hybrid and CNG (decision rule, no p-value)

- **Model:** the existing `tco()` in `build_research.py`.
- **EV depreciation:** use the E1 result (mean gap) as the EV's extra five-year depreciation. If E1 is untestable, keep the current 10-point assumption and say so.
- **EV energy cost:** a blend of home and public charging. Home tariff = a published residential tariff (Delhi DERC and Rajasthan JVVNL, ₹/kWh at the relevant slab). Public DC tariff = published operator prices (Tata Power EZ Charge, Statiq, Jio-bp pulse or ChargeZone), median. Blends: 80/20 home/public as the main case, and 50/50.
- **Rule:** at 500, 1,000 and 2,000 km a month, in Delhi and Rajasthan, report which of EV, strong hybrid and CNG has the lowest five-year cost. "EV cheapest" is **supported** at a distance only if it beats both alternatives in the 80/20 case *and* stays within 5% of the cheapest in the 50/50 case.

## E3: state EV policies (descriptive, no test)

A table, `ev_policy_states.csv`, with one row per state. Columns:
- road-tax waiver (yes/partial/no, and until when);
- registration-fee waiver;
- purchase subsidy for cars (₹ and cap);
- policy name, validity, and source URL.

States without a found policy are listed as "not found", never assumed.
