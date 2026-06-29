"""app.py — Streamlit UI entry point for nurse-risk-tools.

Placeholder only. The real app will collect inputs, call into rules.py for
scoring, and use storage.py to persist results.

Run with:
    streamlit run app.py
"""

import streamlit as st


def main() -> None:
    st.set_page_config(page_title="nurse-risk-tools", page_icon="🩺")
    st.title("nurse-risk-tools")
    st.info("Placeholder app — scoring tools not implemented yet.")
    st.caption("Prototype only. Not a medical device.")


if __name__ == "__main__":
    main()
