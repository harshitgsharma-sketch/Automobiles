"""Build data/cars.json for the dashboard.

Source of truth for the segment ladder. Prices come from knowledge/research/data/prices.csv: approximate
starting ex-showroom prices in lakh rupees, each with a source and an as-of date. quality "listing" (p="l") =
seen in a listing or launch report; "estimate" (p="e") = no current listing found; treat as indicative only.
A price older than STALE_DAYS is flagged (price_stale) and printed at the end of the build.
Reviewer verdicts mirror knowledge/cars/*.md and knowledge/channels/*.md.
Run: python3 scripts/build_data.py
"""
import csv, json, os, pathlib, datetime

CH = {
 "MO": {"name": "MotorOctane", "handle": "motoroctane", "file": "knowledge/channels/motoroctane.md",
        "style": "Hinglish checklist 'MAHA comparisons' scoring 70+ tests; practicality and value first.",
        "weighs": ["Value for money", "Rear-seat space for three", "Ease of entry for elderly", "Features", "Boot (CNG tanks)"],
        "bias": "Every long video ends with a pitch for its paid car-consultancy calls; car-loan link in descriptions. Rarely negative.",
        "subs": "5.31M", "videos": "~4.3K", "read": 9},
 "BT": {"name": "Biturbo Media", "handle": "Biturbomedia", "file": "knowledge/channels/biturbomedia.md",
        "style": "Hindi 'decode' and 'I ranked' videos; ten-year ownership view.",
        "weighs": ["Engine reliability", "Service quality (Toyota > Honda > Hyundai ≈ Maruti > Renault ≈ Skoda > Tata)", "Avoids GDI turbo-petrols long term", "Running cost vs income"],
        "bias": "Strong reliability prior marks Tata and Skoda-VW down whatever the car. Sells a course; one ad for global investing, one for bonds.",
        "subs": "738K", "videos": "~300", "read": 7},
 "AC": {"name": "Autocar India", "handle": "autocarindia1", "file": "knowledge/channels/autocarindia1.md",
        "style": "English magazine road tests, group tests and long-term fleet.",
        "weighs": ["Refinement and NVH", "Driving dynamics", "Cabin quality", "Real fuel economy (long termers)"],
        "bias": "First drives come from manufacturer events, often before prices; verdicts hedge on introductory pricing.",
        "subs": "2.56M", "videos": "~6.6K", "read": 10},
 "EG": {"name": "EV Gyan", "handle": "EVGYANN", "file": "knowledge/channels/evgyann.md",
        "style": "Hindi EV-only channel: drive reviews, owner long-term interviews, weekly EV news.",
        "weighs": ["Value for money per km of range", "Real range and charging", "Owner-reported problems", "Brand service (flags Tata)"],
        "bias": "Enthusiastic about almost every EV it drives; owner interviews are where the negatives come out. Few skip verdicts.",
        "subs": "411K", "videos": "~1K", "read": 8},
 "GC": {"name": "Gagan Choudhary", "handle": "GaganChoudhary", "file": "knowledge/channels/gaganchoudhary.md",
        "style": "Hindi 'drive impressions' and 'pros and cons' videos across the market, from MPVs to luxury cars.",
        "weighs": ["Value at the asking price", "Reliability and resale (Toyota/Maruti up, Tata down)", "Features against rivals", "Space and comfort for the family"],
        "bias": "Most videos are manufacturer media cars; dashcam and accessory plugs in descriptions. Verdicts are 'depends who you are' more often than skip.",
        "subs": "2.16M", "videos": "~3K", "read": 16},
}

def V(ch, vid, date, verdict, pros="", cons=""):
    return {"ch": ch, "vid": vid, "date": date, "v": verdict, "pros": pros, "cons": cons}

# Prices live in knowledge/research/data/prices.csv (one sourced, dated 'from' price per model; see REFRESH.md).
STALE_DAYS = 60  # a price checked longer ago than this is flagged on the site and in the build output
TODAY = datetime.date.fromisoformat(os.environ.get("BUILD_DATE", datetime.date.today().isoformat()))
PRICES = {r["model_id"]: r for r in csv.DictReader(open("knowledge/research/data/prices.csv", encoding="utf-8"))}

def price_age(r, today=None):
    return ((today or TODAY) - datetime.date.fromisoformat(r["as_of"])).days

# (id, name, segment, fuels, verdicts, note); price fields come from prices.csv
M = []
def m(id, name, seg, fuels, verdicts=(), note=""):
    r = PRICES[id]
    assert r["source_url"] or r["source_note"], ("price without a source", id)
    age = price_age(r)
    M.append({"id": id, "name": name, "seg": seg, "from": float(r["from_lakh"]), "p": "l" if r["quality"] == "listing" else "e",
              "price_as_of": r["as_of"], "price_src": r["source_url"], "price_age_days": age, "price_stale": age > STALE_DAYS,
              "fuels": fuels, "verdicts": list(verdicts), "note": note})

