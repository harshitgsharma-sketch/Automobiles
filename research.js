// India Car Ladder: research views (Reality check, Cost, Match) and the model-drawer facts.
// Renders data/research.json, built by scripts/build_research.py. Loaded after app.js and uses its helpers.
let RS = null;
const L = x => x == null ? '—' : fmt(x);
const rs0 = n => '₹' + Math.round(n).toLocaleString('en-IN');
const pct = x => (x > 0 ? '' : '') + x + '%';
const CHN = { MO: 'MotorOctane', BT: 'Biturbo Media', AC: 'Autocar India', EG: 'EV Gyan', GC: 'Gagan Choudhary' };
const CHS = Object.keys(CHN);

// ---------- facts shown in the model drawer ----------
function modelFacts(m) {
  if (!RS) return '';
  const out = [];
  const n = RS.ncap[m.id];
  if (n) out.push(`<div class="fact"><b>Bharat NCAP</b><span>${'★'.repeat(n.a)} adult ${n.as}/32 · ${'★'.repeat(n.c)} child ${n.cs}/49</span></div>`);
  else if (m.from < 30) out.push(`<div class="fact"><b>Bharat NCAP</b><span>Not tested. Testing is voluntary and almost every car submitted gets 5 stars, so a missing rating is worth asking about.</span></div>`);
  const tw = RS.twin_of[m.id];
  if (tw) { const t = D.models.find(x => x.id === tw); out.push(`<div class="fact"><b>Badge twin</b><span><button class="lnk" data-m="${t.id}">${esc(t.name)}</button>, same engine and body (${priceHTML(t)})</span></div>`); }
  const eng = RS.engines.filter(e => e.models.includes(m.id));
  eng.forEach(e => out.push(`<div class="fact"><b>Engine family</b><span>${esc(e.name)}, also in ${e.models.filter(x => x !== m.id).map(x => { const o = D.models.find(y => y.id === x); return `<button class="lnk" data-m="${x}">${esc(o.name.replace(/ \(.*\)/, ''))}</button>`; }).join(', ')}. <i>${esc(e.note)}</i></span></div>`));
  const sp = RS.spreads.filter(s => s.id === m.id).sort((a, b) => b.year - a.year)[0];
  if (sp && sp.year === 2026) out.push(`<div class="fact"><b>Variant spread</b><span>${fmt(sp.base)} to ${fmt(sp.top)}: the top variant costs ${sp.x}× the base</span></div>`);
  const mi = RS.mileage.rows.filter(r => m.name.toLowerCase().includes(r.model.toLowerCase().replace(/ \(.*\)/, '').split(' ').slice(-1)[0].toLowerCase()) && r.model.split(' ')[0] === m.name.split(' ')[0]);
  mi.forEach(r => out.push(`<div class="fact"><b>Real mileage</b><span>${esc(r.pt)}: ${r.real} km/l tested vs ${r.claimed} claimed (${r.gap}% short)${r.city ? `, ${r.city} in the city` : ''}</span></div>`));
  const dn = m.name.replace(/ \(.*\)/, '').toLowerCase();
  const dc = RS.discounts.rows.find(r => r.model.toLowerCase() === dn || r.model.toLowerCase() === dn + ' petrol');
  if (dc) out.push(`<div class="fact"><b>December offer</b><span>Up to ${rs0(dc.rs)}${dc.pct ? ` (${dc.pct}% of the starting price)` : ''}, including exchange and scrappage schemes</span></div>`);
  return out.length ? `<h3>Reality check</h3><div class="facts">${out.join('')}</div>` : '';
}

// ---------- small chart helpers ----------
function hbars(rows, opt = {}) { // rows: [{label, v, note, cls}] -> simple accessible bar list
  const max = opt.max || Math.max(...rows.map(r => Math.abs(r.v))) || 1;
  return `<div class="hb">${rows.map(r => `<div class="hbr"><span class="hbl">${r.label}</span><span class="hbt"><i class="${r.cls || ''}" style="width:${Math.max(1.5, Math.abs(r.v) / max * 100)}%"></i></span><span class="hbv">${r.text ?? r.v}</span></div>${r.note ? `<div class="hbn">${r.note}</div>` : ''}`).join('')}</div>`;
}
function scatterNewness(host) {
  const rows = RS.newness.rows, W = host.clientWidth, H = 300, m = { l: 44, r: 16, t: 14, b: 40 };
  const svg = svgEl('svg', { width: W, height: H, role: 'img', 'aria-label': 'MotorOctane rank against model age' }); host.appendChild(svg);
  const xmax = 4.5, X = a => m.l + (W - m.l - m.r) * a / xmax, Y = r => m.t + (H - m.t - m.b) * (r - 1) / 9;
  for (let r = 1; r <= 10; r += 3) { svgEl('line', { x1: m.l, x2: W - m.r, y1: Y(r), y2: Y(r), class: 'grid' }, svg); const t = svgEl('text', { x: m.l - 8, y: Y(r) + 4, 'text-anchor': 'end' }, svg); t.textContent = '#' + r; }
  for (let a = 0; a <= 4; a++) { const t = svgEl('text', { x: X(a), y: H - m.b + 16, 'text-anchor': 'middle' }, svg); t.textContent = a + (a === 1 ? ' yr' : ' yrs'); }
  const xl = svgEl('text', { x: (m.l + W - m.r) / 2, y: H - 4, 'text-anchor': 'middle' }, svg); xl.textContent = 'Years since launch or last major update (Oct 2026)';
  const smax = Math.max(...rows.map(r => r.sales));
  rows.forEach(r => {
    const rad = 4 + 12 * Math.sqrt(r.sales / smax);
    svgEl('circle', { cx: X(r.age), cy: Y(r.rank), r: rad, class: 'sc1' }, svg);
    const t = svgEl('text', { x: X(r.age) + rad + 4, y: Y(r.rank) + 4, class: 'dl' }, svg); t.textContent = r.model.replace(/ \(.*\)/, '').replace(/^(Maruti|Hyundai|Kia|Tata|Toyota|Honda|Renault|Mahindra|Skoda) /, '');
    const hit = svgEl('circle', { cx: X(r.age), cy: Y(r.rank), r: Math.max(rad, 12), class: 'hit' }, svg);
    hover(hit, `<b>${esc(r.model)}</b><br>MotorOctane rank #${r.rank} · launched/updated ${esc(r.launch)}<br>Oct 2026 sales: ${r.sales.toLocaleString('en-IN')}${r.bt ? `<br>Biturbo dependability: ${esc(r.bt)}` : ''}`);
  });
}

