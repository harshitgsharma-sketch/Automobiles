// India Car Ladder: views that join the research back into the dashboard.
// Landing-page buyer rules, the Compare view, reviewer report cards and shareable links.
// Loaded after app.js and research.js and uses their helpers (D, RS, esc, fmt, priceHTML, pips, yt, CHN).
const GH = 'https://github.com/harshitgsharma-sketch/Automobiles/blob/main/';
const Q = () => new URLSearchParams(location.hash.split('?')[1] || '');
const setQ = (path, params) => { const s = new URLSearchParams(params).toString().replace(/%2C/g, ','); history.replaceState(null, '', '#' + path + (s ? '?' + s : '')); };
const short = n => n.replace(/ \(.*\)/, '');
const sentMark = v => v == null ? '' : v > 1 ? '++' : v > 0 ? '+' : v < 0 ? '−' : '0';

// ---------- landing page: what the data says before you buy ----------
function rulesBand() {
  if (!RS) return '';
  const BE = RS.break_even, S = RS.ncap_summary, sw = RS.history.find(h => /Swift/.test(h.model));
  const realCut = sw ? Math.round((1 - sw.now / sw.real) * 100) : null;
  const maxDisc = Math.max(...RS.discounts.rows.filter(r => r.pct != null).map(r => r.pct));
  const tw = RS.twins.filter(t => t.mb === 'Toyota').map(t => ({ ...t, r: t.sa / t.sb })).sort((x, y) => y.r - x.r)[0];
  const P = RS.predictions, hits = P.filter(p => p.status === 'hit').length;
  const spread = RS.spreads.filter(s => s.year === 2026).map(s => s.x), sp = spread.length ? (spread.reduce((a, b) => a + b, 0) / spread.length).toFixed(2) : null;
  const rules = [
    [RS.mileage.mean_gap + '%', 'Real mileage averages this far below the brochure figure in Autocar\'s tests. Budget fuel on the tested number.', '#reality-mileage', 'Mileage tests'],
    [RS.cost.checks.dep_share + '%', 'of a petrol SUV\'s five-year cost is depreciation, more than its fuel. The price you pay matters more than its mileage.', '#cost', 'Cost of ownership'],
    [BE.CNG + ' km', `a month is enough for CNG to beat petrol over five years. EV needs ${BE.EV.toLocaleString('en-IN')}, diesel ${BE.Diesel.toLocaleString('en-IN')}, a strong hybrid ${BE['Strong hybrid'].toLocaleString('en-IN')}.`, '#cost', 'Break-even'],
    [`${S.five}/${S.n}`, 'Bharat NCAP results are 5 stars, but testing is voluntary. Ask whether a car was tested at all.', '#reality-ncap', 'Who gets tested'],
    ['ρ ' + RS.newness.rho_age, 'Comparison rankings follow how new a car is, not what sells or lasts. Follow the reviewer whose priorities match yours.', '#match', 'Find your reviewer'],
    [tw.r.toFixed(1) + '×', `${tw.a}s sold for every identical ${tw.b}: buyers follow the dealer, not the badge. Check both badges' prices and the nearer service centre.`, '#reality-twins', 'Badge twins'],
    [maxDisc + '%', 'Largest December offer on a slow seller. Big discounts mean high stock, not an old car, so check offers on cars that aren\'t selling.', '#reality-discounts', 'Year-end offers'],
    [realCut != null ? '−' + realCut + '%' : '', `Inflation-adjusted, a base Swift costs this much less than in 2005. The extra money now goes on top variants, about ${sp}× the base price.`, '#story-real', 'Cars got cheaper'],
  ];
  return `<section class="rules" aria-labelledby="rules-h"><div class="sh"><h2 id="rules-h">Before you buy: what the data says</h2><span class="band"><a href="#reality">All ten tests →</a></span></div>
    <div class="rgrid">${rules.map(r => `<a class="card rc" href="${r[2]}"><div class="v">${esc(r[0])}</div><p>${esc(r[1])}</p><span class="more">${esc(r[3])} →</span></a>`).join('')}</div>
    <p class="hint">Reviewers called <a href="#predictions">${hits} of ${P.length}</a> checkable claims right so far. Tools: <a href="#afford">what you can afford</a> · <a href="#cost">what it really costs</a> · <a href="#match">which car fits you</a> · <a href="#compare">compare cars</a>.</p></section>`;
}