# 1 Entry hatchbacks
m("spresso","Maruti S-Presso","entry",["Petrol","CNG"])
m("altok10","Maruti Alto K10","entry",["Petrol","CNG"],[V("BT","1TVJcf1ewfk","2026-06","#1 most dependable small car for 10 years","ultimate small car, tough plastics","")])
m("kwid","Renault Kwid","entry",["Petrol"],[V("BT","1TVJcf1ewfk","2026-06","Left out: weaker long-term reputation","","long-term reputation")])
m("tiago","Tata Tiago","entry",["Petrol","CNG"],[V("BT","1TVJcf1ewfk","2026-06","#3 most dependable small car","engine has no major complaints","")])
m("celerio","Maruti Celerio","entry",["Petrol","CNG"])
m("wagonr","Maruti Wagon R","entry",["Petrol","CNG"],[V("BT","1TVJcf1ewfk","2026-06","#2 most dependable small car","solid fundamentals","")],"Among the top three sellers of 2026 (Focus2move YTD Oct).")
# 2 Premium / B-segment hatchbacks
m("citroenc3","Citroën C3","hatch",["Petrol"])
m("grandi10","Hyundai Grand i10 Nios","hatch",["Petrol","CNG"],[V("BT","1TVJcf1ewfk","2026-06","#2 dependable hatchback","Hyundai service rated above Maruti","")])
m("swift","Maruti Swift","hatch",["Petrol","CNG"],[V("BT","1TVJcf1ewfk","2026-06","#1 dependable hatchback","Maruti predictability","body strength a touch behind i10"),V("BT","NCjp0b-TYO8","2026-11","Pick for ₹50–75k monthly income (base variant)","bigger than most hatchbacks, entry-level running cost, fun","")])
m("baleno","Maruti Baleno (2026 facelift)","hatch",["Petrol","CNG"],[V("AC","O384UwOzkNs","2026-10","The go-to premium hatchback; update makes it sweeter","space, comfort, features, safety kit, Maruti peace of mind","3-cylinder lacks some pep; AMT not smooth"),V("BT","NCjp0b-TYO8","2026-11","Pick for ₹75k–1L monthly income (Delta)","big yet very frugal","")],"Top-5 seller in 2026.")
m("i20","Hyundai i20","hatch",["Petrol"])
m("altroz","Tata Altroz","hatch",["Petrol","Diesel","CNG"])
m("glanza","Toyota Glanza","hatch",["Petrol","CNG"],[V("BT","1TVJcf1ewfk","2026-06","#1 dependable B2 hatchback","Toyota service quality (best in India)","")])
# 3 Compact sedans
m("aura","Hyundai Aura","sedan4m",["Petrol","CNG"])
m("dzire","Maruti Dzire","sedan4m",["Petrol","CNG"],[V("BT","1TVJcf1ewfk","2026-06","#2 compact sedan, 'one of the best picks'","Maruti did a very good job on the new Dzire","")],"India's best-selling car of 2026 so far (Autopunditz, Jan–Sep dispatches).")
m("amaze","Honda Amaze","sedan4m",["Petrol"],[V("BT","1TVJcf1ewfk","2026-06","#1 compact sedan for the long term","CVT reliable long term, Honda service",""),V("BT","NCjp0b-TYO8","2026-11","Pick for ₹1–1.5L monthly income (VX)","refined NA engine, low surprises","bouncy at highway speed, ~12 km/l city")])
# 4 Micro SUVs and crossovers
m("punch","Tata Punch","micro",["Petrol","CNG"],[],"Second best-selling car of 2026 YTD (Focus2move).")
m("magnite","Nissan Magnite","micro",["Petrol","CNG"])
m("exter","Hyundai Exter","micro",["Petrol","CNG"],[V("BT","1TVJcf1ewfk","2026-06","#3 dependable small car","Hyundai service","")])
m("kiger","Renault Kiger","micro",["Petrol"])
m("taisor","Toyota Taisor","micro",["Petrol","CNG"])
m("fronx","Maruti Fronx","micro",["Petrol","CNG"])
# 5 Sub-4m compact SUVs
m("kylaq","Skoda Kylaq","csuv",["Petrol"],[V("AC","eHhFbfwYADo","2026-03","Most fun compact SUV to drive","sharp handling, engine-gearbox, price","tight for three at the back, no ADAS"),V("BT","1TVJcf1ewfk","2026-06","#3 dependable compact SUV despite GDI","","GDI engine long-term risk")])
m("venue","Hyundai Venue (new)","csuv",["Petrol","Diesel"],[V("AC","eHhFbfwYADo","2026-03","Pick of the compact SUVs","does everything well, rear room now on par, tech","pricier"),V("MO","6Gre7JVfCdA","2026-06","A good proposition","","")])
m("sonet","Kia Sonet","csuv",["Petrol","Diesel"])
m("nexon","Tata Nexon","csuv",["Petrol","Diesel","CNG"],[V("MO","6Gre7JVfCdA","2026-06","Best value for money in the class","value, three-abreast rear","tall to step into")])
m("brezza","Maruti Brezza (2026 facelift)","csuv",["Petrol","CNG"],[V("BT","1TVJcf1ewfk","2026-06","#1 most dependable compact SUV","reliable engine, Maruti service",""),V("MO","6Gre7JVfCdA","2026-06","Doesn't stand out now; wait for the update","","CNG tank eats the boot"),V("BT","NCjp0b-TYO8","2026-11","Pick for ₹1–1.5L income (ZXi CNG)","18–20 km/kg, low service cost","")],"Facelift launched 24 Jul 2026 with under-body CNG and a new turbo-petrol; the June 2026 verdicts are on the older car.")
m("xuv3xo","Mahindra XUV 3XO","csuv",["Petrol","Diesel","CNG"],[V("AC","eHhFbfwYADo","2026-03","Well-rounded package","best performance, ride and handling, roomy, tough","dated interior, no ventilated seats"),V("MO","6Gre7JVfCdA","2026-06","RevX A variant is good value","wide, easy to get in","")])
m("syros","Kia Syros","csuv",["Petrol","Diesel"],[V("AC","eHhFbfwYADo","2026-03","Roomiest, best cabin","space, quality, rear ventilation","expensive, polarising looks"),V("MO","6Gre7JVfCdA","2026-06","A very good choice","","")])
# 6 Mid-size sedans
m("slavia","Skoda Slavia","sedan",["Petrol"],[V("BT","1TVJcf1ewfk","2026-06","Skipped for long-term ownership","","GDI turbo engines"),V("MO","CV0NbEyvIEw","2026-10","#4 in top 5 under ₹20L (with Virtus)","","")])
m("virtus","Volkswagen Virtus","sedan",["Petrol"],[V("BT","1TVJcf1ewfk","2026-06","Skipped for long-term ownership","","GDI turbo engines")])
m("verna","Hyundai Verna","sedan",["Petrol"],[V("BT","1TVJcf1ewfk","2026-06","Recommended for the long term","reliable NA engine","")])
m("city","Honda City (2026 facelift)","sedan",["Petrol","Hybrid"],[V("MO","n_aPq-yxyVM","2026-10","#1 in top 5 under ₹15L","","" ),V("BT","1TVJcf1ewfk","2026-06","Recommended for the long term","reliable NA engine, Honda service","")])
# 7 Mid-size SUVs
m("duster","Renault Duster (new)","msuv",["Petrol","Hybrid"],[V("MO","MqouZVi_Osg","2026-10","#2 on total score of 8","",""),V("BT","uvef6HRk2MQ","2026-04","Not a Creta killer, but something bigger","dynamics, butch design, manual on top variant","rear seat slightly tight"),V("BT","NCjp0b-TYO8","2026-11","Pick for ₹1.5–2L income (1.3 turbo)","","turbo less predictable long term")])
m("curvv","Tata Curvv","msuv",["Petrol","Diesel"])
m("victoris","Maruti Victoris","msuv",["Petrol","CNG","Hybrid"],[V("AC","7FIvX3Jgnig","2025-12","A sensible Grand Vitara in a new suit","price, efficiency, features, 5-star safety","weak engine, carried-over switchgear"),V("AC","mXidGHkxeZc","2026-05","Long term: dependable, fuss-free","comfort, ride","underpowered; 13.7 km/l highway, 8.9 city; fuel gauge failed"),V("BT","1TVJcf1ewfk","2026-06","#3 most dependable C-SUV","cabin better than Grand Vitara","")])
m("creta","Hyundai Creta","msuv",["Petrol","Diesel"],[V("AC","-zxqBNRZrsI","2026-04","Loses narrowly to the Sierra","better to drive, N Line manual","less space and presence"),V("AC","SdOEiO6PKAs","2025-12","Long term: trouble-free, 'continues to rule'","comfort, 10–11 km/l","small UX annoyances"),V("MO","CV0NbEyvIEw","2026-10","#5 under ₹20L (used to top the list)","","ageing vs new rivals")])
m("seltos","Kia Seltos (2nd gen)","msuv",["Petrol","Diesel"],[V("MO","MqouZVi_Osg","2026-10","Best value of 8 mid-size SUVs","value, interior quality",""),V("BT","iAzdfstdxs8","2026-06","Makes the most sense for most people","top-scoring engines, all-round",""),V("AC","dwlskRKYd18","2026-01","Builds on a winning formula","much better ride, bigger, well-tuned ADAS","not revolutionary; lost HUD and purifier")])
m("grandvitara","Maruti Grand Vitara","msuv",["Petrol","CNG","Hybrid"],[V("GC","C5xrkMlSZ9E","2024-12","Wins on reliability and resale","reliability, low maintenance, resale","")],"The only top-25 seller with lower sales than last year (Focus2move, YTD Oct 2026).")
m("hyryder","Toyota Hyryder","msuv",["Petrol","CNG","Hybrid"],[V("BT","1TVJcf1ewfk","2026-06","#1 most dependable C-SUV","Toyota service, proven hybrid","not for fast driving"),V("MO","MqouZVi_Osg","2026-10","Last of 8 on total score","","")])
m("kushaq","Skoda Kushaq (2026 facelift)","msuv",["Petrol"])
m("taigun","Volkswagen Taigun","msuv",["Petrol"])
m("sierra","Tata Sierra","msuv",["Petrol","Diesel"],[V("MO","MqouZVi_Osg","2026-10","Wins the 8-car test on total score","space, wheelbase, features",""),V("AC","-zxqBNRZrsI","2026-04","'Tata has finally beaten the segment champ'","space, presence, comfort, headroom","quality issues on early cars"),V("BT","4u0jMB1uE9A","2026-01","Can become the segment leader","strong turbo, presence, high seat","mileage glitch; NA engine issues; Tata service last")],"Crossed 20,000 deliveries (GoDigit).")
m("elevate","Honda Elevate (2026 facelift)","msuv",["Petrol"],[V("MO","CV0NbEyvIEw","2026-10","#1 in top 5 under ₹20L","more features after facelift","lowest value score in the 8-car test"),V("BT","1TVJcf1ewfk","2026-06","#2 most dependable C-SUV","engine reliability, Honda service",""),V("AC","esSG1CF66GE","2026-11","Still good; for no-nonsense buyers","superbly engineered, excellent engine","NVH not fully fixed")])
# 8 MPVs
m("triber","Renault Triber","mpv",["Petrol"],[V("GC","O62YnhdqQk8","2026-09","Turbo is a useful update, but late","new turbo-petrol","came late")])
m("ertiga","Maruti Ertiga","mpv",["Petrol","CNG"],[],"Top-5 seller in 2026; 3-star Global NCAP.")
m("rumion","Toyota Rumion","mpv",["Petrol","CNG"])
m("carens","Kia Carens / Carens Clavis","mpv",["Petrol","Diesel"],[V("GC","bmChhYMJvmg","2025-01","Features-loaded: buy it now","features, big doors","")])
m("xl6","Maruti XL6","mpv",["Petrol","CNG"],[V("GC","2CysyY5DnAA","2022-12","Better than before; still needs features","light clutch, efficiency","needs a standout feature over the Ertiga")])
m("hycross","Toyota Innova Hycross","mpv",["Petrol","Hybrid"],[V("MO","L1u1xbwUvts","2026-05","Third of three: less cabin insulation","widest second row",""),V("BT","1TVJcf1ewfk","2026-06","Most dependable MPV","proven hybrid, Toyota service",""),V("GC","EwDKMiK1jXg","2023-12","Better pick than the Invicto for most","badge, service, full features","")],"5-star Bharat NCAP.")
m("invicto","Maruti Invicto","mpv",["Hybrid"],[V("GC","EwDKMiK1jXg","2023-12","Only if you want it cheaper and sooner","same Toyota-built car as the Hycross","fewer features; most buyers better off with the Hycross")])
# 9 Three-row and large SUVs
m("safari","Tata Safari","lsuv",["Petrol","Diesel"],[V("MO","L1u1xbwUvts","2026-05","Pick if you want petrol","'perfect petrol engine', good efficiency",""),V("GC","6YF343TXPqE","2025-12","Attractive mix of features and price","road presence, comfort, space","electronics and ergonomics niggles")],"5-star Bharat NCAP.")
m("scorpion","Mahindra Scorpio N","lsuv",["Petrol","Diesel"])
m("xuv7xo","Mahindra XUV 7XO","lsuv",["Petrol","Diesel"],[V("MO","L1u1xbwUvts","2026-05","Diesel leader: refinement, handling, insulation","ADAS, high-speed stability","thin space-saver spare")],"XUV700 facelift, launched 5 Jan 2026.")
m("harrier","Tata Harrier","lsuv",["Petrol","Diesel"],[V("GC","6YF343TXPqE","2025-12","Attractive mix of features and price","road presence, comfort, space","electronics and ergonomics niggles")])
m("hector","MG Hector","lsuv",["Petrol","Diesel"])
m("alcazar","Hyundai Alcazar","lsuv",["Petrol","Diesel"],[V("GC","2dT8aSi1A34","2024-12","Value for money at its price","space for 6-7","a Creta is enough for 3-4 people")])
# 10 Off-road and ladder-frame
m("thar","Mahindra Thar (3-door)","offroad",["Petrol","Diesel"])
m("jimny","Maruti Jimny","offroad",["Petrol"])
m("tharroxx","Mahindra Thar Roxx","offroad",["Petrol","Diesel"],[V("MO","CV0NbEyvIEw","2026-10","#3 in top 5 under ₹20L (MX3)","fun to drive","")])
m("gurkha","Force Gurkha","offroad",["Diesel"])
m("hilux","Toyota Hilux (new)","offroad",["Diesel"],[V("AC","ijFIZHdoik8","2026-08","Tough as nails pick-up in an all-new avatar","","")])
m("fortuner","Toyota Fortuner","offroad",["Petrol","Diesel"],[V("GC","2EGes1Qzo0A","2025-12","Overpriced, but there is no alternative","reliability","'not worth Rs 30 lakh', sold at 50")])
m("gloster","MG Gloster","offroad",["Diesel"])
# 11 EVs
m("tiagoev","Tata Tiago EV","ev",["EV"],[V("EG","SJS85_Qw6QQ","2025-12","Owner, 11 months: good first EV","low running cost, no software lag","small for highway families; owner says buy bigger if EV is your only car")])
m("cometev","MG Comet EV","ev",["EV"],[V("EG","i1-CUC3gQLo","2024-12","Depends: a city second car only","easy to park, cheap to run","not for highways or families")])
m("punchev","Tata Punch EV","ev",["EV"],[V("EG","zU-R65Pur40","2026-02","Most value-for-money Tata EV so far","faster charging, updated cabin, price","Tata service still needs to improve")])
m("nexonev","Tata Nexon EV","ev",["EV"])
m("windsor","MG Windsor EV","ev",["EV"],[V("EG","P09SxDddjC0","2025-12","Owner: no big concerns, one scare","space, screen fixed by update","camera ADAS braked unexpectedly; suspension so-so")])
m("evitara","Maruti e Vitara","ev",["EV"])
m("curvvev","Tata Curvv EV","ev",["EV"],[V("AC","oZ0d5PGVakg","2026-04","Long term: easy in the city, not trouble-free","360 camera, wades floods","highway range below expectations; power dead zone"),V("EG","aPB9TnGehrk","2025-12","Owner long term: 9 out of 10","comfortable on long drives, zero lag","app glitches; rear room for tall people")])
m("cretaev","Hyundai Creta Electric","ev",["EV"])
m("sierraev","Tata Sierra EV","ev",["EV"],[V("EG","f6SrEBAfSKc","2026-08","Top choice in its segment","rear comfort, range, route planner","")])
m("be6","Mahindra BE 6","ev",["EV"],[V("EG","LDJgqi9TVAg","2024-12","A turning point for Indian EVs","performance, handling, looks","door did not shut well; some fit and finish")])
m("harrierev","Tata Harrier EV","ev",["EV"],[V("MO","c8B9wN_eKEU","2026-04","Owner: 'very happy', would recommend","power, cabin tech","")])
m("xev9e","Mahindra XEV 9e","ev",["EV"],[V("MO","VvPwNjdSZSs","2026-08","10,000 km: good with caveats","highway stability, adaptive suspension","paint quality, ~1h25 fast charge, steering controls"),V("EG","TN2vLTQAujY","2025-12","Mahindra 'killed it' on price","performance for the price","beta software glitches on the drive")])
# 12 Entry luxury
m("q3","Audi Q3","lux1",["Petrol"],[V("GC","eiwn8uZJsc8","2026-10","Good, engine has the edge","engine","needed a couple of standout features")])
m("kodiaq","Skoda Kodiaq","lux1",["Petrol"],[V("GC","CkiSpqE_XEA","2026-06","RS: excellent, for people who get it","fun to drive","fuel cost; Skoda badge at this price")])
m("a4","Audi A4","lux1",["Petrol"])
m("camry","Toyota Camry","lux1",["Hybrid"],[V("AC","GnhtS07b6Qo","2025-12","'A Lexus for less'","","")])
m("gla","Mercedes-Benz GLA","lux1",["Petrol","Diesel"],[V("AC","OXUzH_V2r8c","2024","Easier sell than the X1 for most","quicker, more fun","louder engine, firm ride")])
m("x1","BMW X1","lux1",["Petrol","Diesel","EV"],[V("AC","OXUzH_V2r8c","2024","Rich interior, but 150 hp and no AWD","SUV stance, cabin, refinement","low power for the price")])
m("cclass","Mercedes-Benz C-Class","lux1",["Petrol","Diesel"])
m("3series","BMW 3 Series LWB","lux1",["Petrol","Diesel"])
m("a6","Audi A6","lux1",["Petrol"])
m("q5","Audi Q5","lux1",["Petrol"],[V("GC","Ydj0NKHk3XU","2025-12","Most advanced car in its segment","technology, loaded","India spec unclear at the time")])
# 13 Luxury
m("x3","BMW X3","lux2",["Petrol","Diesel"])
m("5series","BMW 5 Series LWB","lux2",["Petrol"])
m("glc","Mercedes-Benz GLC","lux2",["Petrol","Diesel"])
m("eclass","Mercedes-Benz E-Class LWB","lux2",["Petrol","Diesel"],[V("GC","F9r69IaxZXs","2024-12","A lovely car, even the base variant","proven, long-lasting","buyers drifting to SUVs")])
m("velar","Range Rover Velar","lux2",["Petrol","Diesel"])
m("q7","Audi Q7","lux2",["Petrol"])
m("x5","BMW X5","lux2",["Petrol","Diesel"])
m("defender","Land Rover Defender","lux2",["Petrol","Diesel"],[V("BT","VKPc1pawi5A","2025-12","'A little overhyped' (status buyers), still very capable","capability, brand","")],"Sold 1,000+ units in 2024 above ₹1 crore (Biturbo).")
m("gle","Mercedes-Benz GLE","lux2",["Petrol","Diesel"])
m("cayenne","Porsche Cayenne","lux2",["Petrol","Hybrid"])
m("rrsport","Range Rover Sport","lux2",["Petrol","Diesel"])
# 14 Flagship luxury
m("x7","BMW X7","lux3",["Petrol","Diesel"])
m("gls","Mercedes-Benz GLS","lux3",["Petrol","Diesel"],[V("GC","g8j5TvKlWtI","2024-12","Brand and reliability, but light on features","brand value, reliability, low upkeep","missing HUD, seat massage, sunshades")])
m("7series","BMW 7 Series","lux3",["Petrol","EV"],[V("GC","O1MKB2qO7Mg","2026-12","All about smoothness, not driving fun","smoothness","less enjoyable to drive than rivals")])
m("911","Porsche 911","lux3",["Petrol"])
m("sclass","Mercedes-Benz S-Class","lux3",["Petrol","Diesel"])
m("rangerover","Range Rover","lux3",["Petrol","Diesel"])
m("maybachs","Mercedes-Maybach S-Class","lux3",["Petrol"])
m("lx","Lexus LX","lux3",["Petrol"])
# 15 Ultra-luxury and supercars
m("roma","Ferrari (entry: Roma / Amalfi)","ultra",["Petrol"])
m("urus","Lamborghini Urus","ultra",["Petrol","Hybrid"])
m("bentayga","Bentley Bentayga","ultra",["Petrol","Hybrid"])
m("temerario","Lamborghini Temerario","ultra",["Hybrid"])
m("sf90","Ferrari SF90 Stradale","ultra",["Hybrid"])
m("revuelto","Lamborghini Revuelto","ultra",["Hybrid"])
m("cullinan","Rolls-Royce Cullinan","ultra",["Petrol"])

