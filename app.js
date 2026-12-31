// India Car Ladder: renders data/cars.json (built by scripts/build_data.py).
const $ = (s, el = document) => el.querySelector(s);
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
let D = null;
const state = { q: '', fuel: 'All', max: 0 };

// Prices are stored in lakh rupees.
const fmt = l => l >= 100 ? '₹' + (l / 100).toFixed(l >= 1000 ? 1 : 2).replace(/\.?0+$/, '') + ' Cr' : '₹' + (l >= 10 ? l.toFixed(1) : l.toFixed(2)).replace(/\.?0+$/, '') + 'L';
const priceHTML = m => (m.p === 'e' ? '<span class="est" title="Estimate: no current listing found">≈</span>' : '') + fmt(m.from)
  + (m.price_stale ? `<span class="est" title="Price checked ${m.price_age_days} days ago (${m.price_as_of}); may be out of date">⏱</span>` : '');
const LMIN = Math.log(3), LMAX = Math.log(1200);
const xpos = l => ((Math.log(Math.max(3, Math.min(1200, l))) - LMIN) / (LMAX - LMIN)) * 100;
const yt = id => `https://www.youtube.com/watch?v=${encodeURIComponent(id)}`;

function filtered() {
  const q = state.q.trim().toLowerCase();
  return D.models.filter(m =>
    (!q || m.name.toLowerCase().includes(q)) &&
    (state.fuel === 'All' || m.fuels.includes(state.fuel)) &&
    (!state.max || m.from <= state.max));
}

function pips(m) {
  const chs = [...new Set(m.verdicts.map(v => v.ch))];
  return `<span class="pips" aria-label="${chs.length} reviewer${chs.length === 1 ? '' : 's'}">${chs.map(c => `<span class="pip ${c}" title="${esc(D.channels[c].name)}">${c[0]}</span>`).join('')}</span>`;
}

function ladder() {
  const ms = filtered();
  const bySeg = id => ms.filter(m => m.seg === id).sort((a, b) => a.from - b.from);
  const nV = D.models.reduce((a, m) => a + m.verdicts.length, 0);
  const ticks = [3, 5, 10, 20, 50, 100, 200, 500, 1000];
  let h = `<div class="kpis">
    <div class="card kpi"><div class="v">${D.segments.length}</div><div class="l">segments, entry to ultra-luxury</div></div>
    <div class="card kpi"><div class="v">${D.models.length}</div><div class="l">models with prices</div></div>
    <div class="card kpi"><div class="v">${nV}</div><div class="l">reviewer verdicts</div></div>
    <div class="card kpi"><div class="v">${Object.keys(D.channels).length}</div><div class="l">YouTube channels studied</div></div>
  </div>
  <div class="filters" role="search">
    <input type="search" id="q" placeholder="Search a model, e.g. Creta" aria-label="Search models" value="${esc(state.q)}">
    <div class="seg" role="group" aria-label="Fuel">${['All', 'Petrol', 'Diesel', 'CNG', 'Hybrid', 'EV'].map(f => `<button data-f="${f}" class="${state.fuel === f ? 'on' : ''}" aria-pressed="${state.fuel === f}">${f}</button>`).join('')}</div>
    <select id="max" aria-label="Maximum starting price">${[[0, 'Any budget'], [6, 'Up to ₹6L'], [10, 'Up to ₹10L'], [15, 'Up to ₹15L'], [20, 'Up to ₹20L'], [30, 'Up to ₹30L'], [50, 'Up to ₹50L'], [100, 'Up to ₹1 Cr'], [300, 'Up to ₹3 Cr']].map(([v, t]) => `<option value="${v}" ${state.max == v ? 'selected' : ''}>${t}</option>`).join('')}</select>
    <span class="count">${ms.length} of ${D.models.length} models</span>
  </div>
  <div class="card"><h2>Price ladder</h2><p class="hint">Starting price of each model, log scale. Darker dots have reviewer verdicts, green dots are EVs. Click a dot or a segment name.</p>
  <div class="lad">`;
  for (const s of D.segments) {
    const list = bySeg(s.id);
    if (!list.length) continue;
    const lo = xpos(list[0].from), hi = xpos(list[list.length - 1].from);
    h += `<a class="ln" href="#seg-${s.id}" data-seg="${s.id}">${s.rank}. ${esc(s.name)}</a>
      <div class="trk"><div class="base"></div><div class="span" style="left:${lo}%;width:${Math.max(hi - lo, 0.6)}%"></div>
      ${list.map(m => `<button class="d ${m.fuels.includes('EV') ? 'ev' : m.verdicts.length ? 'rv' : ''}" style="left:${xpos(m.from)}%" data-m="${m.id}" aria-label="${esc(m.name)}, from ${fmt(m.from)}" title="${esc(m.name)} · ${fmt(m.from)}"></button>`).join('')}</div>
      <div class="lb">${esc(s.band)}</div>`;
  }
  h += `<div class="axispad"></div><div class="axisw"><div class="axis">${ticks.map(t => `<span style="left:${xpos(t)}%">${fmt(t)}</span>`).join('')}</div></div><div class="axispad"></div></div></div>
  <div class="segs">`;
  for (const s of D.segments) {
    const list = bySeg(s.id);
    if (!list.length && (state.q || state.fuel !== 'All' || state.max)) continue;
    h += `<section class="card" id="seg-${s.id}"><div class="sh"><span class="rk">${s.rank}</span><h2>${esc(s.name)}</h2><span class="band">${esc(s.band)}</span></div>
      <p class="blurb">${esc(s.blurb)}</p>
      ${s.notes.length ? `<ul class="takes">${s.notes.map(n => `<li>${esc(n)}</li>`).join('')}</ul>` : ''}
      ${list.length ? list.map(m => `<button class="row" data-m="${m.id}"><span class="nm">${esc(m.name)}</span><span class="fu">${m.fuels.join(' · ')}</span>${pips(m)}<span class="pr">${priceHTML(m)}</span></button>`).join('') : '<div class="empty">No models match the filters.</div>'}
    </section>`;
  }
  h += '</div>';
  $('#view').innerHTML = h;
  const q = $('#q');
  q.addEventListener('input', e => { state.q = e.target.value; const pos = e.target.selectionStart; ladder(); const n = $('#q'); n.focus(); n.setSelectionRange(pos, pos); });
  $('#max').addEventListener('change', e => { state.max = +e.target.value; ladder(); });
  document.querySelectorAll('[data-f]').forEach(b => b.addEventListener('click', () => { state.fuel = b.dataset.f; ladder(); }));
  document.querySelectorAll('.ln').forEach(a => a.addEventListener('click', e => { e.preventDefault(); document.getElementById('seg-' + a.dataset.seg)?.scrollIntoView({ behavior: 'smooth', block: 'start' }); }));
}

