# Pre-registration: does the monsoon predict rural vehicle demand?

Written and committed 2026-12-30, before the rainfall data was added and before any code that pairs rainfall with sales. The code and results come in later commits; anything that differs from this plan is reported as a deviation in `findings.md`.

This is link **M3** of CURIOSITY-LAB's monsoon chain ("food prices → rural demand"). The chain's own pre-registration asks for a yearly series by food year (October to September), tested with a one-sided Spearman test with years shuffled. This repo supplies that series and runs its own, separate rain → demand test below. CURIOSITY-LAB is not edited.

## Definitions

- **Food year y** = October of year y to September of year y+1, so it follows the monsoon of year y (CURIOSITY-LAB's convention: `fy = year − (month < 10)`).
- **Monsoon of year y** = all-India June–September rainfall as a percentage of the long-period average (LPA), from IMD's end-of-season statements.
- **Demand in food year y** = mean monthly retail units from FADA's monthly releases (`fada_monthly.csv`, all India). A food year counts only if at least 10 of its 12 months are present. The mean of the months present is used, so a missing month does not shrink the year.
- **Growth in food year y** = demand(y) / demand(y−1) − 1. Both years must qualify.

## Family M (Holm over M1–M3, α = 0.05)

| # | Series (FADA category) | Claim | Test |
|---|---|---|---|
| M1 | Two-wheelers (2W) | wetter monsoon → faster two-wheeler retail growth in the following food year | Spearman ρ between monsoon % LPA (year y) and growth (food year y); one-sided, ρ > 0; exact permutation over all orderings of the years |
| M2 | Tractors (TRAC) | same | same |
| M3 | Passenger vehicles (PV), standing in for entry cars | same | same |

**Pass rule.** **Supported** if Holm-adjusted p < 0.05 and ρ > 0. **Untestable** if fewer than 6 paired years. Otherwise **rejected**.

**Entry cars.** FADA does not split passenger vehicles by segment, so M3 uses all passenger vehicles. A sensible but unconfirmed proxy, labelled as such on the page.

**COVID.** Food years 2019 (Oct 2019 – Sep 2020) and 2020 contain the lockdown slump and the rebound. They are **kept** in the primary test. A sensitivity run without them is reported, but it does not decide the verdict.

## M0: the rural split itself (descriptive, no p-value)

FADA has published rural and urban retail growth only since late 2024. `fada_rural_share.csv` (monthly rural share from April 2024) times the monthly total gives rural units:
- If 6 or more food-year growth pairs exist for the rural series, M1–M3 are re-run on rural units as a sensitivity.
- Otherwise the rural series is reported descriptively and marked **untestable**. That is expected for now, since only food years 2024 and 2025 are complete.

## Output for CURIOSITY-LAB (hand-off)

`knowledge/research/results/rural_demand_food_year.csv` has one row per food year, with these columns:
- `food_year`, `two_wheeler_units_mean`, `tractor_units_mean`, `pv_units_mean`, `months_2w`, `months_trac`;
- `rural_demand_growth_pct`: growth of two-wheeler + tractor mean monthly units combined, all India;
- `rural_share_2w_pct` (where FADA's rural split exists);
- `monsoon_pct_lpa`.

CURIOSITY-LAB's `rural_demand()` can read `rural_demand_growth_pct` as a pandas Series indexed by `food_year`. Its M3 direction (food-price change → rural demand, expected ρ < 0) and its Holm family are that repository's decision. This file only supplies the series.

Seeds: none needed (exact permutation).
