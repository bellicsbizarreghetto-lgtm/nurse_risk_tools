# Project Brief — nurse-risk-tools

## What this is
A small Streamlit MVP that **classifies near-miss and hospital risk events** from a
short free-text incident description. A nurse pastes what happened, and the tool
suggests the relevant **risk category/categories** and a **risk level**.

Aimed at Korean hospital nursing workflows and built to support work in:
- **QI / QPS** (Quality Improvement / Quality & Patient Safety)
- **Infection control**
- **Insurance / claims review (심사)**
- **Public healthcare career transition** (보건직/공공의료 전환 준비)

## MVP scope
- Single free-text input: an incident / near-miss description.
- Classify into one or more risk categories, e.g.:
  - Patient identification
  - Medication
  - Transfusion
  - Infection control
  - Narcotics / psychotropics
  - Equipment / supplies
  - Staffing / scope of practice
  - Documentation
- Assign a risk level (e.g. low / medium / high).
- Optionally save classified events locally for later review/export.

## Out of scope (for now)
- This is **NOT** a fall-risk scoring tool or any single-condition clinical calculator.
- User accounts / authentication.
- Real EHR integration or storage of real PHI.
- Cloud deployment and multi-user concurrency.

## Status
Placeholder scaffold only — no real classification logic implemented yet. See
[AGENTS.md](AGENTS.md) for how the pieces fit together.

> ⚠️ Not a medical device. For QI/QPS prototyping and education only; not for
> clinical decision-making.
