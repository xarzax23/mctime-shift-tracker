"""Weekly shift-rotation planner.

Workers in a 24/7 workshop rotate between Morning (M), Afternoon (T, "tarde")
and Night (N) shifts, one shift per week.  Several contract variants exist
(partial rotations, supervisors, fixed shifts), each with its own cycle.

``generate_rotation`` projects the shift of a worker for every day from
``today`` over a two-year horizon.  It is a pure function (``today`` is
injected), which makes it trivial to unit-test.
"""
from __future__ import annotations

from datetime import date, timedelta
from enum import Enum
from typing import List, Optional

MORNING, AFTERNOON, NIGHT = "M", "T", "N"
WEEKS_AHEAD = 104                       # two years of weekly rotations
HORIZON_DAYS = 7 * WEEKS_AHEAD + 1      # days returned by generate_rotation


class RotationPattern(str, Enum):
    STANDARD = "standard"          # M -> N -> T -> M
    SUPERVISOR = "supervisor"      # M -> T -> N -> M
    NO_MORNING = "no_morning"      # N <-> T
    NO_AFTERNOON = "no_afternoon"  # N <-> M
    NO_NIGHT = "no_night"          # T <-> M
    FIXED = "fixed"                # never rotates


# The successor of a shift is the next element of the tuple (cyclically).
_CYCLES = {
    RotationPattern.STANDARD: (NIGHT, AFTERNOON, MORNING),
    RotationPattern.SUPERVISOR: (MORNING, AFTERNOON, NIGHT),
    RotationPattern.NO_MORNING: (NIGHT, AFTERNOON),
    RotationPattern.NO_AFTERNOON: (NIGHT, MORNING),
    RotationPattern.NO_NIGHT: (AFTERNOON, MORNING),
}


def next_shift(current: str, pattern: RotationPattern) -> str:
    """Shift a worker moves to the week after ``current``."""
    if pattern is RotationPattern.FIXED:
        return current
    cycle = _CYCLES[pattern]
    if current not in cycle:
        raise ValueError(f"shift {current!r} is not part of pattern {pattern.value}")
    return cycle[(cycle.index(current) + 1) % len(cycle)]


def generate_rotation(
    start_shift: str,
    pattern: RotationPattern = RotationPattern.STANDARD,
    today: Optional[date] = None,
) -> List[str]:
    """Return the shift code for each day from ``today`` (``HORIZON_DAYS`` items).

    The current week is only partially left, so the first shift lasts until
    Sunday; afterwards the shift changes every 7 days.
    """
    today = today or date.today()
    days_left_this_week = 7 - today.weekday()          # includes today
    if pattern is not RotationPattern.FIXED and start_shift not in _CYCLES[pattern]:
        raise ValueError(f"shift {start_shift!r} is not part of pattern {pattern.value}")

    shifts: List[str] = [start_shift] * days_left_this_week
    current = start_shift
    while len(shifts) < HORIZON_DAYS:
        current = next_shift(current, pattern)
        shifts.extend([current] * 7)
    return shifts[:HORIZON_DAYS]


def shift_on(day: date, start_shift: str, pattern: RotationPattern,
             today: Optional[date] = None) -> str:
    """Shift assigned on a given future (or current) date."""
    today = today or date.today()
    offset = (day - today).days
    if offset < 0:
        raise ValueError("day is in the past")
    return generate_rotation(start_shift, pattern, today)[offset]