SEG = [
 ("entry","Entry hatchbacks","Under ₹6.5 lakh","First cars and city runabouts. CNG versions keep running costs lowest.",
   ["Biturbo: buy new only above ~₹50k/month income; below that, a ₹2–3 lakh used CNG car.","Maruti dominates; Tiago is the non-Maruti pick for dependability."]),
 ("hatch","Premium hatchbacks","₹5–10 lakh","More space and features than entry hatches; Baleno and Swift are perennial top sellers.",
   ["Autocar: Baleno is the go-to choice after the 2026 update.","Biturbo: Swift (hatch) and Glanza (B2, Toyota service) for 10-year ownership."]),
 ("sedan4m","Compact sedans","₹6–10 lakh","Sub-4-metre sedans with big boots; the Dzire is India's best-selling car of 2026.",
   ["Biturbo ranks the Amaze CVT above the Dzire for the long term."]),
 ("micro","Micro SUVs and crossovers","₹5.5–13 lakh","SUV styling and ground clearance at hatchback prices.",
   ["The Punch is the No. 2 seller of 2026."]),
 ("csuv","Compact SUVs (sub-4 m)","₹7.5–15 lakh","India's largest segment, with the most choice and the least reviewer agreement.",
   ["No consensus: MotorOctane says Nexon (value), Autocar says Venue (all-round), Biturbo says Brezza (dependability).","Kylaq is the most fun; Syros the roomiest."]),
 ("sedan","Mid-size sedans","₹10–21 lakh","City, Verna, Slavia, Virtus: better to drive and quieter than equivalent SUVs.",
   ["Biturbo recommends City and Verna only; Slavia/Virtus skipped for GDI engines."]),
 ("msuv","Mid-size SUVs","₹10–20 lakh","The most contested segment of 2026: new Sierra, Seltos, Victoris, Duster and an updated Elevate against the Creta.",
   ["Consensus all-rounder: Seltos.","Sierra wins comparisons; ownership (service, NA engine) is the open question.","Hyryder: last on features, first on dependability."]),
 ("mpv","MPVs","₹6–30 lakh","People movers from the Triber to the Innova Hycross.",
   ["Biturbo: Hycross is the most dependable MPV."]),
 ("lsuv","Three-row and large SUVs","₹13–27 lakh","Monocoque 7-seaters and big five-seaters.",
   ["MotorOctane: Safari if petrol, XUV 7XO if diesel."]),
 ("offroad","Off-roaders and ladder-frame SUVs","₹10–45 lakh","Body-on-frame 4x4s from the Thar to the Fortuner.",
   ["Biturbo: the Sierra suits some ladder-frame buyers who only want the high seat, with a better ride."]),
 ("ev","Electric cars","₹7–30 lakh","Mainstream EVs across segments; Tata and Mahindra lead.",
   ["Biturbo: an EV makes most sense as a city or second car; watch the 'financial traps'.","Long-term reports flag highway range (Curvv EV) and fast-charge times (XEV 9e)."]),
 ("lux1","Entry luxury","₹44–70 lakh","First luxury badge: X1, GLA, Q3, A4, 3 Series, plus Camry and Kodiaq as premium alternatives.",
   ["Autocar: GLA is the easier sell over the X1 for most buyers."]),
 ("lux2","Luxury","₹70 lakh–1.5 crore","Executive sedans and mid-size luxury SUVs.",
   ["Biturbo: the Defender is 'a little overhyped'."]),
 ("lux3","Flagship luxury","₹1.25–3 crore","Full-size luxury SUVs and limousines.", []),
 ("ultra","Ultra-luxury and supercars","₹4 crore and up","Lamborghini, Ferrari, Bentley, Rolls-Royce. Prices vary by city and options.", []),
]
segs = []
for i,(id,name,band,blurb,notes) in enumerate(SEG):
    segs.append({"id": id, "rank": i+1, "name": name, "band": band, "blurb": blurb, "notes": notes})

