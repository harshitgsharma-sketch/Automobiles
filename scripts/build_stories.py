"""Build data/stories.json: six narratives on how India's car market got here (2000-2026)
and where it may go (2030-2036).

Numbers marked est=True are approximate (secondary sources disagree, or the figure is from
general knowledge of SIAM data without a 2026 source found). Forecasts are labelled fc=True.
Every story lists its sources. Run: python3 scripts/build_stories.py
"""
import json, pathlib

S = lambda t, u: {"t": t, "u": u}

stories = [
{
 "id": "volume", "title": "From 7 lakh to 46 lakh cars a year",
 "deck": "India buys almost seven times as many new cars as it did in 2001, and growth came in bursts between crises.",
 "hero": [["4.64M", "new passenger vehicles sold in FY26, a record (SIAM)"], ["~7×", "growth since FY2001 (about 0.68M)"], ["~6.3M", "new cars a year forecast by 2030"]],
 "chart": {"type": "bars", "title": "Domestic passenger-vehicle sales, million units (fiscal years)", "unit": "M",
   "data": [["FY01",0.68,1],["FY05",1.06,1],["FY09",1.55,0],["FY10",1.95,0],["FY11",2.50,0],["FY13",2.69,0],["FY16",2.79,1],["FY19",3.38,0],["FY20",2.78,0],["FY21",2.71,0],["FY22",3.07,1],["FY23",3.89,1],["FY24",4.21,1],["FY25",4.30,0],["FY26",4.64,0],["2030",6.3,"fc"]]},
 "then": "In 2001 India sold under 7 lakh cars a year, most of them small Marutis. Liberalised entry by Hyundai, Honda, Toyota and others, plus cheap car loans, took sales past 1 million by FY05 and 2.5 million by FY11.",
 "now": "Growth has not been smooth. Sales stalled in the 2008 crisis, again in 2012–14 when rates and fuel prices were high, and fell 18% in FY20 when a lending crunch met the BS6 switch, followed by Covid. The post-Covid boom and the September 2025 GST cut (industry up about 16% from September 2025 to March 2026) pushed FY26 to a record 4.64 million.",
 "timeline": [["2001","Under 7 lakh cars a year; Maruti sells more than half"],["2005","Sales cross 1 million"],["2008–09","Global crisis: sales flat at about 1.55M"],["2012–14","Slowdown: high interest rates and fuel prices; FY13 at 2.69M"],["FY19","Pre-Covid peak: 3.38M"],["FY20","Down 18%: lending crunch, BS6 switch, then Covid"],["FY23","Post-Covid boom: 3.89M as chip shortages ease"],["Sep 2025","GST 2.0 cuts small-car tax from about 29% to 18%"],["FY26","Record 4.64M, up 7.9%"]],
 "next": "Base case: about 6–6.5 million new cars a year by 2030 (CARS24/Team-BHP project 6.3M for 2030), roughly 5–6% a year. India still has only about 30 cars per 1,000 people, so the headroom is large; the limits are income, interest rates and fuel prices, which spiked again in the 2026 West Asia crisis.",
 "scenarios": [["Faster","7M+ by 2030","GST-cheapened small cars pull in first-time buyers and rural demand stays strong"],["Base","6–6.5M by 2030","Mid-single-digit growth, SUVs keep raising the average price"],["Slower","~5.3M by 2030","A prolonged fuel or rate shock; buyers shift to used cars instead"]],
 "watch": ["RBI interest rates and loan approvals", "Fuel prices after the 2026 West Asia crisis", "Rural incomes and monsoons", "Used-to-new ratio (more used cars can mean fewer new)"],
 "links": {"segs": ["entry", "hatch", "msuv"], "text": "See the price ladder for what each budget buys today."},
 "sources": [S("SIAM / Autocar Pro: FY26 domestic sales 46.4 lakh PVs","https://www.autocarpro.in/news/siam-2026-india-sells-238-lakh-vehicles-led-by-a-26-two-wheeler-surge-131186"),S("Autocar Pro: FY2020 down 18%, FY2019 3,377,389","https://www.autocarpro.in/analysis-sales/india-auto-sales-crash-18-in-fy2020-oems-stare-at-a-difficult-fy2021-56150"),S("Tribune/SIAM: FY21 2.71M","https://www.tribuneindia.com/news/business/passenger-vehicle-sales-in-india-decline-by-2-24-per-cent-in-2020-21-siam-238121"),S("SIAM sales trends table (FY09–FY11)","https://www.siam.in/statistics.aspx?mpgid=8&pgidtrail=14"),S("Business Standard: FY13 2,686,429","https://www.business-standard.com/article/companies/passenger-car-sales-lowest-in-a-decade-recovery-expected-in-fy14-113041000425_1.html"),S("Autocar Pro: one year of GST 2.0","https://www.autocarpro.in/news/one-year-of-gst-20-industry-sees-stronger-growth-as-demand-reshapes-134853"),S("Entrepreneur India: 2030 forecasts (CARS24/Team-BHP)","https://india.entrepreneur.com/news-and-trends/indias-used-car-market-to-hit-108-million-sales-by-2030/486149")]
},
{
 "id": "suv", "title": "The SUV takeover",
 "deck": "India went from a hatchback country to an SUV country in about ten years. A 2006 tax rule shaped the cars that won.",
 "hero": [["58%", "of FY26 passenger-vehicle sales were SUVs"], ["~11%", "SUV share in 2012"], ["22.8%", "hatchback share in FY26, and still falling"]],
 "chart": {"type": "lines", "title": "Share of passenger-vehicle sales, %", "unit": "%", "xmin": 2012, "xmax": 2030,
   "series": [{"name": "SUVs", "pts": [[2012,11,1],[2019,23,1],[2021,38,1],[2024,52,1],[2025,55,0],[2026,58,0]], "fc": [[2026,58],[2030,63]]},
              {"name": "Hatchbacks", "pts": [[2019,47,1],[2024,28,1],[2025,25,0],[2026,22.8,0]], "fc": [[2026,22.8],[2030,20]]}]},
 "then": "In the 2000s entry-level cars made up about 60% of the market: Maruti 800, Alto, Wagon R, Santro, Indica. SUVs were utility vehicles: Scorpio, Bolero, Qualis, Innova-type people-movers.",
 "now": "A 2006 excise cut for cars under 4 metres (with small engines) created the sub-4-metre class: first the Dzire-type compact sedan, then the compact SUV (EcoSport 2013, Brezza 2016, Nexon 2017, Venue 2019). The Creta (2015) and Seltos (2019) made the mid-size SUV the aspirational family car. By FY26 SUVs were 58% of sales and hatchbacks under 23%.",
 "timeline": [["2006","Lower excise duty for sub-4-metre cars creates a new class"],["2008","Dzire becomes the template sub-4-metre sedan"],["2013","Ford EcoSport launches the compact SUV"],["2015","Hyundai Creta: the mid-size SUV goes mainstream"],["2016–17","Brezza and Nexon"],["2019","Kia Seltos and Hyundai Venue; Kia enters India"],["2021","Tata Punch: the micro SUV"],["2025–26","Sierra, Victoris, new Duster and Seltos crowd the mid-size class"],["FY26","SUVs 58%, hatchbacks 22.8%"]],
 "next": "SUVs probably keep gaining but more slowly: around 60–65% by 2030. GST 2.0 (18% for small cars) and CAFE III's lighter-car-friendly curve (from April 2027) give hatchbacks a floor rather than a revival; CRISIL expects any small-car recovery to be gradual and rural-led. The line between hatchback and SUV keeps blurring (Fronx, Punch, Exter).",
 "scenarios": [["SUV-heavy","~65%+","Cheap compact SUVs keep pulling hatchback buyers up"],["Base","60–65%","Growth slows as the mix saturates in cities"],["Small-car comeback","~55%","GST cut and rural demand revive entry hatchbacks"]],
 "watch": ["Entry-hatchback volumes after the GST cut", "Sub-4-metre SUV prices vs premium hatchbacks", "CAFE III effect on heavy SUVs"],
 "links": {"segs": ["micro", "csuv", "msuv"], "text": "The three SUV segments are where reviewers disagree most."},
 "sources": [S("Vahanbazaar: SUVs 58% in FY26, hatchbacks 22.8%","https://vahanbazaar.in/news/suv-dominance-india-58-percent-market-share-fy2026"),S("Swarajya: SUVs 11% (2012) to 38% (2021)","https://swarajyamag.com/business/the-market-for-sedans-and-hatchbacks-shrinks-as-suvs-dominate"),S("Persistence Market Research: SUV 23% (2019), hatchbacks 47% to 28%","https://www.persistencemarketresearch.com/blog/passenger-vehicle-sales-india.asp"),S("Autocar Pro: CRISIL on the PV market after GST 2.0","https://www.autocarpro.in/feature/crisil-analysis-indias-pv-market-in-a-post-gst-era-130493"),S("Autocar Pro: CAFE III eases small-car burden","https://www.autocarpro.in/news/cafe-iii-eases-small-car-burden-through-flatter-target-curve-134989")]
},
{
 "id": "makers", "title": "Maruti's grip, and the challengers",
 "deck": "Maruti once sold 8 of every 10 cars. It still leads, but Mahindra and Tata have doubled their share in five years, and three global brands left.",
 "hero": [["~39%", "Maruti's FY26 share, a 13-year low"], ["83%", "Maruti's share at its 1998 peak"], ["14%", "Mahindra in FY26, up from 6.5% in FY20"]],
 "chart": {"type": "lines", "title": "Share of passenger-vehicle sales, %", "unit": "%", "xmin": 1998, "xmax": 2026,
   "series": [{"name": "Maruti Suzuki", "pts": [[1998,83,1],[2001,56.8,1],[2005,49,1],[2011,44.9,1],[2020,51.3,0],[2026,39,0]]},
              {"name": "Hyundai", "pts": [[2020,17.5,1],[2026,12.3,0]]},
              {"name": "Tata Motors", "pts": [[2020,4.8,1],[2026,13.5,1]]},
              {"name": "Mahindra", "pts": [[2020,6.5,0],[2026,14.1,0]]}]},
 "then": "The Maruti 800 (1983) put India on wheels and Maruti held 83% of the market in 1998. Hyundai's Santro (1998) and a wave of global brands cut that to under 50% by 2005.",
 "now": "Maruti recovered above 50% by FY20 on small cars, then lost share as buyers moved to SUVs where it was late. Mahindra (Scorpio-N, XUV700/7XO, Thar, BE 6) and Tata (Nexon, Punch, EVs, Sierra) each roughly doubled their share; Hyundai slipped to fourth in FY26. GM (2017), Fiat (2019) and Ford (2021) left; Kia and MG (2019), Citroën (2021), BYD, VinFast and Tesla (2025) came in.",
 "timeline": [["1983","Maruti 800 launches"],["1998","Maruti peaks at about 83%; Hyundai Santro arrives"],["2005","Maruti dips below 50%"],["2009","Tata Nano at ₹1 lakh: a famous flop"],["2017","General Motors stops selling in India; Tata Nexon launches"],["2019","Kia and MG enter; Fiat exits"],["2021","Ford exits; Citroën enters"],["2025","VinFast and Tesla enter; JSW takes a stake in MG"],["FY26","Mahindra No. 2, Tata No. 3, Hyundai No. 4; Maruti ~39%"]],
 "next": "A four-way race at the top looks likely to persist through 2030, with Maruti somewhere around 35–42% unless its SUVs and hybrids win share back. Toyota–Suzuki badge-sharing (Glanza, Taisor, Hyryder, Rumion, Invicto) keeps growing. Chinese-linked brands (MG with JSW, BYD) and new Honda and VinFast models add pressure in EVs and mid-size SUVs.",
 "scenarios": [["Maruti rebounds","~42%","Victoris, hybrids and the e Vitara win back SUV buyers"],["Base","35–40%","Four strong players; Maruti leads small cars and CNG"],["Fragmented","Maruti <35%","EV and SUV shift favours Mahindra, Tata and newcomers"]],
 "watch": ["Maruti SUV and EV share", "Hyundai's response (Bayon, new Creta)", "Service quality as brands scale (Biturbo ranks Tata last)"],
 "links": {"segs": ["msuv", "csuv", "ev"], "text": "Reviewers' brand views (service, reliability) are on the Reviewers tab."},
 "sources": [S("Rushlane: FY26 car sales and market share","https://www.rushlane.com/car-sales-and-market-share-fy-26-maruti-mahindra-tata-hyundai-toyota-12544857.html"),S("Outlook Business: Maruti share at 13-year low","https://www.outlookbusiness.com/news/maruti-suzuki-loses-market-grip-amid-suv-shift-share-slips-to-13-year-low-in-fy26"),S("WardsAuto (2001): Maruti at 56.8%","https://wardsauto.com/regulatory/stayin-alive"),S("Business Today: the Maruti story","https://www.businesstoday.in/amp/trending/story/the-maruti-joy-ride-from-iconic-brand-to-bumper-stock-348755-2022-10-01"),S("Yanni India: FY26 Maruti 39%, Mahindra beats Tata","https://www.yanni-india.in/maruti-mahindra-tata-fy26-sales-results/")]
},
{
 "id": "fuel", "title": "Petrol, then diesel, then CNG, then electric",
 "deck": "Fuel-price policy, not technology, decided what India drove. Diesel rose and fell; CNG quietly overtook it; EVs are small but accelerating.",
 "hero": [["22%", "CNG share in FY26, ahead of diesel (18%) for the first time"], ["~58%", "diesel share at its FY13 peak"], ["7.6%", "EV share in August 2026, up from 4.3% in FY26"]],
 "chart": {"type": "stack", "title": "Fuel mix of new passenger vehicles, %", "keys": ["Petrol", "Diesel", "CNG", "Hybrid", "EV"],
   "rows": [["FY13", [40, 58, 2, 0, 0], 1], ["FY26", [47.5, 18.1, 22.0, 8.2, 4.3], 0], ["Aug 2026", [40.9, 17.2, 25.3, 9.0, 7.6], 0], ["2030 base", [36, 14, 22, 18, 10], "fc"]]},
 "then": "Petrol prices were freed in 2010 but diesel stayed subsidised until October 2014. With a gap of ₹20 a litre or more, diesel took close to 58% of new-car sales by FY13, even in small hatchbacks.",
 "now": "Diesel deregulation, Delhi's 10-year limit on diesel cars (2015) and the costly BS6 switch (2020, when Maruti dropped diesel) shrank diesel to about 18%. Factory-fitted CNG filled the gap and passed diesel in FY26 at 22%. Strong hybrids (Toyota, Maruti, Honda) reached about 8%, and EVs 4.3% in FY26, rising past 7% in mid-2026 as the West Asia fuel shock hit.",
 "timeline": [["2010","Petrol prices deregulated"],["FY13","Diesel peaks at about 58% of new cars"],["Oct 2014","Diesel deregulated; the price gap shrinks"],["2015","Delhi's 10-year limit on diesel cars"],["Apr 2020","BS6: Maruti stops making diesels"],["2020","Tata Nexon EV starts the mass-market EV era"],["2022–25","Strong hybrids (Hyryder, Grand Vitara, Hycross, City) take off"],["2025","E20 petrol rolled out nationally"],["FY26","CNG 22% passes diesel 18%; EV 4.3%"],["Aug 2026","EV 7.6%, hybrid 9% amid the fuel shock"]],
 "next": "Forecasts for EVs in 2030 range widely: BloombergNEF expects about 10% of passenger vehicles (621,000 units), CRISIL's base case was 15–17%, and NITI Aayog's target is 30%. Hybrids should keep growing, helped by CAFE III credits from April 2027. Diesel survives in big SUVs; CNG is limited by boot space and station networks. The 2030 bar is an illustrative mix built around BNEF's 10%.",
 "scenarios": [["EV surge","EV 15–20%","Cheaper batteries, more chargers and high fuel prices"],["Base","EV ~10%, hybrids ~18%","BNEF view: steady, not explosive, electrification"],["Slow","EV ~6%","Fuel prices ease, charging stays patchy, resale fears persist"]],
 "watch": ["Monthly EV share (FADA)", "Battery and EV prices under ₹15 lakh", "CAFE III from April 2027", "Fast-charger rollout on highways"],
 "links": {"segs": ["ev"], "text": "Long-term reviewers flag EV highway range (Curvv EV) and charging times (XEV 9e)."},
 "sources": [S("Team-BHP: CNG widens gap over diesel in FY26","https://www.team-bhp.com/news/cng-widens-gap-over-diesel-fy26-share-rises-22"),S("Cartoq: CNG overtakes diesel; EVs and hybrids grow","https://www.cartoq.com/car-news/cng-overtakes-diesel-indian-passenger-vehicle-market-fy2026/"),S("Vahanbazaar: diesel near 58% in FY13","https://vahanbazaar.in/news/cng-surges-past-diesel-fy2026-one-in-four-cars"),S("Autopunditz: August 2026 fuel mix","https://www.autopunditz.com/post/petrol-cars-lose-no1-spot-india-cng-hybrid-ev-share-august-2026"),S("Business Standard: BNEF, India to miss 2030 EV targets","https://www.business-standard.com/industry/news/india-ev-adoption-2030-targets-bloombergnef-electric-vehicles-report-126112300675_1.html"),S("ADB paper citing CRISIL 2030 EV penetration","https://www.adb.org/sites/default/files/publication/945841/sawp-099-electric-vehicle-financing-india.pdf")]
},
{
 "id": "safety", "title": "From zero stars to five",
 "deck": "Crash tests and rules made Indian cars much safer, and much more expensive. The sub-₹5 lakh car all but disappeared.",
 "hero": [["0 stars", "for five popular Indian cars in Global NCAP's first tests (2014)"], ["33.5% → 0.4%", "share of cars priced under ₹5 lakh, FY16 to FY24"], ["2023", "India's own crash-test programme, Bharat NCAP, begins"]],
 "chart": {"type": "bars", "title": "Share of new cars priced under ₹5 lakh, %", "unit": "%",
   "data": [["FY16", 33.5, 0], ["FY24", 0.4, 0]]},
 "then": "In 2014 Global NCAP crash-tested five of India's best-selling cars, including the Alto 800 and Nano; all scored zero stars for adult protection. Airbags and ABS were optional extras on most small cars.",
 "now": "Rules came in quick succession: crash-test norms for new models (2017), ABS and a driver airbag (2019), BS6 emissions (2020), dual front airbags (2022) and Bharat NCAP (2023). Five-star ratings became a selling point (the Victoris launched with two), and ADAS arrived in mid-size SUVs. The cost showed up in prices: cars under ₹5 lakh went from a third of the market in FY16 to almost nothing by FY24, until GST 2.0 brought a few back.",
 "timeline": [["2014","Global NCAP: five Indian cars score zero stars"],["Oct 2017","Offset and side crash tests required for new models"],["Apr 2019","ABS mandatory"],["Jul 2019","Driver airbag, speed alert and seatbelt reminder mandatory"],["Apr 2020","BS6 emissions: India skips BS5"],["Jan 2022","Dual front airbags mandatory"],["Apr 2023","Real-driving emissions (BS6 phase 2)"],["Oct 2023","Bharat NCAP crash tests begin"],["Apr 2027","CAFE III fuel-efficiency norms"]],
 "next": "Expect ADAS and six airbags to become normal in ₹10–15 lakh cars, stricter Bharat NCAP updates, and CAFE III adding an estimated ₹20,000–30,000 of cost per car, which hurts entry hatchbacks most. Safety will keep pushing the cheapest new car price up even as tax cuts push it down.",
 "scenarios": [["Fast","Six airbags and basic ADAS mandated","More regulation; entry prices rise again"],["Base","Market-led","Five-star ratings and ADAS spread through competition"],["Slow","Rules paused for affordability","Government protects the small-car revival"]],
 "watch": ["Bharat NCAP results for entry cars", "Any six-airbag mandate", "CAFE III compliance costs"],
 "links": {"segs": ["entry", "hatch"], "text": "MotorOctane scores headlights, ADAS and spare wheels in its comparisons."},
 "sources": [S("Zee News: cars under ₹5 lakh, 33.5% to 0.4%","https://zeenews.india.com/auto/why-are-cars-under-rs-5-lakh-disappearing-spike-in-prices-whos-responsible-2719619.html"),S("Autocar Pro: CAFE III","https://www.autocarpro.in/news/cafe-iii-eases-small-car-burden-through-flatter-target-curve-134989"),S("Business Standard: CAFE norms and the small-car debate","https://www.business-standard.com/industry/auto/proposed-new-cafe-norms-spark-a-big-vs-small-car-debate-in-india-125112401333_1.html"),S("Autocar India: Victoris review (two 5-star ratings)","https://www.youtube.com/watch?v=7FIvX3Jgnig")]
},
{
 "id": "wallet", "title": "Two Indias: luxury cars and used cars",
 "deck": "As new cars got pricier, more Indians bought used ones. At the top end, luxury sales hit records.",
 "hero": [["1.4", "used cars sold for every new car (FY25)"], ["~48k", "luxury cars a year (Mercedes 19.4k + BMW 17.3k in FY26, about 3/4 of the segment)"], ["~1%", "luxury share of all cars sold"]],
 "chart": {"type": "pairs", "title": "Used vs new cars sold a year, million units", "unit": "M", "keys": ["New", "Used"],
   "rows": [["FY25", [4.30, 5.9], 0], ["2030–31", [6.3, 9.7], "fc"]]},
 "then": "In the 2000s a car was a one-time purchase, often a Maruti kept for a decade. Used cars changed hands informally, and luxury brands sold a few thousand a year.",
 "now": "New cars got pricier (rules, features, SUVs) faster than incomes, so first-time buyers turned to used cars: about 5.9 million a year in FY25, 1.4 for every new car, with an average price of about ₹5 lakh. At the other end, Mercedes and BMW each sell 17–19 thousand a year, luxury volumes set records in 2023–25, and BMW overtook Mercedes in retail in H1 2026. GST 2.0 cut the top rate on large cars to a flat 40%.",
 "timeline": [["2009","Tata Nano tries to make a new car cost ₹1 lakh"],["2018","Luxury sales reach a pre-Covid peak"],["2023","Luxury sales hit a record"],["FY25","5.9M used cars vs 4.3M new: ratio 1.4"],["Sep 2025","GST 2.0: small cars 18%, large cars a flat 40%"],["FY26","Mercedes 19,363, BMW 17,301"],["H1 2026","BMW overtakes Mercedes in retail registrations"]],
 "next": "Used cars should reach about 9.5–10 million a year by 2030–31, a ratio of 1.7–1.9 used per new car, with average used prices rising towards ₹6.5–7 lakh. Luxury keeps growing from a small base, increasingly electric, and trade deals may cut import duties on some imported models.",
 "scenarios": [["Used-car boom","Ratio ~1.9","New-car prices keep outrunning incomes"],["Base","Ratio ~1.7","Organised dealers and loans grow the used market steadily"],["New-car revival","Ratio ~1.5","GST cuts and cheaper EVs bring buyers back to new"]],
 "watch": ["Used-car loan growth", "Luxury EV share", "Import-duty changes from trade deals"],
 "links": {"segs": ["entry", "lux1", "lux2"], "text": "Biturbo's salary rule (EMI ≤ 15% of income) is on the What can I afford tab."},
 "sources": [S("Indian Blue Book via Poonawalla Fincorp: used-to-new ratio 1.4","https://poonawallafincorp.com/blogs/pre-owned-car-loan/major-growth-of-used-car-market-in-india"),S("S&P Global: used cars 9.5M by 2030","https://aftermarketinsight.spglobal.com/news/4903/indias-pre-owned-car-market-projected-to-grow-to-95-million-units-by-2030-study"),S("Autocar India: used cars 10M by FY31 (Redseer)","https://www.autocarindia.com/car-news/indias-used-car-market-to-reach-10-million-units-by-fy31-redseer-report-439745"),S("Autocar India: FY26 luxury car sales","https://www.autocarindia.com/industry/bmw-surpasses-mercedes-benz-in-q4-fy2026-luxury-car-sales-439398"),S("AckoDrive: BMW passes Mercedes in H1 2026","https://ackodrive.com/news/bmw-surpasses-mercedes-in-indian-luxury-car-sales-during-h1-2026/"),S("India Briefing: GST reform and car prices","https://www.india-briefing.com/news/india-gst-reform-makes-automobiles-cheaper-39856.html")]
},
]
pathlib.Path("data/stories.json").write_text(json.dumps({"stories": stories}, ensure_ascii=False, indent=1))
print(len(stories), "stories")
