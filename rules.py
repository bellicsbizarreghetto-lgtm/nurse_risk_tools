"""rules.py — Pure, rule-based classification logic for nurse-risk-tools.

Classifies a free-text near-miss / hospital risk event into one or more risk
categories and a risk level, using simple keyword matching (Korean + English).

This module is intentionally pure:
- no Streamlit import
- no file I/O
- no pandas / external API
Only classification logic lives here so it can be unit-tested in isolation.
"""

from __future__ import annotations

import re

# --------------------------------------------------------------------------- #
# Category keyword tables (English + Korean)
# --------------------------------------------------------------------------- #
# Matching is case-insensitive. ASCII keywords use word-boundary matching so
# short tokens (e.g. "ppe", "abo") don't match inside unrelated words such as
# "sli-ppe-d". Non-ASCII (Korean) keywords use substring matching, since Korean
# is not whitespace-delimited the same way.

CATEGORY_KEYWORDS: dict[str, list[str]] = {
    "Patient identification": [
        # English
        "wrong patient", "patient identification", "identify the patient",
        "two identifiers", "identifier", "barcode", "armband", "wristband",
        "date of birth", "wrong id", "misidentification", "same name",
        # Korean
        "환자확인", "환자 확인", "동명이인", "신원확인", "바코드", "팔찌",
        "생년월일", "환자 오인", "오인", "확인 누락",
    ],
    "Medication": [
        # English
        "medication", "drug", "dose", "dosage", "overdose", "double dose",
        "wrong drug", "wrong dose", "administration error", "prescription",
        "infusion rate", "five rights", "high-alert",
        # Korean
        "투약", "약물", "약 오류", "용량", "과량", "오투약", "처방",
        "투여", "주입속도", "고위험약물",
    ],
    "Transfusion": [
        # English
        "transfusion", "blood unit", "packed red", "rbc", "blood product",
        "cross match", "crossmatch", "abo", "blood type", "type and screen",
        # Korean
        "수혈", "혈액제제", "적혈구", "혈액형", "교차시험", "교차검사",
        "혈액 확인",
    ],
    "Infection control": [
        # English
        "infection", "isolation", "ppe", "gown", "gloves", "hand hygiene",
        "cre", "mrsa", "vre", "precaution", "sterile", "contamination",
        "exposure",
        # Korean
        "감염", "격리", "보호구", "가운", "장갑", "손위생", "손 위생",
        "멸균", "오염", "노출", "주의 표지",
    ],
    "Narcotics / psychotropics": [
        # English
        "narcotic", "controlled substance", "opioid", "psychotropic",
        "count discrepancy", "diversion", "fentanyl", "morphine",
        "midazolam", "remaining amount",
        # Korean
        "마약", "마약류", "향정신성", "향정", "수량 불일치", "잔량",
        "분실", "오남용", "마약 대장",
    ],
    "Equipment / supplies": [
        # English
        "equipment", "device", "infusion pump", "pump", "malfunction",
        "broken", "out of order", "supply", "supplies", "ventilator",
        "monitor", "battery", "alarm",
        # Korean
        "장비", "기기", "펌프", "고장", "오작동", "물품", "소모품",
        "인공호흡기", "모니터", "배터리", "알람",
    ],
    "Staffing / scope of practice": [
        # English
        "staffing", "short-staffed", "short staffed", "understaffed",
        "scope of practice", "out of scope", "unlicensed", "competency",
        "new nurse", "overtime", "workload",
        # Korean
        "인력", "인력 부족", "인력부족", "업무범위", "업무 범위",
        "신규간호사", "신규 간호사", "초과근무", "과부하", "면허",
    ],
    "Documentation": [
        # English
        "documentation", "charting", "record", "chart", "late entry",
        "missing entry", "not documented", "incomplete record", "omitted",
        # Korean
        "기록", "차팅", "문서화", "기록 누락", "누락", "지연 기록",
        "미기록", "기록 미비",
    ],
}

# --------------------------------------------------------------------------- #
# Per-category base risk level and guidance
# --------------------------------------------------------------------------- #