// ---------- Reality check ----------
function reality() {
  const N = RS.newness, A = RS.agreement, M = RS.mileage, S = RS.ncap_summary;
  const tw = RS.twins.map(t => ({ ...t, r: t.sa / t.sb }));
  const disc = RS.discounts.rows.filter(r => r.pct != null).sort((a, b) => b.pct - a.pct);
  const spreads = RS.spreads.slice().sort((a, b) => a.year - b.year || a.x - b.x);
  $('#view').innerHTML = `<section class="intro"><h2>Reality check: reviewers against the data</h2>
    <p>Ten hypotheses about the reviews on this site, tested against sales, road tests, crash tests, surveys and prices (December 2026). Full method and sources: <a href="https://github.com/harshitgsharma-sketch/Automobiles/blob/main/knowledge/research/findings.md">findings.md</a>. Samples are small and say so.</p></section>
    <div class="kpis">
      <div class="card kpi"><div class="v">ρ ${N.rho_age}</div><div class="l">MotorOctane rank vs how new the car is (p ≈ ${N.p_age})</div></div>
      <div class="card kpi"><div class="v">${M.mean_gap}%</div><div class="l">average shortfall of real mileage vs the brochure (n=${M.rows.length})</div></div>
      <div class="card kpi"><div class="v">${S.five}/${S.n}</div><div class="l">Bharat NCAP results that are 5 adult stars: testing is self-selected</div></div>
      <div class="card kpi"><div class="v">${A.counts.disagree}/${A.rows.length}</div><div class="l">shared models where reviewers clash, all reliability vs features</div></div>
    </div>
    <section class="card" id="reality-newness"><h2>1 · Reviewers reward newness, buyers don't follow</h2>
      <p class="hint">MotorOctane's 8-car mid-size SUV comparison, with the Grand Vitara and Hyryder also placed in its ranking (10 ranked; <a href="${yt(N.video)}" target="_blank" rel="noopener">Oct 2026</a>). Higher = better rank; bubble size = October 2026 sales. Rank vs age: Spearman ρ = ${N.rho_age} (permutation p ≈ ${N.p_age}). Rank vs sales: ρ = ${N.rho_sales} (p ≈ ${N.p_sales}, no relationship).</p>
      <div class="chart" id="newness"></div>
      <p class="blurb">A feature checklist rewards whatever launched last. That is a fair test result, but a weak 10-year buying signal: the four cars Biturbo ranks most dependable (Hyryder, Elevate, Victoris and the Seltos it recommends) are spread across the chart, and the best seller, the Creta, sits 7th.</p></section>
    <div class="g2 mt">
      <section class="card" id="reality-agree"><h2>2 · Agree on good, disagree on best</h2><p class="hint">Models reviewed by two or more channels. + praise, 0 mixed, − negative or skipped.</p>
        <div class="tw"><table><thead><tr><th>Model</th>${CHS.map(c => `<th title="${CHN[c]}">${c}</th>`).join('')}<th></th></tr></thead><tbody>
        ${A.rows.map(r => `<tr><td><button class="lnk" data-m="${r.id}">${esc(r.name)}</button></td>${CHS.map(c => `<td class="sn s${r.s[c] ?? 'x'}">${r.s[c] == null ? '' : r.s[c] > 1 ? '++' : r.s[c] > 0 ? '+' : r.s[c] < 0 ? '−' : '0'}</td>`).join('')}<td><span class="st ${r.kind}">${r.kind}</span></td></tr>`).join('')}
        </tbody></table></div>
        <h3>Top pick per segment</h3><div class="tw"><table><thead><tr><th>Segment</th><th>MotorOctane</th><th>Biturbo</th><th>Autocar</th></tr></thead><tbody>${A.picks.map(p => `<tr><td>${esc(p.seg)}</td><td>${esc(p.MO)}</td><td>${esc(p.BT)}</td><td>${esc(p.AC)}</td></tr>`).join('')}</tbody></table></div>
        <p class="blurb">All four clashes (Brezza, Slavia, Hyryder, Hycross) set Biturbo's reliability-and-service lens against MotorOctane's checklist. Which reviewer to follow matters at the "which one" stage. Try the <a href="#match">Match</a> tab.</p></section>
      <section class="card" id="reality-mileage"><h2>3 · Real mileage is about a quarter short</h2><p class="hint">Autocar India's measured average vs the official (ARAI) figure.</p>
        ${hbars(M.by_type.map(t => ({ label: esc(t.type), v: t.gap, text: t.gap + '% short', note: `n=${t.n}` })), { max: 50 })}
        <details class="dt"><summary>Show every test</summary><div class="tw"><table><tr><th>Model</th><th>Tested</th><th>Claimed</th><th>City</th><th>Short by</th></tr>${M.rows.map(r => `<tr><td>${esc(r.model)} <span class="count">${esc(r.pt)}</span></td><td>${r.real}</td><td>${r.claimed}</td><td>${r.city ?? '—'}</td><td>${r.gap}%</td></tr>`).join('')}</table></div></details>
        <p class="blurb">Diesels come closest to their claims; petrol automatics and turbos miss by about 30%, and by 37–47% in the city. Strong hybrids miss by about 22% but still deliver the best real figure here (21.6–22.1 km/l).</p></section>
    </div>
    <div class="g2 mt">
      <section class="card" id="reality-ncap"><h2>4 · Crash tests: who submits their cars</h2><p class="hint">Bharat NCAP is voluntary. ${S.five} of ${S.n} published results are 5 adult stars. Share of each brand's mass-market models (under ₹30 lakh) on this ladder with a result:</p>
        ${hbars(S.brands.filter(b => b.tested + b.untested >= 2).map(b => ({ label: esc(b.brand), v: b.tested / (b.tested + b.untested) * 100, text: `${b.tested} of ${b.tested + b.untested}`, note: b.untested_models.length ? 'Untested: ' + esc(b.untested_models.slice(0, 6).join(', ')) + (b.untested_models.length > 6 ? '…' : '') : '' })), { max: 100 })}
        <p class="blurb">Tata has submitted nearly everything; Maruti and Hyundai only newer models (the Creta, Brezza, Swift and Wagon R have no Bharat NCAP result). When nearly every tested car gets 5 stars, the useful question is "was it tested?".</p></section>
      <section class="card" id="reality-twins"><h2>5 · Badge twins: buyers choose the dealer</h2><p class="hint">Same engine and body, two badges. 2025 sales (Autocar India).</p>
        ${hbars(tw.map(t => ({ label: `${esc(t.a)} / ${esc(t.b)}`, v: Math.log10(Math.max(t.r, 1 / t.r)) * 100, text: t.r >= 1 ? `${t.r.toFixed(1)}× ${esc(t.ma)}` : `${(1 / t.r).toFixed(1)}× ${esc(t.mb)}`, cls: t.r >= 1 ? 'ca' : 'cb', note: `${t.sa.toLocaleString('en-IN')} vs ${t.sb.toLocaleString('en-IN')}${t.price ? ' · ' + esc(t.price) : ''}` })))}
        <p class="blurb">Maruti outsells its Toyota twin 3–9× in small cars; Toyota sells 18× more Hycross than Maruti sells Invictos. Biturbo ranks the Glanza and Hyryder top for dependability but not their identical Maruti twins, so its "dependability" is partly a service-network score.</p></section>
    </div>
    <div class="g2 mt">
      <section class="card" id="reality-discounts"><h2>6 · December discounts track slow sales</h2><p class="hint">Maximum year-end benefit as % of the starting price (includes exchange and scrappage schemes). ${esc(RS.discounts.source.split(' . ').pop())}</p>
        ${hbars(disc.map(r => ({ label: esc(r.model), v: r.pct, text: r.pct + '%', cls: /EV/.test(r.model) ? 'cev' : '' })), { max: 22 })}
        <p class="blurb">The fast-growing Seltos (+88% year on year) carries 3.6%; the slipping Creta (−20% in November) 9.6%; Tata's EVs 14–21%. Big discounts mean slow stock, not an old model.</p></section>
      <section class="card" id="reality-spread"><h2>7 · The variant ladder got taller</h2><p class="hint">Top variant price ÷ base price, ex-showroom.</p>
        ${hbars(spreads.map(s => ({ label: `${esc(s.label)} ${s.year < 2026 ? s.year : ''}`, v: s.x, text: s.x + '×', cls: s.year < 2026 ? 'cold' : '', note: `${fmt(s.base)} to ${fmt(s.top)}` })), { max: 2.1 })}
        <p class="blurb">A top Creta cost 1.58× the base in 2015; mid-size SUVs now run 1.76–1.90×. In real terms the base car got cheaper (see the story <a href="#story-real">Cars got cheaper</a>); the extra money goes on the upper variants.</p></section>
    </div>
    <div class="g2 mt">
      <section class="card" id="reality-service"><h2>8 · Service: Biturbo vs the last survey</h2><p class="hint">J.D. Power India Customer Service Index (dealer service satisfaction). The 2023 edition is the latest found.</p>
        <div class="tw"><table><thead><tr><th>Year</th><th>Owners who bought</th><th>Top ranked</th></tr></thead><tbody>${RS.jdpower.map(r => `<tr><td>${esc(r.year)}</td><td>${esc(r.owners_purchased || '—')}</td><td>${esc([r.rank1, r.rank2, r.rank3].filter(Boolean).join(' · '))}</td></tr>`).join('')}</tbody></table></div>
        <p class="blurb">Biturbo ranks Tata service last and Skoda near the bottom. The surveys disagree: Tata was 2nd in 2019 and joint 2nd in 2017, and Skoda was 2nd in 2023. But the latest survey covers cars bought in 2020–22, before Tata's share rose from about 5% to 13.5%. Treat Biturbo's view as a plausible but untested opinion.</p></section>
      <section class="card" id="reality-resale"><h2>9 · Resale: what five years costs</h2><p class="hint">Autocar India × Spinny Used Car Study 2026: 11,000+ sales across nine cities, measured against the original on-road price.</p>
        ${hbars(RS.resale.filter(r => r.dep_5yr_pct).map(r => ({ label: esc(r.segment), v: +r.dep_5yr_pct, text: `−${r.dep_1yr_pct}% · −${r.dep_3yr_pct}% · −${r.dep_5yr_pct}%`, note: `Best: ${esc(r.best)}${r.worst_or_note ? ' · ' + esc(r.worst_or_note) : ''}` })), { max: 50 })}
        <p class="blurb">Values lost after 1, 3 and 5 years. The market is gentler than the insurance IDV schedule (50% after 5 years). A reputation for reliability doesn't guarantee resale: the Honda City petrol manual is at about half after five years.</p></section>
      ${(RS.prereg || []).length ? `<section class="card" id="reality-prereg"><h2>10 · Pre-registered tests</h2><p class="hint">Hypothesis, test and pass rule were committed before the code that computes them; Holm correction within each family. Recall counts come from SIAM's voluntary portal, where makers self-report: Tata lists no campaign since 2019 and Skoda-VW lists 61, so a low count can mean little reporting.</p>
        <div class="tw"><table><thead><tr><th>Test</th><th>Claim</th><th>Result</th><th>Verdict</th></tr></thead><tbody>${RS.prereg.map(t => `<tr><td>${esc(t.id)}</td><td>${esc(t.claim)}</td><td class="count">${esc(t.stat)}</td><td><span class="st ${t.verdict === 'supported' ? 'hit' : t.verdict === 'rejected' ? 'miss' : 'unclear'}">${esc(t.verdict)}</span></td></tr>`).join('')}</tbody></table></div></section>` : ''}
      ${RS.ev ? evCard() : ''}
    </div>`;
  scatterNewness($('#newness'));
}

