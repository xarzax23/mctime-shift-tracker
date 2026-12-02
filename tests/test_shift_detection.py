import sys, unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "core"))
from shopfloor.shift_detection import (current_schedule, detect_pattern, detect_shift,
                                       next_shift)

M, T, N = "Mañana", "Tarde", "Noche"


class DetectShiftTests(unittest.TestCase):
    def test_by_keyword(self):
        self.assertEqual(detect_shift("Turno Tarde L-V"), T)

    def test_by_start_time(self):
        self.assertEqual(detect_shift("06:00-14:00"), M)
        self.assertEqual(detect_shift("14:00-22:00"), T)
        self.assertEqual(detect_shift("22:00-06:00"), N)

    def test_unknown(self):
        self.assertEqual(detect_shift("sin horario"), "Horario desconocido")


class PatternTests(unittest.TestCase):
    def test_next_shift_directions(self):
        self.assertEqual(next_shift(M), N)
        self.assertEqual(next_shift(M, reverse=True), T)

    def test_fixed_shift(self):
        self.assertEqual(detect_pattern([M] * 9), "estatica-M")

    def test_full_rotation_predicts_next(self):
        history = [M, N, T] * 3
        self.assertEqual(detect_pattern(history[:-1] + [T]), next_shift(T))

    def test_short_history_uses_last_week(self):
        self.assertEqual(current_schedule(["06:00-14:00", "14:00-22:00"]), T)

    def test_unknown_in_history(self):
        labels = ["??"] + ["06:00-14:00"] * 9
        self.assertEqual(current_schedule(labels), "unknown")


if __name__ == "__main__":
    unittest.main()
