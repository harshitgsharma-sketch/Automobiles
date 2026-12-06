---
name: youtube-channel-insights
description: Study a car / automobile YouTube channel (given a channel URL or @handle) - list every video, read the public transcripts, map how the creator judges cars (criteria, recurring likes and dislikes, biases), pull out their verdicts on specific models and their buying advice, compare with channels already studied in this repo, and write it into knowledge/. Use when the user shares a car or auto YouTube channel or asks "what can we learn from this channel", "what do reviewers say about <car>", or "how reliable is this reviewer".
---

# YouTube car channel → knowledge for the Automobiles repo

Goal: turn a car channel's videos into (1) a map of **how the creator judges a car**, (2) their **verdicts on specific models** (what they liked, what they flagged, who it suits), (3) their **buying advice** and predictions, and (4) a cross-channel view: where reviewers agree, where they disagree, and who seems biased. A reviewer's opinion is evidence, not truth; consensus across independent reviewers counts more than one loud verdict.

Adapted from the Time-Cycles skill of the same name (same browser method; the domain and the outputs changed).

## 0. Ground rules (learned the hard way)

- Use the **built-in browser** (`mcp__Claude_Browser__*`). Load the `anthropic-skills:built-in-browser` skill first if it isn't loaded.
- **Transcripts come from the page's own "Show transcript" panel**, opened by clicking (`scripts/transcript_extract.js` does it). Don't call YouTube's internal `get_transcript`/`timedtext` endpoints: timedtext returns an empty body and the internal API was refused by the permission classifier. Installing yt-dlp was also refused; only use it, or `youtube-transcript-api`, with the user's explicit OK.
- **Members-only videos can't be read.** Don't ask for the user's password. Record how many were skipped.
- Indian channels often speak **Hindi/Hinglish**. The `method`/`calls` keyword filters are English-only: use `MODE = 'full'` with a slice (segments 0–70 ≈ 5,000 chars, plus the last ~20 where the verdict usually is) and read the Hindi directly. Garbled auto-captions (English words spelled phonetically in Devanagari, wrong numbers) → drop the numbers, keep the gist, or skip the video and say so.
- **Big channels (1,000+ videos):** don't scroll the whole grid. Fetch the channel's own search page per topic inside the page (`fetch('/@<handle>/search?query=review')`, then regex `ytInitialData` for videoId, title, publishedTimeText, viewCountText). A few queries (review, comparison, long term, which car to buy, ownership, problems) find the core videos.
- **Shorts and live streams** live on `/shorts` and `/streams`; ignore them unless the channel is shorts-only.
- Channels with hundreds of videos overflow tool output if you print every title: filter titles **inside the page** (regex on `window.__V`) and print only matches.
- A tab scrolled through thousands of cards can stop rendering watch-page metadata: open a fresh tab.
- **Check you have the right channel** (handle, subscriber count, recent titles) before inventorying.
- On the newer grid, views and age are in each card's `innerText` lines, not `#metadata-line`.
- **Sponsored content:** note when a video says "sponsored", "in association with", "paid partnership" or the car was a manufacturer drive event. It matters for the bias check.
- Keep context small: use the extract modes, not full transcripts, unless a video is central.

## 1. Inventory the channel

1. `navigate` to `https://www.youtube.com/@<handle>/videos` (or use the search-page method above for big channels).
2. Run `scripts/list_videos.js` with `javascript_tool`. On big channels it outlives the 45 s limit; poll `window.__V` in a follow-up call, then print the one-line-per-video listing (date | P/M | id | title) as described in the script's comment.
3. Triage by title into: **review** (single car, first drive, road test), **comparison** (A vs B, "which to buy"), **long-term / ownership** (after X km, problems, service cost), **buying guide** (best cars under ₹X, segment roundups), **news / launch / spy** (prices, upcoming), **explainer** (tech: DCT vs AMT, ADAS, EV range), **other** (vlogs, events, motorcycles if the scope is cars). Note the date range, video count, upload cadence, language, and members-only count.

## 2. Read the core videos

Pick ~15–25 videos per channel: the most-viewed reviews and comparisons, every long-term/ownership video you can, the buying guides, and a spread of old and new so changes in taste show up. Prefer cars still on sale.