// ---------- EV reality check (pre-registered 2026-12-30) ----------
const lakh = x => '₹' + x.toFixed(2) + ' lakh';
function evCostTable(rows) {
  return `<div class="tw"><table><thead><tr><th>Where</th><th>km a month</th><th>CNG</th><th>Strong hybrid</th><th>EV (80% home)</th><th>EV (50% home)</th><th>Cheapest</th></tr></thead><tbody>${rows.map(r => `<tr><td>${esc(r.state)}</td><td class="count">${r.km_month.toLocaleString('en-IN')}</td><td class="count">${lakh(r.lakh_80_20.CNG)}</td><td class="count">${lakh(r.lakh_80_20['Strong hybrid'])}</td><td class="count">${lakh(r.lakh_80_20.EV)}</td><td class="count">${lakh(r.lakh_50_50.EV)}</td><td>${esc(r.cheapest_80_20)}${r.ev_cheapest_robust ? ' (robust)' : ''}</td></tr>`).join('')}</tbody></table></div>`;
}
function evCard() {
  const E = RS.ev.result, e1 = E.E1_ev_depreciation_6b, e2 = E.E2_five_year_cost;
  return `<section class="card" id="reality-ev"><h2>11 · EV reality check</h2>
    <p class="hint">Five-year cost of ownership: depreciation, energy, insurance and service, in lakh. Charging at ₹${e2.home_rs_per_kwh.Delhi}/kWh at home in Delhi and ₹${e2.home_rs_per_kwh.Rajasthan} in Rajasthan, ₹${e2.public_dc_rs_per_kwh}/kWh at public fast chargers. Same cars as the Cost tab.</p>
    ${evCostTable(e2.rows)}
    <p class="blurb"><b>CNG is cheapest at 500 and 1,000 km a month.</b> The EV only wins clearly at about 2,000 km a month in Rajasthan, and only if most charging is at home. In Delhi at 2,000 km it wins with 80% home charging but not with 50%. An EV beats the strong hybrid from about 1,000 km a month.</p>
    <p class="blurb"><b>Do EVs lose value faster (6b)?</b> ${e1.verdict === 'untestable' ? 'Untestable. No published used-car study gives EV resale figures: the Autocar India × Spinny 2026 study says EVs "lack predictable resale benchmarks". The extra 10-point EV depreciation above is an assumption. It is worth about ₹1.9 lakh: without it the EV would roughly tie CNG at 1,000 km a month.' : esc(e1.verdict)}</p>
    <details><summary>EV road tax by state (${RS.ev.policy.length} states)</summary><div class="tw"><table><thead><tr><th>State</th><th>EV road tax</th><th>Waiver until</th><th>Car subsidy</th></tr></thead><tbody>${RS.ev.policy.map(r => `<tr><td>${esc(r.state)}</td><td>${esc(r.ev_road_tax)}</td><td>${esc(r.road_tax_waiver_until)}</td><td>${esc(r.purchase_subsidy_cars)}</td></tr>`).join('')}</tbody></table></div><p class="hint">Registration fees for battery-electric cars are waived nationally (MoRTH, Aug 2021). Aggregator data: confirm with the state transport department.</p></details></section>`;
}

