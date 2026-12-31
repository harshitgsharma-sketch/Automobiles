# Findings: testing the ten hypotheses

Research done 2026-12-12. Hypotheses are in `hypotheses.md`; raw data with sources in `data/` (each CSV has a `.source.txt`). Verdicts: **supported**, **rejected**, **mixed**, or **untestable** with the data available. Samples are small; every test reports its n.

## Headline results

1. **Reviewer rankings reward newness, not sales.** MotorOctane's 8-car mid-size SUV comparison (Oct 2026; the Grand Vitara and Hyryder are also placed in its ranking, so 10 are ranked) tracks how recently each car launched or was updated (Spearman ρ = 0.80, permutation p ≈ 0.004). It is unrelated to what buyers buy (ρ = −0.22, p ≈ 0.54). The #2 car, the Duster, sold 601 units in October; the #7 car, the Creta, is the segment's best seller.
2. **Reviewers agree on what's good but not on what's best.** On the 16 models two or more channels reviewed, they broadly agree on 9, partly on 3, and disagree on 4. All 4 disagreements (Brezza, Slavia, Hyryder, Hycross) are Biturbo's reliability-and-service lens against MotorOctane's feature checklist. Yet no segment has the same top pick from every channel.
3. **Cars got much cheaper in real terms.** In 2026 rupees, a 2005 Swift cost ₹14.8 lakh; today's starts at ₹5.8 lakh. The 2015 Creta, adjusted the same way, cost ₹14.6 lakh; today's is ₹11 lakh. "Cars under ₹5 lakh disappeared" is a nominal-price illusion.
4. **Bharat NCAP is a self-selected test.** 34 of the 36 cars with published results got 5 adult stars. Makers choose what to submit: Tata has submitted 12 of its 14 mass-market models on the ladder, Maruti 5 of 16, Hyundai 2 of 9 (the Creta is untested). A missing rating tells you more than another 5-star one.
5. **Real mileage is about a quarter below the brochure** (mean 26%, n = 10 Autocar tests). It's about 15% for diesels and 28–31% for petrol automatics and turbos, and in city driving 26–58%.
6. **The state you register in moves a ₹12 lakh car's price by up to ₹1.5 lakh** (road tax 6% in Gujarat vs about 19% effective in Karnataka).
7. **Badge twins: buyers pick the dealer network, not the car.** Maruti outsells its Toyota twin 3–9× in small cars, but the Toyota Hycross outsells the identical Maruti Invicto 18×. VW outsells Skoda in both of their shared models.

---

## 1. Reviewer scorecard

