"""storage.py — Persistence layer for saved events.

Appends classified events to a local CSV file. Uses only the standard library
(no pandas, no external APIs). No UI logic lives here.

List-valued fields (categories, matched_keywords) are stored as " | "-joined
strings so each event stays on a single logical CSV row.
"""

from __future__ import annotations

import csv
import os
from datetime import datetime

FIELDNAMES = [
    "timestamp",
    "input_text",
    "categories",
    "risk_level",
    "matched_keywords",
    "immediate_action",
    "prevention_plan",
    "report_draft",
]

_LIST_SEP = " | "


def save_result(
    input_text: str,
    result: dict,
    filepath: str = "events.csv",
) -> str:
    """Append one classified event to a CSV file.

    Creates the file with a header row if it does not yet exist (or is empty).
    Returns the filepath written to.

    `result` is the dict returned by rules.classify_event().
    """
    row = {
        "timestamp": datetime.now().isoformat(timespec="seconds"),
        "input_text": input_text,
        "categories": _LIST_SEP.join(result.get("categories", [])),
        "risk_level": result.get("risk_level", ""),
        "matched_keywords": _LIST_SEP.join(result.get("matched_keywords", [])),
        "immediate_action": result.get("immediate_action", ""),
        "prevention_plan": result.get("prevention_plan", ""),
        "report_draft": result.get("report_draft", ""),
    }

    need_header = not os.path.exists(filepath) or os.path.getsize(filepath) == 0

    # newline="" is required so the csv module controls line endings correctly.
    with open(filepath, "a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDNAMES)
        if need_header:
            writer.writeheader()
        writer.writerow(row)

    return filepath


def load_results(filepath: str = "events.csv") -> list[dict]:
    """Load previously saved events as a list of dict rows.

    Returns an empty list if the file does not exist. List-valued fields are
    split back into Python lists.
    """
    if not os.path.exists(filepath):
        return []

    rows: list[dict] = []
    with open(filepath, "r", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for raw in reader:
            row = dict(raw)
            row["categories"] = (
                raw["categories"].split(_LIST_SEP) if raw.get("categories") else []
            )
            row["matched_keywords"] = (
                raw["matched_keywords"].split(_LIST_SEP)
                if raw.get("matched_keywords")
                else []
            )
            rows.append(row)
    return rows