// ---------- Udaipur / Rajasthan buying page ----------
function udaipur() {
  const U = RS.udaipur, t = U.tax, f = Object.fromEntries(U.fuel.map(r => [r.fuel, r]));
  const slab = [['Up to ₹5 lakh', t.petrol_upto5], ['₹5–10 lakh', t.petrol_5to10], ['₹10–20 lakh', t.petrol_10to20], ['Above ₹20 lakh', t.petrol_above20]];
  const eff = (+t.tax_cess_multiplier);
  const byBrand = {}; U.service.forEach(r => (byBrand[r.brand] = byBrand[r.brand] || []).push(r));
  $('#view').innerHTML = `<section class="intro"><h2>Buying in Udaipur and Rajasthan</h2>
    <p>Rajasthan's road tax, Udaipur's fuel prices, where to get a car serviced, and what heat and hills do to real mileage (December 2026). Each figure's source is in the repo's data files.</p></section>
    <div class="grid">
    <section class="card"><h2>Road tax</h2><div class="tw"><table><thead><tr><th>Ex-showroom price</th><th>Petrol</th><th>Diesel</th><th>Electric</th></tr></thead><tbody>${slab.map(([k, v]) => `<tr><td>${k}</td><td class="count">${(+v * eff).toFixed(1)}%</td><td class="count">${((+v + +t.diesel_extra_pts) * eff).toFixed(1)}%</td><td class="count">0%</td></tr>`).join('')}</tbody></table></div>
      <p class="blurb">Rates include the ${((eff - 1) * 100).toFixed(1)}% surcharge. <b>Electric cars pay no road tax</b> under the Rajasthan EV Policy 2022, ${esc(t.ev_note)}. The exact end date is from an aggregator; the notification text was not found. Rajasthan has also ended its 25% road-tax rebate for strong hybrids, so they pay the petrol rate (<a href="https://svb1.cartoq.com/car-news/rajasthan-withdraws-25-road-tax-exemption-for-hybrid-vehicles" rel="noopener">report</a>).</p>
      <p class="hint">${esc(U.tax_source.split('\n')[0])}</p></section>
    <section class="card"><h2>Fuel in Udaipur</h2><div class="tw"><table><thead><tr><th>Fuel</th><th>Price</th><th>As of</th></tr></thead><tbody>${['Petrol', 'Diesel', 'CNG'].map(k => `<tr><td>${k}</td><td class="count">₹${f[k].rs_per_unit}/${f[k].unit}</td><td>${esc(f[k].as_of)}</td></tr>`).join('')}</tbody></table></div>
      <p class="blurb">Petrol costs about ₹11 a litre more than in Delhi and CNG about ₹13 a kg more, which narrows CNG's lead. Fuel trackers disagree on Udaipur's CNG price (₹94–109/kg). <b>The number of CNG stations in Udaipur was not found</b> in any official source, so check that your daily route has one before buying CNG.</p>
      <p class="blurb">Electricity: ₹7/unit plus a ₹1 surcharge at the 151–500-unit home slab (RERC 2026-27). Public fast chargers cost ₹15–28/kWh; one Udaipur station lists ₹20.</p></section>
    <section class="card"><h2>EV, hybrid or CNG: five years in Rajasthan</h2>${evCostTable(U.ev_rows)}
      <p class="blurb">CNG is cheapest unless you drive about 2,000 km a month, when a home-charged EV pulls ahead. EV resale is the biggest unknown: no published study measures it.</p></section>
    <section class="card"><h2>Authorised service in Udaipur</h2><div class="tw"><table><thead><tr><th>Brand</th><th>Workshops listed</th></tr></thead><tbody>${Object.entries(byBrand).map(([b, rs]) => `<tr><td>${esc(b)}</td><td>${rs.map(r => esc(r.workshop + ', ' + r.area)).join('<br>')}</td></tr>`).join('')}</tbody></table></div>
      <p class="blurb">Most workshops are in the Madri and Mewar industrial areas. Mahindra, Honda, MG, Skoda-VW and Renault were not checked yet. Listings come from directories, so confirm with the maker's locator.</p></section>
    <section class="card"><h2>Heat and hills</h2><div class="tw"><table><thead><tr><th>Effect</th><th>On</th><th>Size</th><th>Evidence</th></tr></thead><tbody>${U.heat_hill.map(r => `<tr><td>${esc(r.effect)}</td><td>${esc(r.applies_to)}</td><td>${esc(r.size)}</td><td><a href="${esc(r.url)}" rel="noopener">${esc(r.basis)}</a></td></tr>`).join('')}</tbody></table></div>
      <p class="blurb">In May and June Udaipur often passes 40°C. With the AC on, expect real mileage 10–20% below spring figures in a petrol or CNG car, and range 5–17% lower in an EV. Aravalli climbs add more on hilly routes; hybrids and EVs recover some of it downhill. None of these figures were measured in Udaipur.</p></section>
    </div>`;
}