SALARY = {
 "video": "NCjp0b-TYO8", "ch": "BT",
 "rules": ["Monthly EMI no more than 15% of take-home income.", "EMI plus fuel, insurance and tyres around 20–25% of income.", "Below ~₹50k a month, skip a new car; a ₹2–3 lakh used CNG car instead."],
 "slabs": [
   {"income": "Under ₹50k", "picks": "Used car, ₹2–3 lakh, CNG"},
   {"income": "₹50k–75k", "picks": "Maruti Swift (base) and other entry CNG hatchbacks"},
   {"income": "₹75k–1 lakh", "picks": "Maruti Baleno Delta (~₹8L on-road) and similar premium hatchbacks"},
   {"income": "₹1–1.5 lakh", "picks": "Brezza ZXi CNG, Honda Amaze VX; or Kylaq, XUV 3XO, Venue, Curvv; an EV as a city or second car"},
   {"income": "₹1.5–2 lakh", "picks": "Renault Duster 1.3 turbo, a mid-size sedan; first turbo cars make sense here"},
 ]}

PRED = []
import csv
with open("knowledge/predictions.csv") as f:
    for r in csv.DictReader(f): PRED.append(r)

# Consensus paragraphs from knowledge/cars/*.md (written by the youtube-channel-insights skill)
import re
KFILE = {"honda-elevate": "elevate", "hyundai-creta": "creta", "hyundai-venue": "venue", "kia-seltos": "seltos", "kia-syros": "syros",
         "mahindra-xuv-3xo": "xuv3xo", "maruti-brezza": "brezza", "maruti-victoris": "victoris", "renault-duster": "duster",
         "skoda-kylaq": "kylaq", "tata-nexon": "nexon", "tata-sierra": "sierra", "toyota-hyryder": "hyryder",
         "maruti-grand-vitara": "grandvitara", "renault-triber": "triber", "kia-carens": "carens", "maruti-xl6": "xl6",
         "toyota-innova-hycross": "hycross", "maruti-invicto": "invicto", "tata-safari": "safari", "tata-harrier": "harrier",
         "hyundai-alcazar": "alcazar", "toyota-fortuner": "fortuner", "tata-tiago-ev": "tiagoev", "mg-comet-ev": "cometev",
         "tata-punch-ev": "punchev", "mg-windsor-ev": "windsor", "tata-curvv-ev": "curvvev", "tata-sierra-ev": "sierraev",
         "mahindra-be-6": "be6", "mahindra-xev-9e": "xev9e", "audi-q3": "q3", "skoda-kodiaq": "kodiaq", "audi-q5": "q5",
         "mercedes-benz-e-class-lwb": "eclass", "mercedes-benz-gls": "gls", "bmw-7-series": "7series"}
