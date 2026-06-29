"""rules.py — Pure classification logic.

Placeholder only. Functions here should be pure (no Streamlit, no file I/O) so
they are easy to unit-test. app.py imports and calls them.

The real logic will take an incident description (free text) and return the
matched risk category/categories and a risk level. Categories include:
patient identification, medication, transfusion, infection control,
narcotics / psychotropics, equipment / supplies, staffing / scope of practice,
documentation.
"""


def classify_placeholder(incident_text: str) -> dict:
    """Stub classifier. Replace with real rules.

    Returns a dict like {"categories": list[str], "risk_level": str}.
    """
    raise NotImplementedError("Classification rules not implemented yet.")
