# Research plan: ten ways to deepen the India Car Ladder

Written 2026-12-12, before any building. Each idea gets questions, falsifiable hypotheses, the data that would test them, and the test. Results go in `findings.md` next to this file; each hypothesis ends up **supported**, **rejected** or **untestable with the data we have** (saying which is part of the result).

Ground rules for the research:
- A reviewer's verdict is evidence, not truth. Sales, registrations, crash tests, long-term reports and owner surveys are the reality checks.
- Small samples get said out loud. Three channels and ~25 videos cannot prove a bias; they can show a pattern worth watching.
- Every number gets a source and a date. Estimates are marked as estimates.
- No hypothesis is kept because it makes a good story.

---

## 1. Reviewer scorecard: who calls it right

**Question.** When reviewers make checkable claims (prices, launch dates, sales), how often are they right, and does it differ by channel?

| # | Hypothesis | Test |
|---|---|---|
| 1a | Autocar's Seltos price claim (≈₹11–20 lakh, launch 2 Jan 2026) was right. | Launch price and date from news. |
| 1b | MotorOctane's Brezza update "in 3–4 months" (by 31 Oct 2026) did not happen on time. Launch-timing claims from YouTube channels slip more often than they land. | Brezza facelift / CNG update news. |
| 1c | Autocar's "Victoris will sell in large numbers in year one" is a hit: it is a regular top-25 seller. | Monthly model sales Oct 2025–Nov 2026. |
| 1d | Biturbo's "Sierra can become the segment leader" is not yet a hit: the Creta still leads mid-size SUVs. | Monthly segment sales 2026. |
| 1e | Verdicts contain many *implicit* predictions ("wait for the update", "will affect Creta's market", "continues to rule") that can be logged and scored; the predictions log is under-filled. | Re-read verdicts and turn each into a dated claim. |

**Scoring method.** Hit / partial / miss / unclear, with a source. Weight each claim by boldness: a claim that agrees with the consensus at the time is worth less than a contrarian one that lands. Report n with every score.

## 2. The honeymoon effect

**Question.** Do verdicts fade between the first drive and later tests?

| # | Hypothesis | Test |
|---|---|---|
| 2a | **Newness beats everything in comparison tests.** In MotorOctane's 8-car mid-size test, the rank order follows launch/update recency more than sales or reliability. | Spearman correlation between rank and model age (years since launch or last major update). |
| 2b | Reviewer rank and buyer rank diverge: the best-selling mid-size SUVs (Creta, Grand Vitara) rank low in reviewer tests. | Compare test rank with 2026 sales rank. |
| 2c | Same-channel first drive → long-term verdicts get *more* critical (new niggles, real mileage) but rarely flip from buy to skip. | Pairs: Victoris (Autocar first drive vs 5,000 km), Creta, Curvv EV, XEV 9e, plus more pairs found online. |
| 2d | A model's rank falls as it ages, even when the car itself has not changed (Creta: list-topper → #5 → 7th of 8). | Track the same model across a channel's lists over time. |

## 3. Owners vs reviewers

**Question.** What do owners complain about that reviewers miss?

| # | Hypothesis | Test |
|---|---|---|
| 3a | Real-world fuel economy is 25–45% below the official (ARAI/MIDC) figure, and the gap is largest for turbo-petrols and automatics in city driving. | Claimed vs long-term-test figures for every model where a reviewer reported real mileage. |
| 3b | Biturbo's service ranking (Toyota > Honda > Hyundai ≈ Maruti > Renault ≈ Skoda > Tata) matches independent customer-service surveys (J.D. Power India CSI/SSI). | Latest J.D. Power India results. |
| 3c | Owner complaints cluster in areas reviewers spend little time on: dealer/service experience, software and infotainment bugs, rattles, real mileage. Reviewers spend most time on space, features and driving. | Ownership reports (Team-BHP, Reddit, complaint sites) and recalls vs the reviewer verdict text in this repo. |
| 3d | Recalls cluster by brand and are not reflected in reviewer verdicts at all. | Recall list 2024–2026 vs verdicts. |

## 4. Family tree: platforms, engines and rebadges

**Question.** Which cars are really the same car, and what does the badge cost?

