"""Infer a worker's current shift pattern from their clock-in schedule history.

Input is the list of weekly schedule labels coming from the time-attendance
system (free text such as ``"Morning 06:00-14:00"`` or just ``"07:00-15:00"``).
The detector classifies each week as M/T/N, splits the history into three
3-week cycles and looks for the repeating structure:

* 1 distinct shift per cycle  -> fixed shift      ("estatica-M")
* 2 distinct shifts per cycle -> partial rotation ("sinNoche-T", ...)
* 3 distinct shifts per cycle -> full rotation, so predict the *next* shift
"""
from __future__ import annotations

import re
from collections import Counter
from datetime import datetime, time
from typing import List, Sequence

SHIFT_NAMES = ("Mañana", "Tarde", "Noche")
UNKNOWN = "Horario desconocido"


def detect_shift(schedule: str) -> str:
    """Classify a free-text schedule as Mañana / Tarde / Noche."""
    lowered = schedule.lower()
    for name in SHIFT_NAMES:
        if name.lower() in lowered:
            return name

    match = re.search(r"(\d{1,2}:\d{2})", schedule)
    if not match:
        return UNKNOWN
    start = datetime.strptime(match.group(1), "%H:%M").time()
    if time(5, 0) <= start < time(14, 0):
        return "Mañana"
    if time(14, 0) <= start < time(22, 0):
        return "Tarde"
    return "Noche"


def next_shift(current: str, reverse: bool = False) -> str:
    """Next shift in a full rotation.

    Normal rotation: Mañana -> Noche -> Tarde. Reverse (night-first
    contracts): Mañana -> Tarde -> Noche.
    """
    order = ["Mañana", "Tarde", "Noche"] if reverse else ["Mañana", "Noche", "Tarde"]
    return order[(order.index(current) + 1) % 3]


def detect_pattern(shifts: Sequence[str], reverse: bool = False) -> str:
    cycles = [list(shifts[:3]), list(shifts[3:6]), list(shifts[6:])]
    distinct = [len(set(c)) for c in cycles]
    repeated = {k: v for k, v in Counter(distinct).items() if v > 1}

    if not repeated:                      # no stable structure: trust last week
        return cycles[-1][-1]

    dominant = max(repeated, key=lambda k: (repeated[k], k))
    idx = max(i for i, c in enumerate(cycles) if len(set(c)) == dominant)
    cycle = cycles[idx]

    if dominant == 1:
        return f"estatica-{cycle[0][0]}"
    if dominant == 2:
        missing = (set(SHIFT_NAMES) - set(cycle)).pop()
        return f"sin{missing}-{cycle[0][0] if idx == 1 else cycle[1][0]}"
    # dominant == 3: full rotation, predict the next shift
    if idx == 1:
        return next_shift(cycle[-1], reverse)
    return next_shift(shifts[-1], reverse)


def current_schedule(weekly_labels: Sequence[str], reverse: bool = False) -> str:
    """Public entry point: label history (oldest first) -> current pattern."""
    if not weekly_labels:
        raise ValueError("empty history")
    *previous, last = weekly_labels
    if len(weekly_labels) < 9:            # not enough history to find a pattern
        return detect_shift(last)
    shifts: List[str] = [detect_shift(label) for label in previous]
    if UNKNOWN in shifts:
        return "unknown"
    return detect_pattern(shifts, reverse)
