# PathFinder AI

PathFinder AI helps students choose the stream/career path that best fits them: Frontend, Backend, DevOps, Data Science, UI/UX, and Mobile Development.

## What you get
- 18 meaningful questions (10 core + 8 adaptive) instead of random quiz items
- Adaptive logic: after core answers, follow-up questions are selected from your top 2 fields
- ML-style percentage prediction for each stream
- Personalized roadmap for top matches
- Resource manager where you can add/remove your own links per stream (saved in localStorage)
- Daily study-time aware roadmap pacing estimate

## Train model on internet data
You can train/update model bias weights from a public internet dataset (Stack Overflow survey) and feed them into the website.

```bash
python3 scripts/train_model.py
```

This creates/updates:
- `data/model_weights.json`

The app auto-loads this file at startup.

## Run locally
```bash
python3 -m http.server 8000
```
Then open `http://localhost:8000`.
