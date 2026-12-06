# Automobiles

**India Car Ladder** - live at https://harshitgsharma-sketch.github.io/Automobiles/

Every car segment in India from ₹3.5 lakh entry hatchbacks to ₹10 crore ultra-luxury, with approximate starting prices and what YouTube reviewers say about each model.

- **Stories** (landing page) - six narratives on how the market evolved since 2000 and where it may go by the early 2030s, each with a chart, timeline, three scenarios, signals to watch and sources: volume, the SUV takeover, Maruti and the challengers, the fuel shift, safety rules and prices, and used vs luxury cars.
- **Ladder** - 15 segments, 112 models on a log-scale price ladder; filter by fuel and budget; click a model for reviewer verdicts with links to the videos.
- **What can I afford** - EMI-based budget calculator (Biturbo Media's 15%-of-income rule) and the models that fit.
- **Reviewers** - how MotorOctane, Biturbo Media and Autocar India judge cars, their biases, and where they agree or disagree.
- **Predictions** - dated, checkable claims from the videos.

## Layout

| Path | What |
|---|---|
| `index.html`, `app.js` | The static dashboard (GitHub Pages from `main`) |
| `scripts/build_stories.py` | Source of truth for the six stories; writes `data/stories.json` |
| `scripts/build_data.py` | Source of truth for segments, models, prices and verdicts; writes `data/cars.json` |
| `knowledge/` | Channel notes, per-model consensus files, `predictions.csv` |
| `.claude/skills/youtube-channel-insights/` | The skill that studies a YouTube channel and fills `knowledge/` |

## Updating

```bash
python3 scripts/build_data.py
python3 scripts/build_stories.py
```

To study another channel, give Claude its @handle; then add the new verdicts to `scripts/build_data.py`.

Prices are indicative (sources disagree; `≈` marks estimates). Not financial advice.
