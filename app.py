"""app.py — Streamlit UI entry point for nurse-risk-tools.

Thin UI layer: it collects an incident memo, calls classify_event() from
rules.py, and displays the result. No classification logic, no file I/O, and no
external APIs live here.

Run with:
    streamlit run app.py
"""

import streamlit as st

from rules import classify_event
from storage import load_results, save_result

RISK_EMOJI = {"Low": "🟢", "Medium": "🟡", "High": "🔴"}


def main() -> None:
    st.set_page_config(page_title="nurse-risk-tools", page_icon="🩺")

    st.title("🩺 nurse-risk-tools")
    st.caption(
        "Near-miss / hospital risk event classifier for QI/QPS. "
        "Prototype only — not a medical device."
    )

    st.warning(
        "⚠️ Do not enter identifiable patient, hospital, or staff information."
    )

    incident_text = st.text_area(
        "Incident memo",
        height=160,
        placeholder=(
            "Describe what happened (Korean or English). "
            "Example: 처방보다 두 배 용량의 약물을 투여할 뻔했다."
        ),
    )

    if st.button("Analyze", type="primary"):
        if not incident_text.strip():
            st.warning("Please enter an incident memo before analyzing.")
            return

        # Store in session state so the result survives the rerun triggered by
        # the "Save result" button below.
        st.session_state["result"] = classify_event(incident_text)
        st.session_state["input_text"] = incident_text

    # Render the most recent analysis (if any) and offer to save it.
    if "result" in st.session_state:
        result = st.session_state["result"]
        _render_result(result)

        st.divider()
        if st.button("Save result"):
            path = save_result(st.session_state["input_text"], result)
            st.success(f"Saved to {path}")

    _render_history()


def _render_history() -> None:
    """Show previously saved events, newest first."""
    st.divider()
    st.subheader("Saved event history")
    st.caption(
        "Saved data stays in a local file (events.csv) on this computer. "
        "This is not a medical record system — do not store identifiable "
        "patient, hospital, or staff information."
    )

    rows = load_results()
    if not rows:
        st.info("No saved events yet.")
        return

    # Newest first; compact columns for readability in a table.
    table = [
        {
            "Timestamp": row["timestamp"],
            "Incident": row["input_text"],
            "Categories": ", ".join(row["categories"]),
            "Risk level": row["risk_level"],
            "Matched keywords": ", ".join(row["matched_keywords"]),
        }
        for row in reversed(rows)
    ]
    st.dataframe(table, use_container_width=True)


def _render_result(result: dict) -> None:
    """Display a classify_event() result in a simple, readable layout."""
    st.divider()

    # Categories
    st.subheader("Categories")
    if result["categories"]:
        st.write(", ".join(result["categories"]))
    else:
        st.info("No category matched. Consider manual QI/QPS review.")

    # Risk level
    risk = result["risk_level"]
    st.subheader("Risk level")
    st.write(f"{RISK_EMOJI.get(risk, '')} **{risk}**")

    # Matched keywords
    st.subheader("Matched keywords")
    if result["matched_keywords"]:
        st.write(", ".join(result["matched_keywords"]))
    else:
        st.write("(none)")

    # Immediate action
    st.subheader("Immediate action")
    st.write(result["immediate_action"])

    # Prevention plan
    st.subheader("Prevention plan")
    st.write(result["prevention_plan"])

    # QI/QPS report draft
    st.subheader("QI/QPS report draft")
    st.code(result["report_draft"], language="text")


if __name__ == "__main__":
    main()
