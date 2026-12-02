"""Staffing traffic light per production section (illustrative simplification).

Each section needs a number of operators per shift.  The dashboard compares
the operators actually available (after leave, swaps, ...) with the requirement
and paints the section green / amber / red using configurable thresholds.
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Thresholds:
    green_at_or_above: int = 0      # surplus/deficit >= this -> green
    red_at_or_below: int = -5       # surplus/deficit <= this -> red


def balance(available: int, required: int) -> int:
    return available - required


def traffic_light(available: int, required: int, th: Thresholds = Thresholds()) -> str:
    delta = balance(available, required)
    if delta >= th.green_at_or_above:
        return "green"
    if delta <= th.red_at_or_below:
        return "red"
    return "amber"