| # | Hypothesis | Test |
|---|---|---|
| 4a | The Toyota twin of a Maruti costs more for the same hardware. | Starting-price pairs: Baleno/Glanza, Fronx/Taisor, Grand Vitara/Hyryder, Ertiga/Rumion, Hycross/Invicto. |
| 4b | Reviewers rate twins differently on "reliability" even with identical engines, which means their reliability score is really a service-network score. | Biturbo ranks Glanza #1 B2 hatch and Hyryder #1 C-SUV; check how it treats the Maruti twins. |
| 4c | Shared engines carry a known track record across families (Hyundai-Kia 1.5 petrol/diesel; VW 1.0/1.5 TSI; Maruti K-series; Tata 1.2 turbo; Mahindra mStallion). | Map engines to models; attach the known issues. |

## 5. True ownership cost, by city

**Question.** What does a car really cost over five years, and how much does the city change it?

| # | Hypothesis | Test |
|---|---|---|
| 5a | For a typical ₹10–15 lakh car over 5 years, depreciation is the biggest cost, ahead of fuel. | TCO model with current prices, IDV/market depreciation, fuel, insurance, service. |
| 5b | The same car's on-road price varies by 8–12% between states because of road tax. | State road-tax slabs. |
| 5c | Factory CNG pays back its premium within ~2–3 years at 1,000 km a month; a strong hybrid takes much longer. | Price premiums and per-km costs. |
| 5d | An EV beats petrol on 5-year cost only above roughly 1,000–1,200 km a month, unless the state waives road tax. | Same model. |

## 6. Resale value

**Question.** Which cars hold value?

| # | Hypothesis | Test |
|---|---|---|
| 6a | Toyota and Maruti hold value best; Skoda-VW, Renault, Nissan, MG and luxury brands lose it fastest. | Published resale/depreciation studies and listing samples. |
| 6b | EVs lose value faster than equivalent petrol cars. | Same. |
| 6c | Market depreciation for popular models is gentler than the insurance IDV schedule (50% after 5 years). | Compare. |

## 7. Best variant and trim traps

**Question.** Where in a model's variant list is the best value, and where is the trap?

| # | Hypothesis | Test |
|---|---|---|
| 7a | The top variant of a mass-market SUV costs ~1.8–2× the base, a wider spread than a decade ago. | Variant price lists. |
| 7b | Most of the useful safety and comfort kit arrives by the middle variants; the last steps mostly add sunroof, big screens, ADAS and cosmetics. | Feature-by-variant lists for the most-reviewed models. |

## 8. Demand thermometer

**Question.** Do discounts, waiting periods and sales momentum say something the reviews don't?

| # | Hypothesis | Test |
|---|---|---|
| 8a | Reviewer consensus does not predict sales: the top seller in mid-size SUVs is not the reviewers' favourite. | Segment sales vs reviewer rank. |
| 8b | Big discounts mark ageing or slow-selling models (often before an update); long waits mark new launches. | December 2026 discount and waiting-period reports vs model age. |

## 9. What ₹10 lakh bought over the years

**Question.** Did cars get more or less affordable in real terms, and what did buyers get for the money?

| # | Hypothesis | Test |
|---|---|---|
| 9a | In inflation-adjusted terms the cheapest new car costs more now than in 2005, because of safety and emissions rules. | Historical prices deflated by CPI. |
| 9b | Per real rupee, buyers get far more safety (airbags, ABS, crash ratings) and somewhat more power; the price of a "family car" (Creta-class) has risen faster than inflation. | Historical model prices and specs. |

## 10. Which reviewer thinks like you

**Question.** Can a buyer's priorities be matched to a reviewer and a car, transparently?

| # | Hypothesis | Test |
|---|---|---|
| 10a | The three channels disagree often enough that "which reviewer to trust" is a real choice: on models they share, their top picks differ more often than not. | Pairwise agreement on shared models and segment picks. |
| 10b | Each channel's picks can be reproduced from a small set of weights over attributes (space, features, reliability/service, dynamics, efficiency, safety, value). | Fit weights so each channel's stated picks come out on top; check how many picks the weights reproduce. |

---

## Data to collect (shared across ideas)
- Monthly model sales, 2025–2026 (Rushlane, Autopunditz, Autocar Pro).
- Launch and facelift dates for the models in the reviewer tests.
- Claimed (ARAI) fuel economy for those models.
- Bharat NCAP / Global NCAP ratings.
- J.D. Power India service and quality studies.
- State road-tax slabs; fuel, CNG and electricity prices (Dec 2026).
- Resale/depreciation studies; insurance IDV schedule.
- Variant price lists for the most-reviewed models.
- December 2026 discounts and waiting periods.
- Historical prices of benchmark models (2000–2015) and CPI.
- Platform and engine sharing.
