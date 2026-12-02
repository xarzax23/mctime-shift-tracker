import sys, unittest
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "core"))
from shopfloor.event_sync import (LeaveRecord, absence_days_by_worker, only_new,
                                  shift_code, split_records)
from shopfloor.staffing import Thresholds, traffic_light


def rec(worker, d1, d2, kind):
    return LeaveRecord(worker, date(2026, 3, d1), date(2026, 3, d2), kind)


class EventSyncTests(unittest.TestCase):
    def test_split_and_codes(self):
        recs = [rec(1, 2, 4, "Vacaciones"), rec(2, 5, 5, "Falta al trabajo injustificada"),
                rec(3, 1, 9, "Baja Medica AT")]
        absences, events = split_records(recs)
        self.assertEqual(len(absences), 1)
        self.assertEqual([shift_code(e) for e in events], ["V", "B"])

    def test_only_new_is_idempotent(self):
        recs = [rec(1, 2, 4, "Vacaciones"), rec(1, 2, 4, "Vacaciones"), rec(2, 2, 4, "Vacaciones")]
        first = only_new(recs, set())
        self.assertEqual(len(first), 2)
        self.assertEqual(only_new(recs, {r.key for r in first}), [])

    def test_absence_days(self):
        absences = [rec(1, 2, 4, "x"), rec(1, 10, 10, "x"), rec(2, 1, 2, "x")]
        self.assertEqual(absence_days_by_worker(absences), {1: 4, 2: 2})


class StaffingTests(unittest.TestCase):
    def test_traffic_light(self):
        self.assertEqual(traffic_light(10, 10), "green")
        self.assertEqual(traffic_light(8, 10), "amber")
        self.assertEqual(traffic_light(5, 10), "red")
        self.assertEqual(traffic_light(8, 10, Thresholds(red_at_or_below=-2)), "red")


if __name__ == "__main__":
    unittest.main()