_ids = {x["id"] for x in M}
for f in sorted(pathlib.Path("knowledge/cars").glob("*.md")):
    mid = KFILE.get(f.stem)
    assert mid in _ids, ("knowledge/cars file with no model id mapping", f.name)
    mm = re.search(r"## Consensus\s*\n(.+?)(\n## |\Z)", f.read_text(), re.S)
    x = next(x for x in M if x["id"] == mid)
    x["consensus"] = " ".join(mm.group(1).split()) if mm else ""
    x["kfile"] = f"knowledge/cars/{f.name}"

out = {"updated": datetime.date.today().isoformat(), "channels": CH, "segments": segs, "models": M, "salary": SALARY, "predictions": PRED,
       "sources": [
   {"t":"Cars24: cheapest cars in India 2026","u":"https://www.cars24.com/article/cheapest-cars-in-india/"},
   {"t":"GoDigit: best SUVs under ₹20 lakh","u":"https://www.godigit.com/car-guides/best-suv-cars-under-20-lakh-in-india"},
   {"t":"Times Bull: compact SUVs under ₹15 lakh 2026","u":"https://www.timesbull.com/auto/best-compact-suvs-under-rs-15-lakh-in-india-2026-nexon-brezza-venue-more-720084.html"},
   {"t":"CarWale: 7-seater cars, December 2026","u":"https://www.carwale.com/new/7-seater-cars/"},
   {"t":"ZigWheels: electric cars in India 2026","u":"https://www.zigwheels.com/newcars/electric-cars"},
   {"t":"Autocar India: 2026 Baleno vs rivals","u":"https://www.autocarindia.com/auto-features/2026-maruti-baleno-vs-rivals-price-specifications-compared-441032"},
   {"t":"Autocar India: 2026 Honda City launched at ₹12 lakh","u":"https://www.autocarindia.com/car-news/2026-honda-city-launched-at-rs-12-lakh-439789"},
   {"t":"Autocar India: Fortuner price","u":"https://www.autocarindia.com/cars/toyota/fortuner/price-in-mumbai"},
   {"t":"carbike360: luxury cars in India 2026","u":"https://www.carbike360.com/cars/best-luxury-cars"},
   {"t":"Fleet Together: premium cars in India","u":"https://fleettogether.com/top-10-premium-cars-in-india-for-luxury-and-comfort/"},
   {"t":"CarDekho: cars above ₹1 crore","u":"https://www.cardekho.com/new-cars+above-1-crore"},
   {"t":"ICICI Lombard: most expensive cars in India","u":"https://www.icicilombard.com/motor-insurance/car-insurance/car-guide/blogs/most-expensive-cars-in-india"},
   {"t":"Focus2move: India best-selling cars 2026","u":"https://www.focus2move.com/india-best-selling-cars/"},
   {"t":"Autopunditz: top 25 selling cars H1 2026","u":"https://www.autopunditz.com/post/top-25-selling-cars-india-h1-2026"},
   {"t":"CarDekho: Creta and Nexon prices, December 2026","u":"https://www.cardekho.com/hyundai/creta"},
   {"t":"Autocar India: Kia Seltos launched at ₹10.99 lakh","u":"https://www.autocarindia.com/car-news/new-kia-seltos-launched-at-rs-1099-lakh-438710"},
   {"t":"DriveSpark: 2026 Brezza launched at ₹7.40 lakh","u":"https://www.drivespark.com/four-wheelers/2026/2026-maruti-suzuki-brezza-facelift-launched-at-rs-7-40-lakh-specs-features-images-087791.html"},
   {"t":"Rushlane: Renault Duster launched at ₹10.49 lakh","u":"https://www.rushlane.com/amp/new-renault-duster-launch-price-rs-10-49-lakh-12542041.html"},
   {"t":"Autocar India: Kushaq facelift at ₹10.69 lakh","u":"https://www.autocarindia.com/car-news-amp/skoda-launches-kushaq-facelift-at-rs-10-69-lakh-439233"},
 ]}
ids = {s["id"] for s in segs}
assert all(x["seg"] in ids for x in M), "unknown segment"
assert len({x["id"] for x in M}) == len(M), "duplicate model id"
pathlib.Path("data/cars.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
assert set(PRICES) == {x["id"] for x in M}, ("prices.csv and the model list differ", set(PRICES) ^ {x["id"] for x in M})
print(len(segs), "segments,", len(M), "models,", sum(len(x["verdicts"]) for x in M), "verdicts")
stale = [x for x in M if x["price_stale"]]
print(f"prices older than {STALE_DAYS} days: {len(stale)}" + (" -> " + ", ".join(x["id"] for x in stale[:20]) if stale else ""))