CATEGORY_BASE_RISK: dict[str, str] = {
    "Patient identification": "High",
    "Medication": "High",
    "Transfusion": "High",
    "Narcotics / psychotropics": "High",
    "Infection control": "Medium",
    "Equipment / supplies": "Medium",
    "Staffing / scope of practice": "Medium",
    "Documentation": "Low",
}

CATEGORY_IMMEDIATE_ACTION: dict[str, str] = {
    "Patient identification": (
        "Stop the process and re-verify patient identity using two identifiers "
        "(full name and date of birth / registration number) before proceeding."
    ),
    "Medication": (
        "Hold the medication, perform an independent double-check of the order "
        "(patient, drug, dose, route, time), and notify the prescriber if an "
        "error reached the patient."
    ),
    "Transfusion": (
        "Stop the transfusion immediately, keep the line open with saline, "
        "recheck patient–blood unit identity, and monitor for a reaction."
    ),
    "Infection control": (
        "Apply the correct isolation precautions and PPE now, perform hand "
        "hygiene, and manage any exposure."
    ),
    "Narcotics / psychotropics": (
        "Secure remaining controlled substances, perform an immediate count "
        "with a witness, and report the discrepancy per the narcotics protocol."
    ),
    "Equipment / supplies": (
        "Remove the affected device from use, label it, obtain a working "
        "replacement, and confirm patient safety."
    ),
    "Staffing / scope of practice": (
        "Reassign the task to a qualified, licensed staff member and escalate "
        "the staffing concern to the charge nurse / supervisor."
    ),
    "Documentation": (
        "Complete the missing documentation as a dated late entry so the record "
        "reflects what actually occurred."
    ),
}

CATEGORY_PREVENTION_PLAN: dict[str, str] = {
    "Patient identification": (
        "Reinforce two-identifier verification and barcode scanning at every "
        "patient-contact step; review look-alike / sound-alike name handling."
    ),
    "Medication": (
        "Apply the rights of medication administration with independent "
        "double-checks for high-alert drugs and standardize order verification."
    ),
    "Transfusion": (
        "Enforce two-person bedside ABO / identity verification and complete "
        "all pre-transfusion checks before starting any blood product."
    ),
    "Infection control": (
        "Audit PPE and hand-hygiene compliance and ensure isolation signage and "
        "supplies are available at the point of care."
    ),
    "Narcotics / psychotropics": (
        "Strengthen controlled-substance counting, double-witness waste, and "
        "reconciliation at every shift change."
    ),
    "Equipment / supplies": (
        "Schedule preventive maintenance and biomedical checks and keep backup "
        "devices / supplies available on the unit."
    ),
    "Staffing / scope of practice": (
        "Match assignments to competency and scope of practice and review "
        "staffing ratios and skill mix."
    ),
    "Documentation": (
        "Standardize timely charting and run periodic documentation audits."
    ),
}

# Severity keywords that escalate the overall risk level to High regardless of
# the matched categories' base risk.
SEVERITY_KEYWORDS: list[str] = [
    # English
    "death", "died", "cardiac arrest", "arrest", "harm", "serious injury",
    "anaphylaxis", "reaction", "overdose", "double dose", "wrong patient",
    # Korean
    "사망", "심정지", "위해", "손상", "쇼크", "과량", "환자 오인",
]

_RISK_ORDER = {"Low": 0, "Medium": 1, "High": 2}


def _keyword_matches(keyword: str, haystack: str) -> bool:
    """True if `keyword` appears in `haystack` (already lowercased).

    ASCII keywords are matched on word boundaries to avoid false positives like
    "ppe" inside "slipped"; non-ASCII (Korean) keywords use substring matching.
    """
    kw = keyword.lower()
    if kw.isascii():
        return re.search(rf"\b{re.escape(kw)}\b", haystack) is not None
    return kw in haystack


# --------------------------------------------------------------------------- #
# Public API
# --------------------------------------------------------------------------- #