function openModel(id) {
  const m = D.models.find(x => x.id === id);
  if (!m) return;
  const s = D.segments.find(x => x.id === m.seg);
  const peers = D.models.filter(x => x.seg === m.seg && x.id !== m.id).sort((a, b) => Math.abs(a.from - m.from) - Math.abs(b.from - m.from)).slice(0, 4);
  const dr = $('#drawer');
  dr.innerHTML = `<button class="x" aria-label="Close">✕</button>
    <div class="count">${s.rank}. ${esc(s.name)}</div>
    <h2 id="drh" style="margin:4px 40px 0 0;font-size:18px">${esc(m.name)}</h2>
    <div class="big">${priceHTML(m)}<span style="font-size:14px;font-weight:500;color:var(--ink-2)"> onwards</span></div>
    <div class="count">${m.fuels.join(' · ')} · ${m.p === 'e' ? 'estimated price, no current listing found' : 'starting ex-showroom price seen in a listing'} · price checked ${m.price_as_of}${m.price_stale ? ' (over 60 days ago: may be out of date)' : ''}${m.price_src ? ` · <a href="${m.price_src}" target="_blank" rel="noopener">source</a>` : ''}</div>
    ${m.note ? `<div class="note">${esc(m.note)}</div>` : ''}
    ${(() => { const tw = typeof RS !== 'undefined' && RS && RS.twin_of[m.id]; const o = tw ? D.models.find(x => x.id === tw) : peers[0]; return `<div class="chips" style="margin-top:10px"><a class="btn" href="#compare?c=${m.id}${o ? ',' + o.id : ''}">Compare${o ? ' with ' + esc(o.name.replace(/ \(.*\)/, '')) : ''} →</a></div>`; })()}
    <h3>What reviewers say</h3>
    ${m.verdicts.length ? m.verdicts.map(v => `<div class="vc"><div class="top"><span class="pip ${v.ch}">${v.ch[0]}</span>${esc(D.channels[v.ch].name)} · ${esc(v.date)} · <a href="${yt(v.vid)}" target="_blank" rel="noopener">watch</a></div>
      <div class="v">${esc(v.v)}</div>
      ${v.pros ? `<div class="pc"><b>+</b> ${esc(v.pros)}</div>` : ''}${v.cons ? `<div class="pc"><b>−</b> ${esc(v.cons)}</div>` : ''}</div>`).join('')
      : '<div class="note">No verdict yet from the channels studied. Study another channel with the youtube-channel-insights skill to fill this in.</div>'}
    ${m.consensus ? `<h3>Consensus</h3><p class="blurb">${esc(m.consensus)} <a href="https://github.com/harshitgsharma-sketch/Automobiles/blob/main/${esc(m.kfile)}" target="_blank" rel="noopener">Full notes</a></p>` : ''}
    ${typeof modelFacts === 'function' ? modelFacts(m) : ''}
    ${peers.length ? `<h3>Nearby in this segment</h3>${peers.map(p => `<button class="row" data-m="${p.id}"><span class="nm">${esc(p.name)}</span>${pips(p)}<span class="pr">${priceHTML(p)}</span></button>`).join('')}` : ''}
    <div class="note warn">Prices are indicative. Sources disagree and city prices vary; confirm with the maker's site or a dealer.</div>`;
  dr.classList.add('open'); document.body.classList.add('dopen');
  $('.x', dr).addEventListener('click', closeDrawer);
  $('.x', dr).focus();
}
function closeDrawer() { $('#drawer').classList.remove('open'); document.body.classList.remove('dopen'); }