| # | Claim | Channel | Outcome | Evidence |
|---|---|---|---|---|
| 1a | 2026 Seltos ≈₹11–20L, launch 2 Jan 2026 | Autocar (Dec 2025) | **Hit**, low boldness (likely from Kia's briefing) | Launched 2 Jan 2026, ₹10.99–19.99L ([Autocar India](https://www.autocarindia.com/car-news/new-kia-seltos-launched-at-rs-1099-lakh-438710)) |
| 1b | Brezza update in 3–4 months, likely under-body CNG | MotorOctane (Jun 2026) | **Hit**: came early (24 Jul 2026) with under-body CNG and a turbo | ([CarDekho](https://www.cardekho.com/india-car-news/2026-maruti-brezza-facelift-launched-find-all-details-including-features-design-powertrain-specifications-and-pricing-here-36369.htm), [DriveSpark](https://www.drivespark.com/four-wheelers/2026/2026-maruti-suzuki-brezza-facelift-launched-at-rs-7-40-lakh-specs-features-images-087791.html)) |
| 1c | Victoris will sell in large numbers in year one | Autocar (Dec 2025) | **Hit** | 147,602 in year one (~12,300 a month); #2 mid-size SUV in Oct 2026 ([Autocar report card](https://www.autocarindia.com/auto-features/report-card-maruti-victoris-1-year-innings-441208)) |
| 1d | Sierra can become the segment leader (by Jan 2027) | Biturbo (Jan 2026) | **Trending miss**, open | Oct 2026: Sierra 7,205 (6th) vs Creta 17,955 ([Rushlane](https://www.rushlane.com/4-2m-to-4-5m-suv-sales-oct-2026-creta-victoris-seltos-vitara-hyryder-12561699.html)) |

**1e supported: the log was under-filled.** Implicit claims in the verdicts, now added to `predictions.csv`:
- Autocar: the Creta "continues to rule". It is still #1, but its segment share fell from 23.3% (Oct 2025) to 18.9% (Oct 2026), and its Nov 2026 sales were down 20% year on year. **Hit, weakening.**
- Biturbo: the Duster is "not a Creta killer". 601 units in Oct 2026, while MotorOctane ranked it #2. **Hit.**
- Biturbo: the Sierra "will affect Creta's market". Creta's share fell, but the Seltos (+88%) and Victoris (+24%) grew far more than the Sierra did. **Unclear.**
- MotorOctane: Brezza, "wait for the update". The update fixed the exact complaint (CNG boot). **Hit.**

Score so far, with n = 7 settled or trending: Autocar 3/3 hits, but low-boldness, access-based claims. MotorOctane 1/1 (prediction 1b; its Brezza "wait" advice is the same call). Biturbo 1 hit, 1 trending miss, 1 unclear; Biturbo makes the boldest calls. Too few claims to rank channels; the log needs to keep growing.

## 2. Honeymoon effect

- **2a supported:** MotorOctane rank vs model age, ρ = 0.80, p ≈ 0.004, n = 10 (`data/mo_maha_msuv_oct2026.csv`). Mechanism: a feature checklist rewards the newest kit. That's fair to the test but misleading as a buying signal for a 10-year purchase.
- **2b supported:** rank vs Oct 2026 sales, ρ = −0.22, not significant. Reviewer favourites (Duster #2, Kushaq/Taigun #6) are among the slowest sellers; the Creta and Grand Vitara (7th and 9th) are the 1st and 4th best sellers.
- **2c mixed, n = 1 same-channel pair:** Autocar Victoris, first drive ("sensible", weak engine) → 5,000 km ("dependable, fuss-free", underpowered, fuel gauge failed, 8.9 km/l in the city). More critical on facts, same overall verdict. A second pair is needed before calling it a pattern.
- **2d supported (one model):** MotorOctane on the Creta: used to top its lists → #5 under ₹20L → 7th of 10, while sales held at #1.

## 3. Owners vs reviewers

- **3a supported (petrols), rejected (diesels):** real vs claimed, n = 10 (`data/mileage_real_vs_claimed.csv`). Mean overall shortfall 26%. Diesel ~15%; strong hybrid 21–23% (but still the highest absolute figure, 21.6–22.1 km/l); NA petrol automatic ~28%; turbo automatic ~30%; Victoris long-term NA petrol 46%. City shortfall 26–58%.
- **3b not supported by public data, which is old:** J.D. Power India CSI ranked Tata 2nd (2019, 870) and joint 2nd with Maruti (2017). The last editions (2021, 2022) name only the leaders: MG, then Honda/Hyundai/Toyota tied in 2022. Biturbo's "Tata last" may reflect strain from 2021–26 volume growth (share 4.8% → 13.5%) that no published survey covers. Treat it as an untested opinion.
  - *Update 2026-12-30:* the 2023 CSI (cars bought 2020-07 to 2022-09) ranks MG 852, **Skoda 848** and Nissan 845, against Biturbo's "Renault ≈ Skoda" near the bottom. The 2023 Initial Quality Study's segment winners include the Tata Tiago, VW Virtus and VW Taigun, all marked down by Biturbo's reliability prior (initial quality covers the first six months, not long-term reliability). 3b stays **not supported**. Data: `data/jdpower_india_iqs_2023.csv`, the 2023 row in `data/jdpower_india_csi.csv`.
- **3c / 3d tested 2026-12-30 against SIAM's recall portal:** see *Pre-registered tests, December 2026* below. Recalls cluster by brand (3d, part 1, supported, but this mostly measures who reports). Reviewer praise does not predict fewer recalls (the brief's 3c reading: rejected), which is consistent with 3d part 2 (verdicts ignore recalls). The original 3c (owner complaints in areas reviewers skip) is still untestable: there is no owner-complaint data.

## 4. Family tree

- **4a supported, small premium:** the Toyota twins (Glanza, Hyryder) cost about ₹25,000 more than the Maruti originals in comparable variants; the Rumion up to ~₹70,000 more than the Ertiga; the Invicto is slightly *cheaper* than the Hycross.
- **New finding:** 2025 sales ratios (`data/twins_2025.csv`): Ertiga:Rumion 9.3, Fronx:Taisor 5.0, Baleno:Glanza 3.2, Grand Vitara:Hyryder 1.2, Invicto:Hycross 0.05. Skoda:VW 0.6–0.7. Buyers follow the brand that "owns" the segment and has the bigger network.
- **4b supported:** Biturbo ranks the Glanza #1 B2 hatchback (Toyota service) but not its identical twin, the Baleno; and the Hyryder #1 mid-size SUV but not the identical Grand Vitara. Biturbo's "dependability" is therefore partly a service-network score.
- **4c built as reference:** shared engine families are mapped in `scripts/build_research.py` (Maruti K-series, Toyota hybrid, Hyundai-Kia 1.5, VW TSI, Tata, Mahindra, Renault-Nissan, Honda).

## 5. Ownership cost

- **5b supported, wider than expected:** on a ₹12 lakh petrol car, road tax ranges from ₹72,000 (Gujarat 6%) to about ₹2.26 lakh (Karnataka 17% + 11% cess). That's a 13-point spread (`data/road_tax_states.csv`).
- **5a supported:** on the cost model (`scripts/build_research.py`: Delhi, Dec 2026 prices, real-world efficiency, Autocar-Spinny depreciation), a ₹11 lakh petrol mid-size SUV driven 1,000 km a month costs about ₹11.2 lakh over 5 years. Depreciation is ₹5.2 lakh of that (46%), fuel ₹4.5 lakh, insurance ₹1 lakh, service ₹0.5 lakh.
- **5c supported, faster than expected:** factory CNG beats petrol on 5-year cost from about **400 km a month**, even after the 2026 CNG price hikes. A strong hybrid only beats petrol from about **1,800 km a month**: its ~₹5.5 lakh premium loses more in depreciation than it saves in fuel.
- **5d supported:** an EV beats petrol from about **1,200–1,300 km a month**. That holds in Delhi (EV tax waiver) and in Karnataka and Gujarat, because a higher road tax hits the petrol car too. This assumes an extra 10 points of EV depreciation (an estimate). Diesel beats petrol from about 1,050 km a month.
- All inputs are editable in the **Cost** tab. Insurance, service and EV efficiency are estimates and marked as such.

## 6. Resale

- **6c supported:** market depreciation is 21% after 1 year, 33% after 3 and 41% after 5 (Autocar-Spinny, 11,000+ deals, measured on the on-road price). Insurance IDV assumes 50% after 5 years, on ex-showroom.
- **6a mixed:** strongest retention is reported for Maruti, Hyundai, Kia and Mahindra. MG Astor is worst in mid-size SUVs; Taigun is worse than Kushaq; the Honda City petrol manual is at about half after 5 years, yet the Honda Elevate's curve is flat. Toyota was not singled out either way. So "reliable brand = holds value" is not reliable for Honda's sedans.
- **6b untestable from the study** (EVs were excluded); listings suggest 20–50% loss in 1–4 years, and battery-health uncertainty is the stated cause.

## 7. Variants

- **7a supported:** the top variant costs 1.58× the base on the 2015 Creta and 1.65× on the 2019 Seltos, against 1.76–1.96× across 2026 rivals (Creta 1.87, Seltos 1.82, Victoris 1.90, Nexon 1.96, Brezza 1.83, Kushaq 1.78, Duster 1.76).
- **7b** (where the useful kit arrives) is left for a per-variant study; the ladder now shows each model's spread.

## 8. Demand thermometer

- **8a supported:** see 2b. Sales leaders are not reviewer leaders.
- **8b mixed, refined:** December 2026 discounts follow **sales momentum**, not age. The Seltos (+88% year on year) carries ₹40k (3.6%) and the new Venue ₹20k (2.5%). The Creta (−20% in Nov) carries ₹1.05 lakh (9.6%) and the Curvv ₹1.25 lakh (12.5%). Tata EVs carry 14–21%. The Sierra, though new, carries ₹1.2 lakh (10.4%), consistent with sales below expectation. The context is high dealer stock: 43–45 days in Oct 2026 against the 21 recommended (FADA).

## 9. What the money bought

- **9a rejected:** in 2026 rupees (World Bank CPI; ₹1 in 2005 = ₹3.83 today), entry cars are about 54–61% cheaper than in 2005, and mid-size SUVs about 20–25% cheaper than at their 2015/2019 launches. They now come with six airbags and ESC on many models where 2005 cars had none.
- **9b mixed:** safety per rupee is far higher. The "family car" got cheaper in real terms, even as buyers moved up a class, which is why average prices still rose.

## 10. Which reviewer thinks like you

- **10a mixed:** per-model agreement is high (9 of 16 broadly agree), but segment top picks never match across all channels (compact SUV: 3 different picks; mid-size: 2; 3-row: 2). The choice of reviewer matters at the "which one" stage, not at the "is it good" stage.
- **10b mostly supported:** with weights read from each channel's own "how it judges cars" notes, the model puts the channel's stated pick first in 5 of 6 cases (MotorOctane: Nexon, Sierra; Autocar: Venue, Sierra; Biturbo: Seltos). The miss is Biturbo's compact-SUV pick: the Brezza comes 4th of 7, behind the Venue, because the Venue gets Autocar's praise and a 5-star crash test while the Brezza has no Bharat NCAP result. The weights are a judgement; the **Match** tab shows them. Caveat: this test is partly circular, because each channel's own praise is one of the inputs. What it shows is that the stated weights are consistent with the picks, not that they caused them.

## What would change these conclusions
- More comparison tests from more channels (does newness bias hold for Autocar's group tests?).
- Nov–Dec 2026 sales (the Sierra prediction settles 31 Jan 2027).
- A current J.D. Power India CSI or equivalent survey.
- A recall dataset from SIAM.


---

## Pre-registered tests, December 2026

Plan committed first: `preregistration/2026-12-30-recalls-and-timing.md`. Code: `scripts/research/tests_recalls_timing.py`. Full output: `results/2026-12-30-recalls-and-timing.json`. The p-values come from permutation tests (seed 20261230), with Holm correction within each family.

### Family R: recalls (SIAM voluntary recall portal, 2019–2026, passenger cars)

| # | Claim | Result | Verdict |
|---|---|---|---|
| R1 (3d) | Recalls cluster by brand beyond sales volume | 142 campaigns across 9 brands with ≥ 1% share; χ² = 1,307; Holm p ≈ 6e-5 | **Supported**, but see the caveat below |
| R2 (3c, as the brief framed it) | Models reviewers praise more are recalled less | n = 45 models; never-recalled mean sentiment 1.02 vs recalled 0.81; gap +0.21 (95% CI −0.21 to 0.61); Holm p = 0.35 | **Rejected**. Praise does not predict recalls, which fits 3d part 2 ("recalls are not reflected in verdicts") |
| R3 | Biturbo's service ranking predicts recall rates | ρ = −0.24 over 7 brands (wrong sign); Holm p = 0.71 | **Rejected** |

What drives R1 is reporting, not just defects:
- Skoda-VW lists 61 campaigns (12 per 100,000 sold), Toyota 38 (2.9 per 100,000) and Honda 12 (2.5 per 100,000). Tata lists **none** since 2019, and Kia 1.
- The portal is voluntary and self-reported, and MG is not on it at all, so it was left out.
- Biturbo's best-rated brands (Toyota, Honda) are among the most frequent recallers on the portal, and its worst-rated brand (Tata) is absent. Recall counts here reward transparency as much as they punish defects, so R3's rejection says little about Biturbo's service ranking itself.
- Honda's rate (458 vehicles per 1,000 sold) is inflated by airbag-inflator recalls of cars sold before 2019, while the denominator counts only 2019–2026 sales.

Defect areas, keyword-coded (2019–2026): fuel/engine 93, airbag/restraint 73, electrical/software 61, body/other 42, steering/suspension 24, brakes 18, unknown 5.

Deviations from the plan:
- Brands and models from makers that are not on the portal (MG, Audi, Land Rover) were left out of R1 and R2, because a recall there cannot be observed.
- Aliases for the luxury models were added to the matching table before the tests ran (commit d059986).

### Family T: timing beliefs

| # | Belief | Result | Verdict |
|---|---|---|---|
| T1 | "Buy in December" (bigger offers) | 16 models paired with Jan/Feb/May/Oct 2026 round-ups from the same outlet: December is +1.6 points of the start price on average, bigger for 10 of 16; Holm p = 0.038 | **Supported**, modestly. The largest December offers (Curvv EV ₹3.35 lakh) were already on offer in October |
| T2 | "Prices go up in January" | 29 price-rise mentions in FADA's releases 2019–2026; January has 4 (14%), tied with June, November and December; Holm p = 0.22 | **Rejected**. Rises are announced all year, not only for January |
| T3 | "Wait for the facelift" (bigger discounts on outgoing models) | Only 1 model in the December list (Tiguan, older-spec stock) has an officially announced replacement for Dec 2026 to Jun 2027 | **Untestable** (the plan needs 4) |
| T4 | "December purchase loses at resale" | One extra year on the papers costs about 4.3–4.6% of the original price (3→5-year slope, Autocar × Spinny study); the median December offer on the same compact and mid-size SUVs is 6.7% of the start price | **Rejected**. The December offer is larger than even the worst-case paper-age penalty, before counting that the offer is paid upfront and the penalty arrives years later |

Caveats:
- T1 and T4 use *maximum* benefits, which include exchange and scrappage bonuses not every buyer gets. Without those (cash only), T4 could flip, so check the cash part of the offer.
- T2 counts FADA's commentary, not makers' announcements.
- T3's replacement flags were set while the December discounts were already known; the rule left no room for judgement.

---

## EV reality check, December 2026

Plan committed first: `preregistration/2026-12-30-ev-reality-check.md`. Code: `scripts/research/ev_reality.py`. Output: `results/2026-12-30-ev-reality-check.json`.

**E1 (6b): EVs lose value faster.** Before: plausible but untested. After: **untestable** (0 qualifying pairs).
- The Autocar India × Spinny 2026 study is the only qualifying used-car report, and it publishes no EV figure. It says EVs "lack predictable resale benchmarks".
- Blog figures (EVs keep 40–55% at three years vs 55–65% for petrol) were left out under the plan: they name no dataset and contradict each other.
- The site's 10-point extra EV depreciation stays a labelled assumption. It is worth about ₹1.9 lakh over five years on a ₹17.5 lakh EV.

**E2: five-year cost, EV vs strong hybrid vs CNG** (₹ lakh; depreciation, energy, insurance and service):

| Where | km/month | CNG | Strong hybrid | EV, 80% home charging | EV, 50% home charging | Verdict |
|---|---|---|---|---|---|---|
| Delhi | 500 | 8.71 | 11.16 | 11.60 | 11.81 | CNG |
| Delhi | 1,000 | 10.16 | 12.57 | 12.03 | 12.45 | CNG |
| Delhi | 2,000 | 13.06 | 15.38 | 12.89 | 13.73 | EV with 80/20, not robust (5.1% above CNG with 50/50) |
| Rajasthan | 500 | 8.99 | 11.40 | 11.67 | 11.85 | CNG |
| Rajasthan | 1,000 | 10.66 | 12.96 | 12.16 | 12.53 | CNG |
| Rajasthan | 2,000 | 13.99 | 16.08 | 13.15 | 13.89 | **EV (robust)** |

- At ₹109/kg Udaipur CNG (the higher tracker), CNG still wins at 1,000 km: 10.97 against an EV's 12.16.
- An EV beats the strong hybrid from 1,000 km a month in both places.

Deviations from the plan:
- **Public charging.** The plan asked for the median of four operators' published DC prices, but those prices sit inside the operators' apps and the ChargeDekho table that collected them is gone. I used the midpoint of Spinny's published range (₹15–28, so ₹21.5).
- **Delhi home tariff.** No 2026-27 DERC schedule was found, and the listings disagree (₹4.50 vs ₹6.25 for 201–400 units). I used ₹6.25, which works against the EV.

**E3: state EV policy.** Eight of 12 states charge 0% road tax on EVs. Karnataka and Kerala now charge it, Gujarat 1%. West Bengal's EV treatment was not found. No primary source for a car purchase subsidy was found in any state. See `data/ev_policy_states.csv`.

---

## Monsoon and rural demand, December 2026

Plan committed first: `preregistration/2026-12-30-monsoon-rural-demand.md`. Code: `scripts/research/monsoon_rural.py`. Rainfall: IMD all-India June–September % of LPA. Sales: FADA retail by food year (October–September).

| # | Claim | Result | Verdict |
|---|---|---|---|
| M1 | Wetter monsoon → faster two-wheeler growth | ρ = −0.61, 7 food years, Holm p = 0.95 | **Rejected** (wrong sign) |
| M2 | Wetter monsoon → faster tractor growth | ρ = +0.55, 6 food years, Holm p = 0.41 | **Rejected**. Right sign, far too few years |
| M3 | Wetter monsoon → faster passenger-vehicle growth (standing in for entry cars) | ρ = +0.04, 7 food years, Holm p = 0.95 | **Rejected** |
| M0 | The same on FADA's rural split | 2 complete food years, 1 growth pair | **Untestable** |

How to read this:
- With 6–7 years, only a very strong link could pass. The COVID slump and rebound (food years 2019–20), the 2025 GST cut and the 2022–23 chip shortage swamp the rain signal in all-India totals.
- "Rejected" here means the claim is not shown, not that it is false.
- Tractors, the most rain-exposed series, point the expected way.
- FADA's rural split only began in 2024, so a rural test needs about six more years of releases.
- Without the COVID years only 5 pairs remain, below the plan's minimum, so the sensitivity run is untestable.

Hand-off: `results/rural_demand_food_year.csv` is the series for CURIOSITY-LAB's M3 link. CURIOSITY-LAB is not edited here.
