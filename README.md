# nurse-risk-tools

A small Streamlit MVP bundling clinical risk-scoring tools for nurses.
See [PROJECT_BRIEF.md](PROJECT_BRIEF.md) for scope and [AGENTS.md](AGENTS.md) for architecture.

> ⚠️ Prototype / educational use only. **Not a medical device.**

## Setup

```bash
python -m venv venv
venv\Scripts\activate        # Windows (PowerShell: venv\Scripts\Activate.ps1)
pip install -r requirements.txt
```

## Run

```bash
streamlit run app.py
```

## Project layout

| File | Purpose |
|------|---------|
| `app.py` | Streamlit UI entry point |
| `rules.py` | Pure risk-scoring logic |
| `storage.py` | Save/load assessment results |
| `sample_data.csv` | Fake example data for testing |

## Status
Scaffold stage — files are placeholders, not yet implemented.