function afford() {
  const sl = D.salary;
  $('#view').innerHTML = `<div class="g2">
    <section class="card"><h2>Budget calculator</h2><p class="hint">Uses Biturbo Media's rule of thumb: EMI no more than 15% of take-home pay. On-road price is taken as ex-showroom + 15%.</p>
      <div class="form">
        <label for="inc">Monthly take-home (₹)</label><input id="inc" type="number" min="10000" step="5000" value="100000">
        <label for="emi">EMI share of income (%)</label><input id="emi" type="number" min="5" max="40" step="1" value="15">
        <label for="dp">Down payment (%)</label><input id="dp" type="number" min="0" max="90" step="5" value="20">
        <label for="yr">Loan tenure (years)</label><input id="yr" type="number" min="1" max="8" step="1" value="5">
        <label for="rt">Interest rate (% a year)</label><input id="rt" type="number" min="0" max="20" step="0.25" value="9">
      </div>
      <div id="out" class="res" style="margin-top:14px"></div>
    </section>
    <section class="card"><h2>Biturbo's salary slabs</h2><p class="hint">From <a href="${yt(sl.video)}" target="_blank" rel="noopener">“I ranked top cars based on your salary”</a> (Nov 2026). The video also carries an ad for global investing.</p>
      <ul>${sl.rules.map(r => `<li>${esc(r)}</li>`).join('')}</ul>
      <div class="tw"><table><thead><tr><th>Monthly income</th><th>Suggested cars</th></tr></thead><tbody>${sl.slabs.map(s => `<tr><td style="white-space:nowrap">${esc(s.income)}</td><td>${esc(s.picks)}</td></tr>`).join('')}</tbody></table></div>
    </section></div>
    <section class="card" style="margin-top:14px"><h2>Models within that budget</h2><p class="hint">Starting ex-showroom price at or below your limit; the variant you want may cost more.</p><div id="fits"></div></section>`;
  const calc = () => {
    const inc = +$('#inc').value || 0, share = (+$('#emi').value || 0) / 100, dp = Math.min(.9, (+$('#dp').value || 0) / 100), n = Math.max(1, +$('#yr').value || 1) * 12, r = (+$('#rt').value || 0) / 1200;
    const emi = inc * share;
    const loan = r ? emi * (1 - Math.pow(1 + r, -n)) / r : emi * n;
    const onroad = loan / (1 - dp);
    const exs = onroad / 1.15 / 1e5; // lakh
    $('#out').innerHTML = `Max EMI <b>₹${Math.round(emi).toLocaleString('en-IN')}</b> a month → loan up to <b>${fmt(loan / 1e5)}</b> → on-road up to <b>${fmt(onroad / 1e5)}</b> → ex-showroom up to <b>${fmt(exs)}</b>.`
      + (inc < 50000 ? `<div class="note warn">Biturbo's advice at this income: skip a new car and buy a ₹2–3 lakh used CNG car.</div>` : '');
    const fits = D.models.filter(m => m.from <= exs);
    $('#fits').innerHTML = fits.length ? D.segments.map(s => { const l = fits.filter(m => m.seg === s.id).sort((a, b) => b.from - a.from); return l.length ? `<h3>${s.rank}. ${esc(s.name)} (${l.length})</h3>${l.map(m => `<button class="row" data-m="${m.id}"><span class="nm">${esc(m.name)}</span>${pips(m)}<span class="pr">${priceHTML(m)}</span></button>`).join('')}` : ''; }).join('') : '<div class="empty">Nothing new fits yet. The cheapest new car starts around ₹3.5 lakh.</div>';
  };
  document.querySelectorAll('.form input').forEach(i => i.addEventListener('input', calc));
  calc();
}