// ---------- Cost of ownership ----------
const costState = { state: 'Delhi', km: 1000, yrs: 5, opts: null, fuel: null, evdep: null };
function taxRate(st, price, fuel) {
  const t = RS.tax.find(x => x.state === st);
  if (fuel === 'Electricity') return t.ev / 100;
  let s = t.slabs[price <= 5 ? 0 : price <= 10 ? 1 : price <= 20 ? 2 : 3];
  if (fuel === 'Diesel') s += t.diesel;
  return s * t.cess / 100;
}
function tco(p) {
  const C = RS.cost, ex = p.price * 1e5, fuelPrice = costState.fuel[p.fuel];
  const onroad = ex * (1 + taxRate(costState.state, p.price, p.fuel)) + ex * C.insurance[0] / 100 + 15000;
  const km = costState.km * 12 * costState.yrs;
  const fuel = km / p.eff * fuelPrice;
  let ins = 0; for (let y = 1; y < costState.yrs; y++) ins += ex * C.insurance[Math.min(y, C.insurance.length - 1)] / 100;
  const dep = onroad * (C.dep[costState.yrs] + (p.fuel === 'Electricity' ? costState.evdep : 0)) / 100;
  const svc = p.service * costState.yrs;
  return { onroad, dep, fuel, ins, svc, total: dep + fuel + ins + svc, km };
}
function cost() {
  const C = RS.cost;
  if (!costState.opts) { costState.opts = C.presets.map(p => ({ ...p })); costState.fuel = { ...C.fuel }; costState.evdep = C.ev_extra_dep; }
  const q = Q();
  if (q.get('st') && RS.tax.some(t => t.state === q.get('st'))) costState.state = q.get('st');
  if (+q.get('km')) costState.km = Math.min(5000, Math.max(100, +q.get('km')));
  if (+q.get('yr')) costState.yrs = Math.min(7, Math.max(1, Math.round(+q.get('yr'))));
  $('#view').innerHTML = `<section class="intro"><h2>What a car really costs</h2><p>Five ways to power a mid-size SUV, compared over the years you keep it. Depreciation, fuel, insurance and service count; the loan does not. Every number is editable. Defaults: Delhi prices, Autocar's measured mileage, and the Autocar-Spinny depreciation curve. Estimates are marked ≈.</p></section>
    <div class="g2"><section class="card"><h2>Your use</h2>
      <div class="form">
        <label for="cst">State (road tax)</label><select id="cst">${RS.tax.map(t => `<option ${t.state === costState.state ? 'selected' : ''}>${esc(t.state)}</option>`).join('')}</select>
        <label for="ckm">Km a month</label><input id="ckm" type="number" min="100" max="5000" step="100" value="${costState.km}">
        <label for="cyr">Years you keep it</label><input id="cyr" type="number" min="1" max="7" step="1" value="${costState.yrs}">
        ${Object.keys(costState.fuel).map(k => `<label for="cf-${k}">${k} (₹/${k === 'CNG' ? 'kg' : k === 'Electricity' ? 'kWh ≈' : 'litre'})</label><input id="cf-${k}" data-fuel="${k}" type="number" min="1" step="0.5" value="${costState.fuel[k]}">`).join('')}
        <label for="cev">Extra EV resale loss (points) ≈</label><input id="cev" type="number" min="0" max="40" step="1" value="${costState.evdep}">
      </div><p class="hint" style="margin-top:10px">${esc(C.fuel_note)}</p></section>
      <section class="card"><h2>The options</h2><div class="tw"><table class="ctab"><thead><tr><th>Powertrain</th><th>Ex-showroom (₹ lakh)</th><th>Real efficiency</th><th>Service ₹/yr ≈</th></tr></thead><tbody>
        ${costState.opts.map((p, i) => `<tr><td><b>${esc(p.k)}</b><div class="count">${esc(p.note)}</div></td><td><input data-i="${i}" data-k="price" type="number" step="0.1" value="${p.price}" aria-label="${esc(p.k)} price"></td><td><input data-i="${i}" data-k="eff" type="number" step="0.1" value="${p.eff}" aria-label="${esc(p.k)} efficiency"> <span class="count">${esc(p.unit)}</span></td><td><input data-i="${i}" data-k="service" type="number" step="500" value="${p.service}" aria-label="${esc(p.k)} service cost"></td></tr>`).join('')}
      </tbody></table></div></section></div>
    <section class="card mt"><div class="sh"><h2>Total cost of ownership</h2><span class="band"><button class="btn" id="cshare">Copy link</button></span></div><p class="hint" id="csum"></p><div id="cout"></div>
      <div class="clegend" style="margin-top:8px"><span><i class="sw" style="background:var(--c1)"></i>Depreciation</span><span><i class="sw" style="background:var(--c2)"></i>Fuel / charging</span><span><i class="sw" style="background:var(--c3)"></i>Insurance (after year 1)</span><span><i class="sw" style="background:var(--c4)"></i>Service ≈</span></div></section>
    <div class="g2 mt"><section class="card"><h2>Break-even distance</h2><p class="hint">Km a month at which each option becomes cheaper than petrol over your period, at the prices above.</p><div id="cbe"></div></section>
      <section class="card"><h2>Road tax on a ₹12 lakh petrol car</h2><p class="hint">${(() => { const u = (RS.tax_source.match(/https?:\/\/\S+/) || [''])[0]; const rest = RS.tax_source.replace(u, '').replace(/^source:\s*/, '').trim(); return u ? `Effective rate incl. cess, from <a href="${esc(u)}" target="_blank" rel="noopener">motomotar.com</a> ${esc(rest)}` : esc(RS.tax_source); })()}</p>
        ${hbars(RS.tax.map(t => ({ label: esc(t.state), v: taxRate(t.state, 12, 'Petrol') * 100, text: rs0(12e5 * taxRate(t.state, 12, 'Petrol')), note: t.ev ? `EV: ${t.ev}% · ${esc(t.note)}` : `EV: waived · ${esc(t.note)}` })).sort((a, b) => a.v - b.v), { max: 20 })}</section></div>
    <p class="hint mt">${esc(C.dep_note)} ${esc(C.insurance_note)} One-time registration and fees are taken as ₹15,000.</p>`;
  const recalc = () => {
    setQ('cost', { st: costState.state, km: costState.km, yr: costState.yrs });
    const res = costState.opts.map(p => ({ p, r: tco(p) }));
    const max = Math.max(...res.map(x => x.r.total)), min = Math.min(...res.map(x => x.r.total));
    $('#csum').textContent = `${costState.km.toLocaleString('en-IN')} km a month for ${costState.yrs} year${costState.yrs > 1 ? 's' : ''} (${(costState.km * 12 * costState.yrs).toLocaleString('en-IN')} km), registered in ${costState.state}.`;
    $('#cout').innerHTML = res.map(({ p, r }) => `<div class="cbar"><div class="cl"><b>${esc(p.k)}</b>${r.total === min ? ' <span class="st agree">cheapest</span>' : ''}<div class="count">on-road ${fmt(r.onroad / 1e5)} · ₹${(r.total / r.km).toFixed(1)}/km</div></div>
      <div class="ct">${[['dep', 'c1', 'Depreciation'], ['fuel', 'c2', 'Fuel'], ['ins', 'c3', 'Insurance'], ['svc', 'c4', 'Service']].map(([k, c, n]) => `<i style="width:${r[k] / max * 100}%;background:var(--${c})" title="${n}: ${fmt(r[k] / 1e5)}"></i>`).join('')}</div>
      <div class="cv">${fmt(r.total / 1e5)}</div></div>`).join('')
      + `<details class="dt"><summary>Show data table</summary><div class="tw"><table><tr><th></th><th>Depreciation</th><th>Fuel</th><th>Insurance</th><th>Service</th><th>Total</th></tr>${res.map(({ p, r }) => `<tr><td>${esc(p.k)}</td>${['dep', 'fuel', 'ins', 'svc', 'total'].map(k => `<td>${fmt(r[k] / 1e5)}</td>`).join('')}</tr>`).join('')}</table></div></details>`;
    const base = costState.opts[0], keep = costState.km;
    $('#cbe').innerHTML = hbars(costState.opts.slice(1).map(p => {
      let be = null; for (let k = 100; k <= 5000; k += 50) { costState.km = k; if (tco(p).total < tco(base).total) { be = k; break; } }
      costState.km = keep;
      return { label: esc(p.k), v: be || 5000, text: be ? `${be.toLocaleString('en-IN')} km/month` : 'not within 5,000', cls: be && be <= keep ? 'cgood' : '' };
    }), { max: 3000 });
  };
  $('#cshare').addEventListener('click', e => copyLink(e.target));
  $('#cst').addEventListener('change', e => { costState.state = e.target.value; recalc(); });
  $('#ckm').addEventListener('input', e => { costState.km = Math.max(100, +e.target.value || 100); recalc(); });
  $('#cyr').addEventListener('input', e => { costState.yrs = Math.min(7, Math.max(1, Math.round(+e.target.value || 1))); recalc(); });
  $('#cev').addEventListener('input', e => { costState.evdep = +e.target.value || 0; recalc(); });
  document.querySelectorAll('[data-fuel]').forEach(i => i.addEventListener('input', e => { costState.fuel[i.dataset.fuel] = +e.target.value || 0.01; recalc(); }));
  document.querySelectorAll('.ctab input').forEach(i => i.addEventListener('input', e => { costState.opts[+i.dataset.i][i.dataset.k] = Math.max(0.01, +e.target.value || 0.01); recalc(); }));
  recalc();
}

