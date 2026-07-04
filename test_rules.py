"""test_rules.py — unittest tests for rules.classify_event().

Run with:
    python -m unittest test_rules.py
"""

import unittest

from rules import classify_event

EXPECTED_KEYS = {
    "categories",
    "risk_level",
    "matched_keywords",
    "immediate_action",
    "prevention_plan",
    "report_draft",
}


class TestClassifyEvent(unittest.TestCase):
    def test_korean_patient_identification(self):
        result = classify_event(
            "환자 팔찌 없이 병실 위치로 환자를 확인했고 동명이인 환자가 같은 병실에 있었다."
        )
        self.assertIn("Patient identification", result["categories"])
        self.assertEqual(result["risk_level"], "High")

    def test_english_transfusion(self):
        result = classify_event(
            "Blood transfusion was started without complete patient ID verification."
        )
        self.assertIn("Transfusion", result["categories"])
        self.assertEqual(result["risk_level"], "High")

    def test_korean_medication(self):
        result = classify_event("인슐린 투약 전 용량 확인이 누락되었다.")
        self.assertIn("Medication", result["categories"])
        self.assertEqual(result["risk_level"], "High")

    def test_korean_narcotics_psychotropics(self):
        result = classify_event("향정 약물이 잠금장치 없는 서랍에 보관되어 있었다.")
        self.assertIn("Narcotics / psychotropics", result["categories"])
        self.assertEqual(result["risk_level"], "High")

    def test_english_no_match(self):
        result = classify_event("Patient slipped in the hallway.")
        self.assertEqual(result["categories"], [])
        self.assertEqual(result["risk_level"], "Low")
        self.assertEqual(result["matched_keywords"], [])

    def test_false_positive_guard_ppe(self):
        # "ppe" must not match inside "slipped" or "stopped".
        for text in (
            "Patient slipped in the hallway.",
            "The procedure was stopped by the charge nurse.",
        ):
            result = classify_event(text)
            self.assertNotIn("ppe", result["matched_keywords"], msg=text)
            self.assertNotIn("Infection control", result["categories"], msg=text)

    def test_result_schema(self):
        # Schema must hold for matching, non-matching, and empty input.
        for text in (
            "수혈 중 환자확인 누락",
            "Nothing clinically relevant here.",
            "",
        ):
            result = classify_event(text)
            self.assertEqual(set(result.keys()), EXPECTED_KEYS, msg=repr(text))
            self.assertIsInstance(result["categories"], list)
            self.assertIsInstance(result["matched_keywords"], list)
            self.assertIn(result["risk_level"], ("Low", "Medium", "High"))
            self.assertIsInstance(result["immediate_action"], str)
            self.assertIsInstance(result["prevention_plan"], str)
            self.assertIsInstance(result["report_draft"], str)


if __name__ == "__main__":
    unittest.main()