function reviewers() {
  const C = D.channels;
  const n = c => D.models.reduce((a, m) => a + m.verdicts.filter(v => v.ch === c).length, 0);
  $('#view').innerHTML = `<div class="chs">${Object.entries(C).map(([k, c]) => `<section class="card"><div class="sh"><span class="pip ${k}">${k[0]}</span><h2>${esc(c.name)}</h2><span class="band"><a href="https://www.youtube.com/@${esc(c.handle)}" target="_blank" rel="noopener">@${esc(c.handle)}</a></span></div>
      <p class="hint">${esc(c.subs)} subscribers · ${esc(c.videos)} videos · ${c.read} read · ${n(k)} verdicts here</p>
      <p class="blurb">${esc(c.style)}</p><h3>Weighs most</h3><ul>${c.weighs.map(w => `<li>${esc(w)}</li>`).join('')}</ul>
      <h3>Bias check</h3><p class="blurb">${esc(c.bias)}</p>
      ${typeof reviewerCards === 'function' ? reviewerCards(k) : ''}
      <p class="hint" style="margin-top:10px"><a href="https://github.com/harshitgsharma-sketch/Automobiles/blob/main/${esc(c.file)}" target="_blank" rel="noopener">Full channel notes</a></p></section>`).join('')}</div>
    ${typeof agreementBlock === 'function' ? agreementBlock() : ''}`;
}

function about() {
  $('#view').innerHTML = `<section class="card prose"><h2 style="margin-top:0">How this is built</h2>
    <p>The ladder lists the cars on sale in India by segment, from entry hatchbacks to ultra-luxury, with an approximate starting ex-showroom price for each. Reviewer verdicts come from transcripts of YouTube videos read with the <strong>youtube-channel-insights</strong> skill in this repository; each verdict links to its video.</p>
    <h2>Caveats</h2><ul>
      <li><strong>Prices are indicative.</strong> Sources disagree and prices change often. A <span class="est">≈</span> marks an estimate where no current listing was found, and <span class="est">⏱</span> a price last checked more than 60 days ago. Every price has a source and a date in <code>knowledge/research/data/prices.csv</code>. Always confirm with the maker's site or a dealer.</li>
      <li><strong>Coverage is uneven.</strong> Five channels and about 50 videos so far; 60 of the 112 models have at least one verdict. Ultra-luxury cars, most MPVs other than the Carens and Triber, and the smallest hatchbacks are still thin. EV Gyan covers EVs only; Gagan Choudhary covers MPVs, large SUVs and luxury cars.</li>
      <li><strong>Reality check, Cost and Match</strong> come from <code>scripts/build_research.py</code> and the research notes in <code>knowledge/research/</code> (hypotheses, findings, and the raw data with a source for every file). Insurance, service, EV efficiency and some hybrid prices are estimates and marked ≈.</li>
      <li><strong>Video dates are approximate</strong>, worked out from YouTube's “N months ago”.</li>
      <li>Hindi transcripts were read directly or through YouTube's auto-translation; a few figures may be misheard.</li>
      <li>Not financial advice.</li></ul>
    <h2>Price sources (December 2026)</h2><ul>${D.sources.map(s => `<li><a href="${esc(s.u)}" target="_blank" rel="noopener">${esc(s.t)}</a></li>`).join('')}</ul>
    <h2>Update it</h2><p>Edit <code>scripts/build_data.py</code>, then run <code>build_data.py</code>, <code>build_stories.py</code> and <code>build_research.py</code> in <code>scripts/</code>. Study a new channel by giving Claude its @handle. Consensus paragraphs come from <code>knowledge/cars/</code>.</p></section>`;
}

const routes = { stories: () => storiesIndex(), ladder, afford, cost: () => cost(), match: () => match(), compare: () => compare(), reviewers, reality: () => reality(), udaipur: () => udaipur(), pulse: () => pulse(), predictions: () => scorecard(), about };
function route() {
  hideTT(); closeDrawer();
  const h = location.hash.slice(1).split('?')[0] || 'stories';
  const r = h.split('-')[0];
  const key = r === 'story' ? 'stories' : routes[r] ? r : (r === 'seg' ? 'ladder' : 'stories');
  document.querySelectorAll('#tabs a').forEach(a => { const on = a.getAttribute('href') === '#' + key; a.classList.toggle('on', on); on ? a.setAttribute('aria-current', 'page') : a.removeAttribute('aria-current'); });
  const nv = $('#tabs'), on = $('#tabs a.on'); if (on && nv.scrollWidth > nv.clientWidth) nv.scrollLeft = on.offsetLeft - nv.offsetLeft - (nv.clientWidth - on.offsetWidth) / 2;
  if (r === 'story') storyPage(h.slice(6)); else routes[key]();
  if (r !== 'story' && h.includes('-')) setTimeout(() => document.getElementById(h)?.scrollIntoView({ behavior: 'smooth', block: 'start' }), 30);
}

