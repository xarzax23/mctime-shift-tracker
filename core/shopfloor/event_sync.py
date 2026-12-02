"""Idempotent synchronisation of leave / absence records.

Records come from an external HR system.  Each run must insert only what is
new, so re-running the job never duplicates rows.  Records are classified as
*unjustified absences* (counted against the worker) or *leave events*
(vacation, sick leave, ...) which take the worker out of the shift plan.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from typing import Iterable, List, Set, Tuple

ABSENCE_KEYWORDS = (
    "ausencia injustificada con trabajo sin retorno",
    "falta al trabajo injustificada",
)
SICK_LEAVE = ("baja medica ec", "baja medica at")


@dataclass(frozen=True)
class LeaveRecord:
    worker_id: int
    start: date
    end: date
    kind: str                      # free text from the HR system

    @property
    def days(self) -> int:
        return (self.end - self.start).days + 1

    @property
    def key(self) -> Tuple[int, date, date]:
        return (self.worker_id, self.start, self.end)


def is_unjustified_absence(record: LeaveRecord) -> bool:
    return record.kind.strip().lower() in ABSENCE_KEYWORDS


def shift_code(record: LeaveRecord) -> str:
    """Code painted on the shift calendar: V vacation, B sick leave, L other."""
    kind = record.kind.strip().lower()
    if kind == "vacaciones":
        return "V"
    if kind in SICK_LEAVE:
        return "B"
    return "L"


def split_records(records: Iterable[LeaveRecord]) -> Tuple[List[LeaveRecord], List[LeaveRecord]]:
    absences: List[LeaveRecord] = []
    events: List[LeaveRecord] = []
    for rec in records:
        (absences if is_unjustified_absence(rec) else events).append(rec)
    return absences, events


def only_new(incoming: Iterable[LeaveRecord], existing_keys: Set[Tuple[int, date, date]]) -> List[LeaveRecord]:
    """Filter out records already stored. O(n) thanks to the key set."""
    seen = set(existing_keys)
    fresh: List[LeaveRecord] = []
    for rec in incoming:
        if rec.key not in seen:
            seen.add(rec.key)
            fresh.append(rec)
    return fresh


def absence_days_by_worker(absences: Iterable[LeaveRecord]) -> dict:
    totals: dict = {}
    for rec in absences:
        totals[rec.worker_id] = totals.get(rec.worker_id, 0) + rec.days
    return totals
