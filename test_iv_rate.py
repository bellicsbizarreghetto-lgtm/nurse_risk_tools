"""test_iv_rate.py — unittest tests for iv_rate.py.

Run with:
    python -m unittest test_iv_rate.py
"""

import unittest
from datetime import datetime

from iv_rate import build_label_text, calculate_iv_rate, end_time, format_duration


class CalculateIvRateTests(unittest.TestCase):
    def test_1000ml_over_8h_macro_set(self):
        r = calculate_iv_rate(1000, 8, 0, 20)
        self.assertEqual(r["cc_per_hr"], 125.0)
        self.assertEqual(r["gtt_per_min"], 41.7)
        self.assertEqual(r["sec_per_drop"], 1.4)
        self.assertEqual(r["warnings"], [])

    def test_hours_and_minutes_combined(self):
        r = calculate_iv_rate(500, 2, 30, 20)  # 2.5 hr
        self.assertEqual(r["total_minutes"], 150)
        self.assertEqual(r["cc_per_hr"], 200.0)

    def test_micro_set_gtt_equals_cc_per_hr(self):
        r = calculate_iv_rate(100, 1, 0, 60)
        self.assertEqual(r["gtt_per_min"], r["cc_per_hr"])
        self.assertEqual(r["sec_per_drop"], 0.6)

    def test_fast_drip_warning(self):
        r = calculate_iv_rate(1000, 1, 0, 20)  # ~0.18 s/drop
        self.assertTrue(any("펌프" in w for w in r["warnings"]))

    def test_slow_drip_warning(self):
        r = calculate_iv_rate(100, 24, 0, 20)  # ~43 s/drop
        self.assertTrue(any("느립니다" in w for w in r["warnings"]))

    def test_invalid_inputs(self):
        with self.assertRaises(ValueError):
            calculate_iv_rate(0, 8)
        with self.assertRaises(ValueError):
            calculate_iv_rate(1000, 0, 0)
        with self.assertRaises(ValueError):
            calculate_iv_rate(1000, -1)
        with self.assertRaises(ValueError):
            calculate_iv_rate(1000, 8, 0, 0)


class HelperTests(unittest.TestCase):
    def test_format_duration(self):
        self.assertEqual(format_duration(480), "8시간")
        self.assertEqual(format_duration(150), "2시간 30분")
        self.assertEqual(format_duration(45), "45분")

    def test_end_time_crosses_midnight(self):
        start = datetime(2026, 1, 1, 22, 0)
        self.assertEqual(end_time(start, 480), datetime(2026, 1, 2, 6, 0))

    def test_label_text_contains_key_values(self):
        r = calculate_iv_rate(1000, 8, 0, 20)
        text = build_label_text(r, "N/S 1L", datetime(2026, 1, 1, 9, 0))
        self.assertIn("N/S 1L", text)
        self.assertIn("125 cc/hr", text)
        self.assertIn("1.4초에 1방울", text)
        self.assertIn("17:00", text)


if __name__ == "__main__":
    unittest.main()