document.addEventListener('click', e => {
  const b = e.target.closest('[data-m]');
  if (b) openModel(b.dataset.m);
});
document.addEventListener('keydown', e => { if (e.key === 'Escape') closeDrawer(); });
window.addEventListener('hashchange', route);

Promise.all([fetch('data/cars.json').then(r => r.json()), fetch('data/stories.json').then(r => r.json()), fetch('data/research.json').then(r => r.json())]).then(([d, st, rs]) => {
  D = d; ST = st; RS = rs;
  $('#foot').innerHTML = `Data updated ${esc(d.updated)} · Reviewer notes from MotorOctane, Biturbo Media and Autocar India · <a href="https://github.com/harshitgsharma-sketch/Automobiles">Source on GitHub</a>`;
  route();
}).catch(() => { $('#view').innerHTML = '<div class="card">Could not load the dashboard data.</div>'; });

// ---------- Stories ----------
let ST = null;
const tt = (() => { const d = document.createElement('div'); d.className = 'tt'; d.setAttribute('role', 'tooltip'); document.body.appendChild(d); return d; })();
function showTT(e, html) {
  tt.innerHTML = html; tt.style.display = 'block';
  const r = e.target.getBoundingClientRect ? e.target.getBoundingClientRect() : { left: e.clientX, top: e.clientY, width: 0 };
  const x = (e.clientX ?? r.left + r.width / 2), y = (e.clientY ?? r.top);
  const w = tt.offsetWidth, h = tt.offsetHeight;
  tt.style.left = Math.max(8, Math.min(innerWidth - w - 8, x - w / 2)) + 'px';
  tt.style.top = Math.max(8, y - h - 12) + 'px';
}
const hideTT = () => { tt.style.display = 'none'; };
const NS = 'http://www.w3.org/2000/svg';
const COLS = ['var(--c1)', 'var(--c2)', 'var(--c3)', 'var(--c4)', 'var(--c5)'];
const nice = v => { const p = Math.pow(10, Math.floor(Math.log10(v))); const n = v / p; return [1, 1.2, 1.6, 2, 2.4, 3, 4, 5, 6, 8, 10].find(s => s >= n) * p; };
const tag = (t, flag) => flag === 'fc' ? ' <i>(forecast)</i>' : flag ? ' <i>(approx.)</i>' : '';
function svgEl(name, attrs, parent) { const e = document.createElementNS(NS, name); for (const k in attrs) e.setAttribute(k, attrs[k]); parent && parent.appendChild(e); return e; }
function hover(el, html) {
  el.setAttribute('tabindex', '0');
  el.addEventListener('mousemove', e => showTT(e, html));
  el.addEventListener('mouseleave', hideTT);
  el.addEventListener('focus', () => { const r = el.getBoundingClientRect(); showTT({ clientX: r.left + r.width / 2, clientY: r.top, target: el }, html); });
  el.addEventListener('blur', hideTT);
}
function axisY(svg, m, W, H, max, unit, steps = 4) {
  for (let i = 0; i <= steps; i++) {
    const v = max * i / steps, y = H - m.b - (H - m.t - m.b) * i / steps;
    svgEl('line', { x1: m.l, x2: W - m.r, y1: y, y2: y, class: 'grid' }, svg);
    const t = svgEl('text', { x: m.l - 6, y: y + 4, 'text-anchor': 'end' }, svg); t.textContent = (+v.toFixed(2)) + (unit === '%' ? '%' : '');
  }
}
function drawBars(host, c) {
  const W = host.clientWidth, H = 240, m = { l: 40, r: 8, t: 16, b: 28 };
  const svg = svgEl('svg', { width: W, height: H, role: 'img', 'aria-label': c.title }); host.appendChild(svg);
  const max = nice(Math.max(...c.data.map(d => d[1])) * 1.08);
  axisY(svg, m, W, H, max, c.unit);
  const band = (W - m.l - m.r) / c.data.length, bw = Math.min(24, band * 0.62);
  const every = band < 30 ? 2 : 1;
  c.data.forEach(([x, v, f], i) => {
    const h = (H - m.t - m.b) * v / max, X = m.l + band * i + (band - bw) / 2, Y = H - m.b - h;
    const r = Math.min(4, h / 2), fc = f === 'fc';
    svgEl('path', { d: `M${X},${H - m.b}V${Y + r}q0,-${r} ${r},-${r}h${bw - 2 * r}q${r},0 ${r},${r}V${H - m.b}Z`, class: fc ? 'fcbar' : f ? 'estbar' : 'bar' }, svg);
    if (i % every === 0 || i === c.data.length - 1) { const t = svgEl('text', { x: X + bw / 2, y: H - m.b + 16, 'text-anchor': 'middle' }, svg); t.textContent = x; }
    if (i === c.data.length - 1 || (i === c.data.length - 2 && c.data[c.data.length - 1][2] === 'fc') || c.data.length <= 3) { const t = svgEl('text', { x: X + bw / 2, y: Y - 6, 'text-anchor': 'middle', class: 'val' }, svg); t.textContent = v + (c.unit === '%' ? '%' : c.unit); }
    const hit = svgEl('rect', { x: m.l + band * i, y: m.t, width: band, height: H - m.t - m.b, class: 'hit' }, svg);
    hover(hit, `<b>${esc(x)}</b>: ${v}${c.unit === '%' ? '%' : ' ' + c.unit}${tag(x, f)}`);
  });
}
function drawLines(host, c) {
  const W = host.clientWidth, H = 260, m = { l: 40, r: 96, t: 16, b: 28 };
  const svg = svgEl('svg', { width: W, height: H, role: 'img', 'aria-label': c.title }); host.appendChild(svg);
  const all = c.series.flatMap(s => s.pts.map(p => p[1]).concat((s.fc || []).map(p => p[1])));
  const max = nice(Math.max(...all) * 1.05);
  axisY(svg, m, W, H, max, c.unit);
  const X = yr => m.l + (W - m.l - m.r) * (yr - c.xmin) / (c.xmax - c.xmin), Y = v => H - m.b - (H - m.t - m.b) * v / max;
  const span = c.xmax - c.xmin, ppy = (W - m.l - m.r) / span, stepYr = [1, 2, 3, 5, 10, 15].find(s => ppy * s >= 46) || 20;
  for (let yr = c.xmin; yr <= c.xmax; yr += stepYr) { const t = svgEl('text', { x: X(yr), y: H - m.b + 16, 'text-anchor': 'middle' }, svg); t.textContent = yr; }
  const lbls = [];
  c.series.forEach((s, si) => {
    const col = COLS[si];
    svgEl('path', { d: s.pts.map((p, i) => (i ? 'L' : 'M') + X(p[0]) + ',' + Y(p[1])).join(''), class: 'ln', style: `stroke:${col}` }, svg);
    if (s.fc) svgEl('path', { d: s.fc.map((p, i) => (i ? 'L' : 'M') + X(p[0]) + ',' + Y(p[1])).join(''), class: 'ln fcln', style: `stroke:${col}` }, svg);
    s.pts.forEach(p => {
      const g = svgEl('circle', { cx: X(p[0]), cy: Y(p[1]), r: 4.5, class: p[2] ? 'pt est' : 'pt', style: `${p[2] ? 'stroke' : 'fill'}:${col}` }, svg);
      const hit = svgEl('circle', { cx: X(p[0]), cy: Y(p[1]), r: 12, class: 'hit' }, svg);
      hover(hit, `<b>${esc(s.name)}</b>, ${p[0]}: ${p[1]}${c.unit}${tag(0, p[2])}`);
    });
    if (s.fc) { const p = s.fc[s.fc.length - 1]; svgEl('circle', { cx: X(p[0]), cy: Y(p[1]), r: 4.5, class: 'pt est', style: `stroke:${col}` }, svg); const hit = svgEl('circle', { cx: X(p[0]), cy: Y(p[1]), r: 12, class: 'hit' }, svg); hover(hit, `<b>${esc(s.name)}</b>, ${p[0]}: ~${p[1]}${c.unit} <i>(scenario)</i>`); }
    const last = s.fc ? s.fc[s.fc.length - 1] : s.pts[s.pts.length - 1];
    lbls.push({ y: Y(last[1]), x: X(last[0]), text: `${s.name} ${last[1]}${c.unit}` });
  });
  lbls.sort((a, b) => a.y - b.y); for (let i = 1; i < lbls.length; i++) if (lbls[i].y - lbls[i - 1].y < 14) lbls[i].y = lbls[i - 1].y + 14;
  lbls.forEach(l => { const t = svgEl('text', { x: l.x + 8, y: l.y + 4, class: 'dl' }, svg); t.textContent = l.text; });
}
function drawStack(host, c) {
  const W = host.clientWidth, rowH = 30, gap = 14, m = { l: Math.min(96, W * 0.26), r: 4, t: 4 };
  const H = m.t + c.rows.length * (rowH + gap);
  const svg = svgEl('svg', { width: W, height: H, role: 'img', 'aria-label': c.title }); host.appendChild(svg);
  const iw = W - m.l - m.r;
  c.rows.forEach(([lab, vals, f], ri) => {
    const y = m.t + ri * (rowH + gap), tot = vals.reduce((a, b) => a + b, 0);
    const t = svgEl('text', { x: 0, y: y + rowH / 2 + 4 }, svg); t.textContent = lab + (f === 'fc' ? ' *' : f ? ' ≈' : '');
    let x = m.l;
    vals.forEach((v, i) => {
      if (!v) return;
      const w = iw * v / tot, ww = Math.max(0, w - 2);
      svgEl('rect', { x, y, width: ww, height: rowH, rx: 3, style: `fill:${COLS[i]}`, class: f === 'fc' ? 'fcseg' : '' }, svg);
      if (ww > 34) { const tx = svgEl('text', { x: x + ww / 2, y: y + rowH / 2 + 4, 'text-anchor': 'middle', class: (i >= 3 || f === 'fc') ? 'inl ondk' : 'inl' }, svg); tx.textContent = Math.round(v) + '%'; }
      const hit = svgEl('rect', { x, y, width: Math.max(ww, 6), height: rowH, class: 'hit' }, svg);
      hover(hit, `<b>${esc(lab)}</b> · ${esc(c.keys[i])}: ${v}%${tag(0, f)}`);
      x += w;
    });
  });
}
function drawPairs(host, c) {
  const W = host.clientWidth, H = 240, m = { l: 40, r: 8, t: 18, b: 28 };
  const svg = svgEl('svg', { width: W, height: H, role: 'img', 'aria-label': c.title }); host.appendChild(svg);
  const max = nice(Math.max(...c.rows.flatMap(r => r[1])) * 1.1);
  axisY(svg, m, W, H, max, c.unit);
  const band = (W - m.l - m.r) / c.rows.length, bw = Math.min(24, band / 4);
  c.rows.forEach(([lab, vals, f], i) => {
    const cx = m.l + band * i + band / 2;
    vals.forEach((v, k) => {
      const h = (H - m.t - m.b) * v / max, X = cx - bw - 1 + k * (bw + 2), Y = H - m.b - h, r = 4;
      svgEl('path', { d: `M${X},${H - m.b}V${Y + r}q0,-${r} ${r},-${r}h${bw - 2 * r}q${r},0 ${r},${r}V${H - m.b}Z`, style: f === 'fc' ? `fill:var(--surface);stroke:${COLS[k]};stroke-width:2` : `fill:${COLS[k]}` }, svg);
      const t = svgEl('text', { x: X + bw / 2, y: Y - 6, 'text-anchor': 'middle', class: 'val' }, svg); t.textContent = v + c.unit;
      const hit = svgEl('rect', { x: X - 3, y: m.t, width: bw + 6, height: H - m.t - m.b, class: 'hit' }, svg);
      hover(hit, `<b>${esc(lab)}</b> · ${esc(c.keys[k])}: ${v} ${c.unit}${tag(0, f)}`);
    });
    const t = svgEl('text', { x: cx, y: H - m.b + 16, 'text-anchor': 'middle' }, svg); t.textContent = lab + (f === 'fc' ? ' (forecast)' : '');
  });
}
function chartLegend(c) {
  const keys = c.type === 'lines' ? c.series.map(s => s.name) : c.keys || [];
  if (keys.length < 2) return '';
  return `<div class="clegend">${keys.map((k, i) => `<span><i class="sw" style="background:${COLS[i]}"></i>${esc(k)}</span>`).join('')}</div>`;
}
function chartTable(c) {
  const fl = f => f === 'fc' ? 'forecast' : f ? 'approx.' : '';
  let rows;
  if (c.type === 'bars') rows = `<tr><th>Period</th><th>Value</th><th></th></tr>` + c.data.map(d => `<tr><td>${esc(d[0])}</td><td>${d[1]}${c.unit === '%' ? '%' : ' ' + c.unit}</td><td>${fl(d[2])}</td></tr>`).join('');
  else if (c.type === 'lines') rows = `<tr><th>Series</th><th>Year</th><th>Value</th><th></th></tr>` + c.series.flatMap(s => s.pts.map(p => `<tr><td>${esc(s.name)}</td><td>${p[0]}</td><td>${p[1]}${c.unit}</td><td>${fl(p[2])}</td></tr>`).concat(s.fc ? [`<tr><td>${esc(s.name)}</td><td>${s.fc[s.fc.length - 1][0]}</td><td>~${s.fc[s.fc.length - 1][1]}${c.unit}</td><td>scenario</td></tr>`] : [])).join('');
  else rows = `<tr><th></th>${c.keys.map(k => `<th>${esc(k)}</th>`).join('')}<th></th></tr>` + c.rows.map(r => `<tr><td>${esc(r[0])}</td>${r[1].map(v => `<td>${v}</td>`).join('')}<td>${fl(r[2])}</td></tr>`).join('');
  return `<details class="dt"><summary>Show data table</summary><div class="tw"><table>${rows}</table></div></details>`;
}
const DRAW = { bars: drawBars, lines: drawLines, stack: drawStack, pairs: drawPairs };
function renderCharts() { document.querySelectorAll('[data-chart]').forEach(h => { const s = ST.stories.find(x => x.id === h.dataset.chart); h.innerHTML = ''; DRAW[s.chart.type](h, s.chart); }); }
let rzT; window.addEventListener('resize', () => { clearTimeout(rzT); rzT = setTimeout(() => { if (document.querySelector('[data-chart]')) renderCharts(); }, 150); });

