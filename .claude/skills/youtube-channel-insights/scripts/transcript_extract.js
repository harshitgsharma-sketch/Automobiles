// Run in the built-in browser right after navigating to https://www.youtube.com/watch?v=<id> (javascript_tool).
// Opens the page's own "Show transcript" panel (YouTube serves auto-translated English for many Hindi videos)
// and returns a compact extract instead of the whole transcript, to save context.
// MODE: 'method' keeps passages with the creator's reasoning: how they judge a car, a company or the market
// (specs, costs, sales, margins, valuation, EV/tech, policy). 'calls' keeps passages that pair a number with a
// prediction word (sales/share/price forecasts, buy/sell, "by 2030"), plus the closing lines, where creators usually
// state their view. 'full' returns everything (long videos are big). The filters are English-only: for Hindi or
// Hinglish transcripts use 'full' and slice, e.g. T.slice(0, 70).
// Adapted from the Time-Cycles skill of the same name (same page logic, automotive keywords).
const MODE = 'method';
const CAP = 9000;
const sleep = ms => new Promise(r => setTimeout(r, ms)); await sleep(3000);
if (document.body.innerText.includes('Members-only content')) { 'MEMBERS ONLY' } else {
  document.querySelector('#description-inline-expander #expand, tp-yt-paper-button#expand')?.click(); await sleep(700);
  [...document.querySelectorAll('button')].find(b => /Show transcript/i.test(b.innerText))?.click();
  let segs = []; for (let i = 0; i < 15; i++) { await sleep(1000); segs = [...document.querySelectorAll('ytd-transcript-segment-renderer, transcript-segment-view-model')]; if (segs.length) break; }
  const T = segs.map(s => s.innerText.replace(/\s+/g, ' ').trim().replace(/^(\d+:\d+(:\d+)?)\s+[\d a-z,]+?(seconds?|minutes?|hours?)\s/, '[$1] '));
  let body;
  if (!T.length) body = 'NO TRANSCRIPT';
  else if (MODE === 'full') body = T.join(' ');
  else if (MODE === 'method') {
    const kw = /verdict|recommend|should (you )?buy|worth|value for money|vfm|pros|cons|plus|minus|problem|issue|complain|ride|handling|steering|suspension|nvh|refinement|gearbox|dct|amt|cvt|torque|power|boot|rear seat|ground clearance|build quality|features|adas|service|maintenance|variant|on.road|ex.showroom|because|reason|the way (i|we)|framework|checklist|compare|versus|\bvs\b|depreciat|resale|ownership|running cost|cost per|mileage|range|efficien|battery|cell|charging|hybrid|\bev\b|electric|ice\b|platform|supplier|margin|ebitda|volume|sales|market share|dispatch|registration|vahan|siada|inventory|discount|price hike|valuation|p\/?e\b|order book|capex|subsid|pli|fame|tariff|duty|emission|safety|ncap|recall|cycle|season|festive|repeat|pattern|indicator|signal|ratio/i;
    const keep = new Set(); T.forEach((t, i) => { if (kw.test(t)) { keep.add(i - 1); keep.add(i); keep.add(i + 1); } });
    body = [...keep].filter(i => i >= 0 && i < T.length).sort((a, b) => a - b).map(i => T[i]).join(' ');
  } else {
    const lvl = /\d+(\.\d+)?\s?(%|percent|lakh|crore|units|rs|₹|\$|k\b|million|billion)|₹\s?\d|\$\s?\d|\b20[2-4]\d\b|\b\d{1,2}[,.]?\d{3}\b/i;
    const dir = /will|going to|expect|predict|forecast|target|by 20|next year|bull|bear|buy|sell|accumulate|avoid|crash|correction|rally|upside|downside|overvalued|undervalued|grow|decline|double|halve|overtake|launch|higher|lower/i;
    const sc = T.filter(t => lvl.test(t) && dir.test(t)).slice(0, 8).join(' ');
    body = sc.slice(0, 900) + ' ... END: ' + T.slice(-7).join(' ').slice(0, 700);
  }
  // A transcript in Devanagari script with English words spelled out phonetically is garbled auto-captioning: skip it.
  document.title.slice(0, 60) + ' | segs=' + T.length + '\n' + body.slice(0, CAP);
}