// ---------- Match ----------
const matchState = { w: null, max: 25, seg: 'All', fuel: 'All' };
function match() {
  const MM = RS.match, dims = MM.dims.concat([['resale', 'Resale value']]);
  if (!matchState.w) matchState.w = Object.fromEntries(dims.map(([k]) => [k, 3]));
  const q = Q();
  if (q.get('w')) { const ws = q.get('w').split(',').map(Number); dims.forEach(([k], i) => { if (ws[i] >= 0 && ws[i] <= 5) matchState.w[k] = ws[i]; }); }
  if (+q.get('max')) matchState.max = +q.get('max');
  if (q.get('seg')) matchState.seg = q.get('seg');
  if (q.get('fuel')) matchState.fuel = q.get('fuel');
  const segs = D.segments.filter(s => MM.models.some(x => D.models.find(m => m.id === x.id).seg === s.id));
  $('#view').innerHTML = `<section class="intro"><h2>Which car, and which reviewer, fits you</h2><p>Set how much each thing matters. Cars are scored from data where we have it (Bharat NCAP, the service ranking, fuel type, resale) and from reviewers' verdicts for space, driving and value. Unknowns count as slightly below average, and every result shows how much of it is known. Nothing here is sponsored or fitted to sales.</p></section>
    <div class="g2"><section class="card"><h2>What matters to you</h2>
      <div class="sliders">${dims.map(([k, n]) => `<label for="w-${k}">${esc(n)}</label><input id="w-${k}" data-w="${k}" type="range" min="0" max="5" step="1" value="${matchState.w[k]}"><output id="o-${k}">${matchState.w[k]}</output>`).join('')}</div>
      <div class="filters" style="margin-top:12px">
        <select id="mmax" aria-label="Budget">${[[8, 'Up to ₹8L'], [10, 'Up to ₹10L'], [12, 'Up to ₹12L'], [15, 'Up to ₹15L'], [20, 'Up to ₹20L'], [25, 'Up to ₹25L'], [30, 'Up to ₹30L']].map(([v, t]) => `<option value="${v}" ${matchState.max == v ? 'selected' : ''}>${t}</option>`).join('')}</select>
        <select id="mseg" aria-label="Segment"><option value="All">All segments</option>${segs.map(s => `<option value="${s.id}" ${matchState.seg === s.id ? 'selected' : ''}>${esc(s.name)}</option>`).join('')}</select>
        <select id="mfuel" aria-label="Fuel">${['All', 'Petrol', 'Diesel', 'CNG', 'Hybrid', 'EV'].map(f => `<option value="${f}" ${matchState.fuel === f ? 'selected' : ''}>${f === 'All' ? 'Any fuel' : f}</option>`).join('')}</select>
      </div></section>
      <section class="card"><div class="sh"><h2>The reviewer who thinks like you</h2><span class="band"><button class="btn" id="cshare">Copy link</button></span></div><div id="mrev"></div></section></div>
    <section class="card mt"><h2>Your best matches</h2><p class="hint">Starting price within budget. Bars show each priority's contribution; "known" counts the priorities backed by data for that car.</p><div id="mres"></div></section>
    <section class="card mt prose" style="max-width:none"><h2>How the scores are made</h2><ul>
      <li><b>Space and features, value:</b> MotorOctane's verdict on the car (its checklist scores these), or the average of the other channels.</li>
      <li><b>Driving and refinement:</b> Autocar India's verdict.</li>
      <li><b>Reliability and service:</b> ${esc(MM.service_note)} Blended half-and-half with Biturbo's verdict where it has one.</li>
      <li><b>Running cost:</b> best fuel option offered (EV > hybrid > CNG > diesel > petrol), backed by the Cost tab's break-even results.</li>
      <li><b>Crash safety:</b> Bharat NCAP adult score; untested cars are unknown, not zero.</li>
      <li><b>Resale:</b> brand-level retention from the Autocar-Spinny Used Car Study 2026.</li>
      <li><b>Reviewer weights</b> come from each channel's "how it judges cars" notes. With them, the model reproduces 5 of 6 stated segment picks: ${MM.repro.map(r => `${CHN[r.ch]} ${esc(r.pick.replace(/ \(.*\)/, ''))} #${r.pos}/${r.of}`).join('; ')}. This is partly circular (their praise is an input).</li></ul></section>`;
  const score = (a, w) => { let t = 0, s = 0; for (const k in w) { const v = a[k] == null ? 0.45 : a[k]; t += w[k] * v; s += w[k]; } return s ? t / s : 0; };
  const rerun = () => {
    const w = matchState.w;
    setQ('match', { w: dims.map(([k]) => w[k]).join(','), max: matchState.max, seg: matchState.seg, fuel: matchState.fuel });
    const pool = MM.models.map(x => ({ ...x, m: D.models.find(m => m.id === x.id) })).filter(x => x.m.from <= matchState.max && (matchState.seg === 'All' || x.m.seg === matchState.seg) && (matchState.fuel === 'All' || x.m.fuels.includes(matchState.fuel)));
    const ranked = pool.map(x => ({ ...x, sc: score(x.a, w) })).sort((a, b) => b.sc - a.sc).slice(0, 10);
    const tw = Object.values(w).reduce((a, b) => a + b, 0) || 1;
    $('#mres').innerHTML = ranked.length ? ranked.map((x, i) => {
      const known = dims.filter(([k]) => w[k] > 0 && x.a[k] != null).length, need = dims.filter(([k]) => w[k] > 0).length;
      return `<button class="row mrow" data-m="${x.id}"><span class="rk">${i + 1}</span><span class="nm">${esc(x.m.name)}</span>
        <span class="mbar" aria-hidden="true">${dims.map(([k], j) => w[k] ? `<i style="width:${w[k] * (x.a[k] ?? 0.45) / tw * 100}%;background:${COLS[j % 5]};${x.a[k] == null ? 'opacity:.35' : ''}"></i>` : '').join('')}</span>
        <span class="count">${known}/${need} known</span>${pips(x.m)}<span class="pr">${priceHTML(x.m)}</span></button>`;
    }).join('') + `<div class="clegend" style="margin-top:8px">${dims.map(([, n], j) => `<span><i class="sw" style="background:${COLS[j % 5]}"></i>${esc(n)}</span>`).join('')}</div>`
      : '<div class="empty">Nothing fits. Raise the budget or widen the filters.</div>';
    const uv = dims.map(([k]) => w[k]), nrm = v => Math.sqrt(v.reduce((a, b) => a + b * b, 0)) || 1;
    const sims = Object.entries(MM.channels).map(([c, cw]) => { const v = dims.map(([k]) => cw[k] || 0); return { c, s: uv.reduce((a, b, i) => a + b * v[i], 0) / nrm(uv) / nrm(v) }; }).sort((a, b) => b.s - a.s);
    $('#mrev').innerHTML = sims.map((x, i) => {
      const top = pool.map(p => ({ ...p, sc: score(p.a, MM.channels[x.c]) })).sort((a, b) => b.sc - a.sc).slice(0, 3);
      return `<div class="rv ${i === 0 ? 'best' : ''}"><div class="sh"><span class="pip ${x.c}">${x.c[0]}</span><b>${CHN[x.c]}</b><span class="band">${Math.round(x.s * 100)}% match</span></div>
        <div class="count">Would put first: ${top.map(t => `<button class="lnk" data-m="${t.id}">${esc(t.m.name.replace(/ \(.*\)/, ''))}</button>`).join(', ') || '—'}</div></div>`;
    }).join('') + `<p class="hint" style="margin-top:8px">Similarity between your priorities and each channel's weights (shown under "How the scores are made").</p>`;
  };
  document.querySelectorAll('[data-w]').forEach(i => i.addEventListener('input', e => { matchState.w[i.dataset.w] = +e.target.value; $('#o-' + i.dataset.w).textContent = e.target.value; rerun(); }));
  $('#cshare').addEventListener('click', e => copyLink(e.target));
  $('#mmax').addEventListener('change', e => { matchState.max = +e.target.value; rerun(); });
  $('#mseg').addEventListener('change', e => { matchState.seg = e.target.value; rerun(); });
  $('#mfuel').addEventListener('change', e => { matchState.fuel = e.target.value; rerun(); });
  rerun();
}