function storiesIndex() {
  $('#view').innerHTML = `<section class="intro"><h2>How India's car market got here, and where it is going</h2>
    <p>Seven stories, each covering about 25 years of history (2000–2026) and an outlook to the early 2030s with three scenarios. Numbers come from SIAM, FADA and industry reports and are linked in each story; approximate figures are marked.</p></section>
    ${typeof rulesBand === 'function' ? rulesBand() : ''}
    <h2 class="sech">Seven stories</h2><div class="stgrid">${ST.stories.map((s, i) => `<a class="card stc" href="#story-${s.id}"><div class="count">Story ${i + 1}</div><h2>${esc(s.title)}</h2>
      <div class="big2">${esc(s.hero[0][0])}</div><div class="count">${esc(s.hero[0][1])}</div><p class="blurb">${esc(s.deck)}</p><span class="more">Read the story →</span></a>`).join('')}</div>`;
}
function storyPage(id) {
  const i = ST.stories.findIndex(s => s.id === id); if (i < 0) return storiesIndex();
  const s = ST.stories[i], prev = ST.stories[i - 1], next = ST.stories[i + 1];
  const est = s.chart.type === 'lines' ? s.chart.series.some(x => x.pts.some(p => p[2])) : (s.chart.data || s.chart.rows).some(r => r[2] === 1);
  const segName = id => (D.segments.find(x => x.id === id) || {}).name || id;
  $('#view').innerHTML = `<a class="back" href="#stories">← All stories</a>
    <div class="count" style="margin-top:8px">Story ${i + 1} of ${ST.stories.length}</div>
    <h2 class="sth">${esc(s.title)}</h2><p class="deck">${esc(s.deck)}</p>
    <div class="kpis k3">${s.hero.map(h => `<div class="card kpi"><div class="v">${esc(h[0])}</div><div class="l">${esc(h[1])}</div></div>`).join('')}</div>
    <section class="card"><h2>${esc(s.chart.title)}</h2>
      <p class="hint">${est ? 'Lighter or hollow marks are approximate. ' : ''}${JSON.stringify(s.chart).includes('"fc"') ? 'Outlined or dashed marks are forecasts or scenarios. ' : ''}Hover or tab to a mark for its value.</p>
      ${chartLegend(s.chart)}<div class="chart" data-chart="${s.id}"></div>${chartTable(s.chart)}</section>
    <div class="g2 mt"><section class="card"><h3 class="h3t">Then · 2000s</h3><p>${esc(s.then)}</p><h3 class="h3t">Now · 2026</h3><p>${esc(s.now)}</p></section>
      <section class="card"><h3 class="h3t">Timeline</h3><ol class="tl">${s.timeline.map(t => `<li><b>${esc(t[0])}</b><span>${esc(t[1])}</span></li>`).join('')}</ol></section></div>
    <section class="card mt"><h3 class="h3t">Next 5–10 years</h3><p>${esc(s.next)}</p>
      <div class="scn">${s.scenarios.map((sc, k) => `<div class="sc ${k === 1 ? 'base' : ''}"><div class="count">${esc(sc[0])}</div><div class="scv">${esc(sc[1])}</div><div class="blurb">${esc(sc[2])}</div></div>`).join('')}</div>
      <h3 class="h3t">Signals to watch</h3><ul class="watch">${s.watch.map(w => `<li>${esc(w)}</li>`).join('')}</ul></section>
    <section class="card mt"><h3 class="h3t">On the ladder today</h3><p class="blurb">${esc(s.links.text)}</p><div class="chips">${s.links.segs.map(g => `<button class="btn" data-goseg="${g}">${esc(segName(g))} →</button>`).join('')}</div>
      <h3 class="h3t">Sources</h3><ul class="src">${s.sources.map(x => `<li><a href="${esc(x.u)}" target="_blank" rel="noopener">${esc(x.t)}</a></li>`).join('')}</ul></section>
    <nav class="pn" aria-label="More stories">${prev ? `<a href="#story-${prev.id}">← ${esc(prev.title)}</a>` : '<span></span>'}${next ? `<a href="#story-${next.id}">${esc(next.title)} →</a>` : ''}</nav>`;
  renderCharts();
  window.scrollTo(0, 0);
}
document.addEventListener('click', e => {
  const g = e.target.closest('[data-goseg]');
  if (!g) return;
  location.hash = 'ladder';
  setTimeout(() => document.getElementById('seg-' + g.dataset.goseg)?.scrollIntoView({ behavior: 'smooth', block: 'start' }), 60);
});