// ---------- Compare ----------
function profile(id) { return (RS.match.models.find(x => x.id === id) || {}).a || null; }
function compare() {
  let ids = (Q().get('c') || '').split(',').filter(id => D.models.some(m => m.id === id)).slice(0, 3);
  if (!ids.length) ids = ['creta', 'seltos', 'sierra'];
  const picker = (sel, i) => `<select data-ci="${i}" aria-label="Car ${i + 1}"><option value="">${i ? '+ Add a car' : 'Choose a car'}</option>${D.segments.map(s => { const l = D.models.filter(m => m.seg === s.id).sort((a, b) => a.from - b.from); return l.length ? `<optgroup label="${esc(s.name)}">${l.map(m => `<option value="${m.id}" ${m.id === sel ? 'selected' : ''}>${esc(m.name)} · ${fmt(m.from)}</option>`).join('')}</optgroup>` : ''; }).join('')}</select>`;
  const ms = ids.map(id => D.models.find(m => m.id === id));
  const seg = m => D.segments.find(s => s.id === m.seg);
  const dims = RS.match.dims.concat([['resale', 'Resale value']]);
  const fact = (m, label) => { const tmp = document.createElement('div'); tmp.innerHTML = modelFacts(m); tmp.querySelectorAll('.fact i').forEach(i => i.remove()); const f = [...tmp.querySelectorAll('.fact')].filter(x => x.querySelector('b').textContent === label).map(x => x.querySelector('span').innerHTML); return f.length ? f.join('<br>') : '<span class="count">—</span>'; };
  const ag = id => RS.agreement.rows.find(r => r.id === id);
  const rows = [
    ['Starting price', m => `<span class="big3">${priceHTML(m)}</span><div class="count">${m.p === 'e' ? 'estimate' : 'ex-showroom, 2026 listing'}</div>`],
    ['Segment', m => `${esc(seg(m).name)} <span class="count">${esc(seg(m).band)}</span>`],
    ['Fuels', m => esc(m.fuels.join(' · '))],
    ...Object.keys(D.channels).map(c => [D.channels[c].name, m => { const v = m.verdicts.filter(x => x.ch === c); const s = RS.sent[m.id + '|' + c]; return v.length ? v.map(x => `<span class="sn s${s}">${sentMark(s)}</span> ${esc(x.v)} <a href="${yt(x.vid)}" target="_blank" rel="noopener">watch</a>`).join('<br>') : '<span class="count">not reviewed</span>'; }]),
    ['Do reviewers agree?', m => { const r = ag(m.id); return r ? `<span class="st ${r.kind}">${r.kind}</span>` : `<span class="count">${m.verdicts.length ? 'one channel only' : '—'}</span>`; }],
    ['Consensus', m => m.consensus ? `${esc(m.consensus)} <a href="${GH + m.kfile}" target="_blank" rel="noopener">notes</a>` : '<span class="count">—</span>'],
    ['Bharat NCAP', m => fact(m, 'Bharat NCAP')],
    ['Real mileage', m => fact(m, 'Real mileage')],
    ['Variant spread', m => fact(m, 'Variant spread')],
    ['December offer', m => fact(m, 'December offer')],
    ['Badge twin', m => fact(m, 'Badge twin')],
    ['Engine family', m => fact(m, 'Engine family')],
    ['Match profile', m => { const a = profile(m.id); return a ? `<div class="prof">${dims.map(([k, n]) => `<div class="pr1"><span>${esc(n)}</span><i><b style="width:${(a[k] ?? 0) * 100}%" class="${a[k] == null ? 'unk' : ''}"></b></i><em>${a[k] == null ? '?' : Math.round(a[k] * 100)}</em></div>`).join('')}</div>` : '<span class="count">over ₹30 lakh, not scored</span>'; }],
  ];
  $('#view').innerHTML = `<section class="intro"><h2>Compare cars side by side</h2><p>Up to three models, with every reviewer verdict, the consensus, crash test, real mileage, variant spread, offers and the Match profile in one table. The link in the address bar keeps your selection, so you can share it.</p></section>
    <div class="filters cpick">${[0, 1, 2].map(i => picker(ids[i], i)).join('')}<button class="btn" id="cshare">Copy link</button></div>
    <section class="card"><div class="tw"><table class="cmp"><thead><tr><th></th>${ms.map(m => `<th><button class="lnk" data-m="${m.id}">${esc(m.name)}</button> ${pips(m)}</th>`).join('')}</tr></thead>
      <tbody>${rows.map(([n, f]) => `<tr><th scope="row">${esc(n)}</th>${ms.map(m => `<td>${f(m)}</td>`).join('')}</tr>`).join('')}</tbody></table></div>
      <p class="hint" style="margin-top:8px">Verdict marks: ++ top pick, + positive, 0 mixed, − negative or skipped. Match profile is 0–100 on the scale used in <a href="#match">Match</a>; "?" means no data (Match counts it as 45).</p></section>`;
  setQ('compare', { c: ids.join(',') });
  document.querySelectorAll('[data-ci]').forEach(s => s.addEventListener('change', () => {
    const v = [...document.querySelectorAll('[data-ci]')].map(x => x.value).filter(Boolean);
    setQ('compare', { c: [...new Set(v)].join(',') }); compare();
  }));
  $('#cshare').addEventListener('click', e => copyLink(e.target));
}
function copyLink(btn) {
  const done = ok => { btn.textContent = ok ? 'Link copied' : 'Copy the address bar'; setTimeout(() => { btn.textContent = 'Copy link'; }, 1800); };
  navigator.clipboard ? navigator.clipboard.writeText(location.href).then(() => done(true), () => done(false)) : done(false);
}