// ---------- Predictions scorecard ----------
function scorecard() {
  const P = RS.predictions, chs = {};
  P.forEach(p => { const c = chs[p.channel] ||= { hit: 0, miss: 0, partial: 0, open: 0, unclear: 0 }; c[p.status] = (c[p.status] || 0) + 1; });
  const name = h => (Object.values(D.channels).find(c => c.handle.toLowerCase() === h.toLowerCase()) || {}).name || h;
  $('#view').innerHTML = `<section class="intro"><h2>Did the reviewers call it right?</h2><p>Every checkable claim from the videos, settled against launches, prices and sales. Implicit calls ("wait for the update", "not a Creta killer") are logged too. Bold claims count for more than safe ones; with this few claims, no channel can be ranked yet.</p></section>
    <div class="kpis">${Object.entries(chs).map(([h, c]) => `<div class="card kpi"><div class="v">${c.hit || 0}<span class="of"> / ${(c.hit || 0) + (c.miss || 0) + (c.partial || 0) + (c.unclear || 0) + (c.open || 0)}</span></div><div class="l">${esc(name(h))}: hits${c.partial ? `, ${c.partial} partial` : ''}${c.open ? `, ${c.open} still open` : ''}${c.unclear ? `, ${c.unclear} unclear` : ''}</div></div>`).join('')}
      <div class="card kpi"><div class="v">${P.length}</div><div class="l">claims logged</div></div></div>
    <section class="card"><div class="tw"><table><thead><tr><th>Said</th><th>Channel</th><th>Claim</th><th>Boldness</th><th>Outcome</th></tr></thead><tbody>
    ${P.map(p => `<tr><td>${esc(p.date)}</td><td>${esc(name(p.channel))}</td><td>${esc(p.claim)} <a href="${yt(p.video_id)}" target="_blank" rel="noopener">video</a>${p.kind === 'implicit' ? ' <span class="count">(implicit)</span>' : ''}<div class="count">${esc(p.result)} ${p.result_source ? `<a href="${esc(p.result_source)}" target="_blank" rel="noopener">source</a>` : ''}</div></td><td>${esc(p.boldness)}</td><td><span class="st ${esc(p.status)}">${esc(p.status)}</span><div class="count">by ${esc(p.check_by)}${p.graded_by && p.graded_by.startsWith('auto') ? ' · graded from sales data' : ''}</div></td></tr>`).join('')}
    </tbody></table></div></section>`;
}
