# nurse-risk-tools

**A rule-based near-miss / hospital risk event classifier for nurses, built as a Streamlit MVP.**

A nurse pastes a short incident memo (Korean or English); the tool suggests risk
categories, a risk level, an immediate action, a prevention plan, and a
copy-pasteable QI/QPS report draft — then optionally saves the event locally for
later review.

> ⚠️ **This is not a medical device and not a clinical decision support tool.**
> It is a rule-based prototype for documentation practice and portfolio
> demonstration only. **Never enter identifiable patient, hospital, or staff
> information.**

---

## Problem statement

Near-miss and risk events in hospitals are often captured as unstructured
free-text memos. Turning those memos into structured, categorized incident
reports is repetitive, time-consuming, and inconsistent between reporters —
especially for bedside nurses who report events under time pressure. This MVP
demonstrates how even simple, transparent rules can convert a raw memo into a
structured draft: categories, risk level, immediate action, and prevention plan.

## Target users

- Nurses practicing structured **QI / QPS (Quality Improvement / Patient Safety)** incident documentation
- Nurses building experience toward **infection control**, **insurance/claims review (심사)**, or **public-healthcare (보건직/공공의료)** roles
- Anyone who wants a small, transparent example of rule-based text classification in a clinical-adjacent domain

## Core workflow

```
memo  →  classify  →  display  →  save  →  review history
```

1. **Memo** — enter a short incident description (Korean or English)
2. **Classify** — rule-based keyword matching assigns categories + risk level
3. **Display** — categories, risk level, matched keywords, immediate action, prevention plan, and a QI/QPS report draft
4. **Save** — append the result to a local `events.csv` (optional, one click)
5. **Review history** — saved events shown in a table, newest first

## Current features

- **8 risk categories:** patient identification, medication, transfusion,
  infection control, narcotics / psychotropics, equipment / supplies,
  staffing / scope of practice, documentation
- **Bilingual keyword matching** (Korean + English), with word-boundary matching
  for English tokens to prevent false positives (e.g. "ppe" does not match
  inside "slipped")
- **Risk level (Low / Medium / High)** from per-category base risk, with
  severity-keyword escalation (e.g. 사망, cardiac arrest → High)
- **Guidance output:** immediate action + prevention plan per matched category
- **QI/QPS report draft** generated as copy-pasteable text
- **Local CSV persistence** with saved-event history view
- **Unit tests** covering category matching, risk levels, false-positive guards,
  and the output schema

## Additional tool: IV infusion rate label (수액 주입 속도 라벨)

A second Streamlit page (**IV Rate Label** in the sidebar) that turns an IV
order into a bedside label. Enter the fluid volume and infusion time, and it
shows the rate in **cc/hr** and **how many seconds per drop** to set on a
gravity drip.

- **Inputs:** fluid name (optional), volume (mL = cc), infusion time (hours +
  minutes), IV set drop factor (20 / 15 / 10 / 60 gtt/mL, default 20), start
  time (optional)
- **Outputs:** cc/hr, seconds per drop, gtt/min, and the expected end time if
  a start time is given
- **Label:** on-screen preview with a checker signature line, a printable HTML
  download (opens the print dialog), and plain text to copy
- **Warnings:** drip faster than 1 drop/second (too fast to count by eye →
  consider an infusion pump or recheck the order) or slower than 1 drop per
  30 seconds (check line patency). Thresholds are constants at the top of
  `iv_rate.py`.

Formulas:

```
cc/hr        = volume (mL) ÷ time (hr)
gtt/min      = cc/hr × drop factor (gtt/mL) ÷ 60
sec per drop = 60 ÷ gtt/min = 3600 ÷ (cc/hr × drop factor)
```

Example: 1000 mL over 8 hours with a 20 gtt/mL set → **125 cc/hr**,
41.7 gtt/min, **about 1 drop every 1.4 seconds**.

> ⚠️ Same disclaimer as the classifier: this is a calculation aid, not a
> medical device. Always verify against the order and your institution's
> protocol before infusing.

## Tech stack