// ---------- Reviewers: report cards from the research ----------
function reviewerCards(k) {
  if (!RS || !RS.cards) return '';
  const c = RS.cards[k], w = RS.match.channels[k], dims = RS.match.dims;
  const pr = c.pred, prn = pr.hit + pr.miss + (pr.partial || 0) + pr.open + pr.unclear;
  const nm = id => short((D.models.find(m => m.id === id) || { name: id }).name);
  return `<h3>Report card</h3><div class="facts">
    <div class="fact"><b>Coverage</b><span>${c.n} models rated, ${c.top} as a top pick, ${c.neg} negative or skipped${c.negs.length ? ` (${c.negs.map(id => `<button class="lnk" data-m="${id}">${esc(nm(id))}</button>`).join(', ')})` : ''}</span></div>
    <div class="fact"><b>Predictions</b><span>${prn ? `${pr.hit} of ${prn} came true${pr.partial ? `, ${pr.partial} partly` : ''}${pr.open ? `, ${pr.open} open` : ''}${pr.unclear ? `, ${pr.unclear} unclear` : ''}` : 'none logged'} · <a href="#predictions">details</a></span></div>
    <div class="fact"><b>Clashes</b><span>${c.clashes.length ? c.clashes.map(id => `<button class="lnk" data-m="${id}">${esc(nm(id))}</button>`).join(', ') : 'none with the other channels'}</span></div>
    ${w ? `<div class="fact"><b>What it rewards</b><span><span class="prof">${dims.map(([d, n]) => `<span class="pr1"><span>${esc(n)}</span><i><b style="width:${(w[d] || 0) / 0.45 * 100}%"></b></i><em>${Math.round((w[d] || 0) * 100)}%</em></span>`).join('')}</span></span></div>` : '<div class="fact"><b>What it rewards</b><span class="count">Not weighted yet: the Match view uses the first three channels only.</span></div>'}
  </div>`;
}
function agreementBlock() {
  const A = RS.agreement, nm = r => short(r.name);
  const by = k => A.rows.filter(r => r.kind === k);
  const who = (r, f) => Object.entries(r.s).filter(([, v]) => f(v)).map(([c]) => D.channels[c].name).join(' and ');
  return `<section class="card mt"><h2>Where they agree and clash</h2><p class="hint">All ${A.rows.length} models reviewed by two or more channels, from each verdict's tone. Open a car for the verdicts.</p>
    <div class="g3">
      <div><h3><span class="st agree">agree</span> ${by('agree').length}</h3>${by('agree').map(r => `<button class="lnk" data-m="${r.id}">${esc(nm(r))}</button>`).join(', ')}</div>
      <div><h3><span class="st partly">partly</span> ${by('partly').length}</h3>${by('partly').map(r => `<button class="lnk" data-m="${r.id}">${esc(nm(r))}</button>`).join(', ')}</div>
      <div><h3><span class="st disagree">clash</span> ${by('disagree').length}</h3><ul class="plain">${by('disagree').map(r => `<li><button class="lnk" data-m="${r.id}">${esc(nm(r))}</button>: ${esc(who(r, v => v > 0))} for, ${esc(who(r, v => v < 0))} against</li>`).join('')}</ul></div>
    </div>
    <p class="blurb">Every clash is the same split: Biturbo's reliability-and-service view against MotorOctane's feature checklist. MotorOctane's mid-size ranking also tracks how new each car is (ρ ${RS.newness.rho_age}), not sales. Biturbo's dependability order partly reflects the service network: it ranks the Toyota twins top but not the identical Marutis. More in <a href="#reality">Reality check</a>; full notes in <a href="${GH}knowledge">knowledge/</a>.</p></section>`;
}
