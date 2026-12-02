import sys, unittest
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "core"))
from shopfloor.rotation import (HORIZON_DAYS, RotationPattern as P, generate_rotation,
                                next_shift, shift_on)

MONDAY = date(2026, 1, 5)
WEDNESDAY = date(2026, 1, 7)


class RotationTests(unittest.TestCase):
    def test_horizon_length(self):
        self.assertEqual(len(generate_rotation("M", P.STANDARD, MONDAY)), HORIZON_DAYS)

    def test_standard_cycle(self):
        self.assertEqual([next_shift(s, P.STANDARD) for s in "MNT"], ["N", "T", "M"])

    def test_supervisor_cycle(self):
        self.assertEqual([next_shift(s, P.SUPERVISOR) for s in "MTN"], ["T", "N", "M"])

    def test_partial_patterns_alternate(self):
        self.assertEqual(next_shift("N", P.NO_MORNING), "T")
        self.assertEqual(next_shift("T", P.NO_MORNING), "N")
        self.assertEqual(next_shift("M", P.NO_NIGHT), "T")

    def test_first_week_is_partial(self):
        days = generate_rotation("M", P.STANDARD, WEDNESDAY)
        self.assertEqual(days[:5], ["M"] * 5)          # Wed..Sun
        self.assertEqual(days[5:12], ["N"] * 7)

    def test_fixed_never_changes(self):
        self.assertEqual(set(generate_rotation("T", P.FIXED, MONDAY)), {"T"})

    def test_invalid_shift_for_pattern(self):
        with self.assertRaises(ValueError):
            generate_rotation("M", P.NO_MORNING, MONDAY)

    def test_shift_on(self):
        self.assertEqual(shift_on(date(2026, 1, 12), "M", P.STANDARD, MONDAY), "N")


if __name__ == "__main__":
    unittest.main()