| Layer | Choice |
|-------|--------|
| UI | Streamlit |
| Classification | Pure Python, rule-based keyword matching (stdlib `re` only) |
| Persistence | Local CSV via stdlib `csv` |
| Tests | stdlib `unittest` |
| Language | Python 3.13 |

No external APIs, no LLM calls, no network access — everything runs locally.

## Project structure

```
nurse_risk_tools/
├── app.py            # Streamlit UI (thin layer: input → classify → display → save)
├── rules.py          # Pure classification logic (no I/O, no UI imports)
├── storage.py        # CSV persistence (save_result / load_results)
├── test_rules.py     # unittest suite for the classifier
├── iv_rate.py        # Pure IV rate calculations (cc/hr, sec/drop, label text)
├── test_iv_rate.py   # unittest suite for the IV rate calculator
├── pages/
│   └── 1_IV_Rate_Label.py  # Streamlit page for the IV rate label
├── sample_data.csv   # Fake example incidents (one per category)
├── requirements.txt  # streamlit, pandas
├── PROJECT_BRIEF.md  # MVP scope and goals
└── AGENTS.md         # Architecture conventions for contributors/AI agents
```

The layering is deliberate: `rules.py` is pure (unit-testable in isolation),
`storage.py` owns file I/O, and `app.py` stays a thin UI layer. The IV label
follows the same split: `iv_rate.py` holds the math, the page under `pages/`
only handles the UI.

## How to run locally

```powershell
# Windows PowerShell
git clone https://github.com/bellicsbizarreghetto-lgtm/nurse_risk_tools.git
cd nurse_risk_tools
python -m venv venv
.\venv\Scripts\python.exe -m pip install --upgrade pip
.\venv\Scripts\python.exe -m pip install -r requirements.txt
.\venv\Scripts\python.exe -m streamlit run app.py
```

The app opens at `http://localhost:8501`. Stop with `Ctrl+C`.

## How to run tests

```bash
python -m unittest test_rules.py test_iv_rate.py
```

## Example input

```
환자 팔찌 없이 병실 위치로 환자를 확인했고 동명이인 환자가 같은 병실에 있었다.
```

Result: **Patient identification**, risk level **High**, matched keywords
`팔찌`, `동명이인`, plus an immediate action (re-verify identity with two
identifiers), a prevention plan, and a ready-to-edit report draft.

More fake examples for all 8 categories are in
[sample_data.csv](sample_data.csv).

## Privacy and safety limitations

- **Not a medical device. Not clinical decision support.** Output is a
  documentation aid for practice/demonstration, never a basis for clinical
  decisions.
- **Do not enter identifiable patient, hospital, or staff information.** The
  app shows this warning prominently and stores data only in a local
  `events.csv` (git-ignored, never committed).
- **Rule-based ≠ intelligent.** The classifier only matches keywords it knows;
  unmatched events must be reviewed manually. Categories and risk levels are
  illustrative, not authoritative.
- No authentication, no encryption, no multi-user support — local single-user
  prototype only.

## Future roadmap

- [ ] CSV download/export button for the saved-event history
- [ ] Expanded and configurable keyword tables (editable without code changes)
- [ ] Monthly/weekly summary statistics view (events by category and risk level)
- [ ] Korean UI labels with a language toggle
- [ ] Optional LLM-assisted classification as a comparison mode (keeping the rule-based baseline)
- [ ] Simple deployment (Streamlit Community Cloud) with fake-data-only demo mode

## Portfolio / resume description

**한국어 (Korean):**

> 간호 근접오류(near-miss)·위험사건 메모를 8개 위험 카테고리와 위험도로 자동
> 분류하고 QI/QPS 보고서 초안을 생성하는 규칙 기반 Streamlit 웹앱을 단독
> 개발함 (Python, 한/영 키워드 매칭, 단위 테스트 및 로컬 CSV 이력 관리 포함).

**English:**

> Independently built a rule-based Streamlit web app that classifies nursing
> near-miss/risk event memos into 8 risk categories with risk levels and
> generates QI/QPS incident-report drafts (Python; bilingual Korean/English
> keyword matching; unit-tested; local CSV event history).