For each: `navigate`, run `scripts/transcript_extract.js`. Default `MODE = 'verdict'` (closing lines + English/Hindi problem and verdict words, ~3,000 chars): car reviewers state the verdict in the last 1–2 minutes, so this captures most of the value cheaply. Use `'method'` for explainers, `'calls'` for launches and predictions, `'full'` sliced only when a video is central. Batch 4 videos per `browser_batch`. Also capture the description (sponsor disclosures, prices quoted).

Learned on the first run (2026-12-06):
- Many Hindi videos get **English auto-translated captions** in the transcript panel; others stay Devanagari. Both read fine.
- In the English output, drop "no problem / not a problem" lines from the keyword hits: MotorOctane says it constantly, and those lines drown out the real issues.
- **"Top 5" / ranking videos:** the ranks are spoken ("नंबर थ्री", "number three"). Find the segments with नंबर/number and pull the Latin-script brand names from the next 2–3 segments: `t.match(/नंबर \S+|number \S+|[A-Z][\w-]+( [A-Z0-9][\w-]+)*/g)`.
- Inventory helper for big channels: define `window.__S = async (handle, queries) => …` that fetches `/@handle/search?query=q`, parses `var ytInitialData = {...};` and walks it for `videoRenderer` (id, publishedTimeText, viewCountText, lengthText, title). Drop Shorts by `lengthText` under 2:00. Eight queries (review, comparison, vs, long term, ownership, which car to buy, top 5, problems) were enough for each channel.
- Record dates as approximate months from "N months ago" (today minus N).

Record:
- **Judging framework:** the criteria they always check and how they weigh them (e.g. ride quality over features; safety rating as a gate; resale; service network; running cost per km). One line each.
- **Recurring likes / dislikes and blind spots** (e.g. always forgives AMT jerkiness, never mentions rear-seat comfort, dismisses EVs).
- **Per-model verdicts:** car + variant + date, verdict (buy / buy with caveats / skip / depends), top pros, top cons, who it suits, price quoted. Short quote as evidence (under 15 words).
- **Buying advice and predictions:** "wait for the facelift", "prices will rise", "this will outsell X", "EVs will be N% by 2030" - dated, with the stated horizon.
- **Bias signals:** sponsorship share, brand-skew in coverage and verdicts, how often the verdict is negative at all.

## 3. Compare with what the repo already knows

Read before writing, so knowledge accumulates instead of duplicating:
- `knowledge/README.md` (channels studied, rubric, layout)
- `knowledge/channels/*.md` (other channels' frameworks and biases)
- `knowledge/cars/*.md` (per-model consensus files)
- `knowledge/predictions.csv` (dated predictions already logged)
- `grep -ril <model or keyword> knowledge` for anything specific

For each model verdict, mark: **agrees with consensus**, **disagrees** (say on what), or **new model** (no file yet).

## 4. Write it into the repo

- `knowledge/channels/<handle>.md` - what the channel is (language, cadence, audience, size), the judging framework, recurring likes/dislikes, bias check, the videos read (date | id | title | type), what was skipped and why.
- `knowledge/cars/<make>-<model>.md` - create or update one file per model with verdicts: a table of reviewer | date | video id | verdict | pros | cons | price, then a short **consensus** paragraph (where independent reviewers agree, where they split, known problems from long-term videos). Update the consensus when a new channel adds a view.
- `knowledge/predictions.csv` - append dated, checkable predictions (columns: `date,channel,video_id,claim,horizon,check_by,status,evidence`). `status` stays `open` until checked.
- `knowledge/README.md` - add the channel to the studied table (handle, date studied, videos listed/read, one-line takeaway).

## 5. (Optional) Score a reviewer

When the user asks "how reliable is this reviewer":
- Check due predictions in `knowledge/predictions.csv` against what happened (launch dates, prices, sales numbers from SIAM/manufacturer releases via web search). Mark `hit` / `miss` / `unclear` with a source.
- Compare their early verdicts with long-term ownership evidence (their own and other channels' long-term videos, recalls, known issues): did the "buy" cars hold up?
- Compare verdict rate (share of buy vs skip) and brand skew with the other channels studied.
Write it up in the channel's file under **Track record**, with the caveats (small sample, who coded the verdicts, Hindi captions).

## 6. Deliver

Answer in chat: what the channel is, how it judges cars in a few bullets, its standout verdicts, bias notes, where it agrees or disagrees with channels already studied, and what to look at next. Commit locally; don't push unless the user asks.
