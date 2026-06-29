# AGENTS.md

Guidance for AI coding agents (and humans) working in this repo.

## What this project is
A near-miss / hospital risk **event classifier** for Korean nurses (QI/QPS, infection
control, insurance review, public-healthcare career transition). It is **not** a
fall-risk or single-condition clinical calculator. See [PROJECT_BRIEF.md](PROJECT_BRIEF.md).

## Architecture (intended)
- `app.py` — Streamlit UI layer only. Takes an incident description, calls `rules.py`,
  shows the categories + risk level, optionally calls `storage.py` to persist.
- `rules.py` — Pure classification logic. No Streamlit imports, no I/O. Easy to unit-test.
- `storage.py` — Reading/writing saved events (CSV/SQLite). No UI logic.

Keep these layers separated: UI ↔ rules ↔ storage.

## Conventions
- Python 3.13, Streamlit.
- `rules.py` functions take plain inputs and return plain values/dicts.
- Run locally with: `streamlit run app.py`.
- Pin new dependencies in `requirements.txt`.

## Guardrails
- This is a prototype, **not** a medical device — keep that disclaimer visible in the UI.
- Do not add real patient/PHI data to the repo. `sample_data.csv` is fake.

## Status
Scaffold stage — files are placeholders. Implement incrementally.
