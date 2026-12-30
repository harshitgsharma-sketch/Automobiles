// India Car Ladder: monthly market pulse (data/pulse.json, built by scripts/build_pulse.py), in English or Hindi,
// with share cards drawn on a canvas: square 1080×1080 for chats, tall 1080×1920 for a WhatsApp status.
let PULSE = null, PLANG = localStorage.getItem('pulseLang') || 'en';
async function pulse() {
  if (!PULSE) { $('#view').innerHTML = '<p class="hint">Loading…</p>'; PULSE = await fetch('data/pulse.json').then(r => r.json()); }
  const hi = PLANG === 'hi';
  $('#view').innerHTML = `<section class="intro" ${hi ? 'lang="hi"' : ''}><h2>${hi ? 'बाज़ार की नब्ज़' : 'Market pulse'}</h2>
    <p>${hi ? 'हर महीने FADA के खुदरा आंकड़ों से: किसकी हिस्सेदारी बढ़ी-घटी, कौन सी भविष्यवाणियाँ तय हुईं, और दाम।' : 'Every month, from FADA retail data: who gained and lost share, which predictions settled, and prices.'}
    <a href="pulse.xml">RSS</a></p>
    <div class="row" style="display:flex;gap:10px;flex-wrap:wrap"><span class="seg" role="group" aria-label="Language">
      <button type="button" data-pl="en" aria-pressed="${!hi}">English</button><button type="button" data-pl="hi" aria-pressed="${hi}" lang="hi">हिंदी</button></span></div></section>
    <div class="grid">${PULSE.notes.map(n => `<section class="card" id="pulse-${n.month}" ${hi ? 'lang="hi"' : ''}><h2>${esc(hi ? n.title_hi : n.title_en)}</h2>
      ${(hi ? n.hi : n.en).map(t => `<p class="blurb">${esc(t)}</p>`).join('')}
      <p class="hint">${hi ? 'स्रोत' : 'Source'}: <a href="${esc(n.source)}" rel="noopener">FADA</a></p>
      <div class="row" style="display:flex;gap:8px;flex-wrap:wrap"><button type="button" class="btn" data-card="${n.month}" data-z="1080">${hi ? 'चैट के लिए तस्वीर' : 'Image for chats'}</button>
      <button type="button" class="btn" data-card="${n.month}" data-z="1920">${hi ? 'WhatsApp स्टेटस के लिए' : 'Image for WhatsApp status'}</button></div></section>`).join('')}</div>`;
  document.querySelectorAll('[data-pl]').forEach(b => b.onclick = () => { PLANG = b.dataset.pl; localStorage.setItem('pulseLang', PLANG); pulse(); });
  document.querySelectorAll('[data-card]').forEach(b => b.onclick = () => shareCard(PULSE.notes.find(n => n.month === b.dataset.card), +b.dataset.z));
}
function wrapText(ctx, text, x, y, maxW, lh) {
  const words = text.split(' '); let line = '';
  for (const w of words) { const t = line ? line + ' ' + w : w; if (ctx.measureText(t).width > maxW && line) { ctx.fillText(line, x, y); y += lh; line = w; } else line = t; }
  if (line) { ctx.fillText(line, x, y); y += lh; }
  return y;
}
function shareCard(n, h) {
  const hi = PLANG === 'hi', W = 1080, c = document.createElement('canvas'); c.width = W; c.height = h;
  const x = c.getContext('2d'), font = hi ? '"Noto Sans Devanagari", "Mangal", sans-serif' : 'system-ui, -apple-system, sans-serif';
  x.fillStyle = '#fcfcfb'; x.fillRect(0, 0, W, h); x.fillStyle = '#0b0b0b'; x.fillRect(0, 0, W, 14);
  let y = h > 1200 ? 220 : 120;
  x.fillStyle = '#0b0b0b'; x.font = `700 64px ${font}`; y = wrapText(x, hi ? n.title_hi : n.title_en, 80, y, W - 160, 78) + 30;
  const big = n.market.slice(0, 3);
  x.font = `600 40px ${font}`;
  big.forEach(m => { const lab = { PV: hi ? 'कारें और SUV' : 'Cars and SUVs', '2W': hi ? 'दोपहिया' : 'Two-wheelers', TRAC: hi ? 'ट्रैक्टर' : 'Tractors' }[m.cat];
    x.fillStyle = '#555'; x.fillText(lab, 80, y); x.fillStyle = m.yoy_pct >= 0 ? '#1a7f37' : '#b42318'; x.font = `700 56px ${font}`; x.fillText((m.yoy_pct > 0 ? '+' : '') + m.yoy_pct + '%', W - 380, y + 6); x.font = `600 40px ${font}`; y += 84; });
  y += 20; x.fillStyle = '#222'; x.font = `400 36px ${font}`;
  (hi ? n.hi : n.en).slice(1, h > 1200 ? 6 : 3).forEach(t => { y = wrapText(x, t, 80, y, W - 160, 50) + 18; });
  x.fillStyle = '#777'; x.font = `400 28px ${font}`;
  x.fillText((hi ? 'स्रोत: FADA खुदरा आंकड़े · ' : 'Source: FADA retail data · ') + 'India Car Ladder', 80, h - 70);
  c.toBlob(b => { const a = document.createElement('a'); a.href = URL.createObjectURL(b); a.download = `pulse-${n.month}-${PLANG}-${h === 1080 ? 'square' : 'status'}.png`; a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 2000); }, 'image/png');
}
