"""storage.py — Persistence layer for saved results.

Placeholder only. Handles reading/writing saved assessment results (e.g. to CSV
or SQLite). No UI logic lives here.
"""


def save_result(result: dict) -> None:
    """Persist one assessment result. Not implemented yet."""
    raise NotImplementedError("Saving not implemented yet.")


def load_results() -> list[dict]:
    """Load previously saved results. Not implemented yet."""
    raise NotImplementedError("Loading not implemented yet.")