def classify_event(text: str) -> dict:
    """Classify a free-text incident description.

    Returns a dict with:
        categories:        list[str]  matched risk categories
        risk_level:        str        "Low" | "Medium" | "High"
        matched_keywords:  list[str]  keywords that triggered a match
        immediate_action:  str        what to do now
        prevention_plan:   str        how to prevent recurrence
        report_draft:      str        a short incident-report draft
    """
    haystack = (text or "").lower()

    categories: list[str] = []
    matched_keywords: list[str] = []

    for category, keywords in CATEGORY_KEYWORDS.items():
        hit = False
        for kw in keywords:
            if _keyword_matches(kw, haystack):
                hit = True
                if kw not in matched_keywords:
                    matched_keywords.append(kw)
        if hit:
            categories.append(category)

    # ---- Risk level -------------------------------------------------------
    if categories:
        risk_level = max(
            (CATEGORY_BASE_RISK[c] for c in categories),
            key=lambda lvl: _RISK_ORDER[lvl],
        )
    else:
        risk_level = "Low"

    # Severity escalation
    matched_severity = [
        kw for kw in SEVERITY_KEYWORDS if _keyword_matches(kw, haystack)
    ]
    if matched_severity:
        risk_level = "High"
        for kw in matched_severity:
            if kw not in matched_keywords:
                matched_keywords.append(kw)

    # ---- Guidance ---------------------------------------------------------
    if categories:
        immediate_action = "\n".join(
            CATEGORY_IMMEDIATE_ACTION[c] for c in categories
        )
        prevention_plan = "\n".join(
            CATEGORY_PREVENTION_PLAN[c] for c in categories
        )
    else:
        immediate_action = (
            "No category matched. Review the event and escalate to the QI/QPS "
            "team for manual classification."
        )
        prevention_plan = (
            "Add this scenario's keywords to the classifier and review whether a "
            "new category is needed."
        )

    report_draft = _build_report_draft(
        text=text or "",
        categories=categories,
        risk_level=risk_level,
        matched_keywords=matched_keywords,
        immediate_action=immediate_action,
        prevention_plan=prevention_plan,
    )

    return {
        "categories": categories,
        "risk_level": risk_level,
        "matched_keywords": matched_keywords,
        "immediate_action": immediate_action,
        "prevention_plan": prevention_plan,
        "report_draft": report_draft,
    }


def _build_report_draft(
    text: str,
    categories: list[str],
    risk_level: str,
    matched_keywords: list[str],
    immediate_action: str,
    prevention_plan: str,
) -> str:
    """Assemble a short, copy-pasteable incident-report draft."""
    cat_line = ", ".join(categories) if categories else "Uncategorized"
    kw_line = ", ".join(matched_keywords) if matched_keywords else "(none)"
    return (
        "[Incident Report Draft]\n"
        f"Description: {text.strip()}\n"
        f"Identified categories: {cat_line}\n"
        f"Risk level: {risk_level}\n"
        f"Matched keywords: {kw_line}\n"
        f"Immediate action: {immediate_action}\n"
        f"Prevention plan: {prevention_plan}"
    )


# --------------------------------------------------------------------------- #
# Simple manual test examples
# --------------------------------------------------------------------------- #

if __name__ == "__main__":
    examples = [
        "Two patients had the same name and a blood sample was almost drawn "
        "from the wrong patient before the barcode scan caught it.",
        "간호사가 처방보다 두 배 용량의 약물을 투여할 뻔했으나 이중 확인에서 발견되었다.",
        "A unit of packed red blood cells was started without two-person ABO "
        "verification; the transfusion was stopped within minutes.",
        "격리 환자 병실에 보호구(가운, 장갑) 없이 들어갔다.",
        "마약류 잔량이 인수인계 시 수량 불일치로 확인되었다.",
        "An infusion pump malfunctioned and no backup pump was available.",
        "신규간호사가 인력 부족으로 업무범위를 벗어난 처치에 배정되었다.",
        "A verbal order was carried out but not documented until hours later.",
        "Patient slipped in the hallway.",  # expected: no category match
    ]

    for i, ex in enumerate(examples, 1):
        result = classify_event(ex)
        print(f"--- Example {i} ---")
        print(f"Input: {ex}")
        print(f"Categories: {result['categories']}")
        print(f"Risk level: {result['risk_level']}")
        print(f"Matched keywords: {result['matched_keywords']}")
        print()
