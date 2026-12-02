#!/usr/bin/env python3
"""End-to-end demo on synthetic data: rotation + leave + staffing traffic light.

    python scripts/generate_sample_data.py
    python scripts/demo.py [YYYY-MM-DD]
"""
import json
import sys
from collections import defaultdict
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "core"))
from shopfloor.event_sync import LeaveRecord, only_new, split_records
from shopfloor.rotation import RotationPattern, shift_on
from shopfloor.staffing import traffic_light

data = ROOT / "sample_data"
workers = json.loads((data / "workers.json").read_text())
sections = json.loads((data / "sections.json").read_text())
raw = json.loads((data / "leave_records.json").read_text())

records = [LeaveRecord(r["worker_id"], date.fromisoformat(r["start"]),
                       date.fromisoformat(r["end"]), r["kind"]) for r in raw]
_, leave_events = split_records(records)
leave_events = only_new(leave_events, set())

target = date.fromisoformat(sys.argv[1]) if len(sys.argv) > 1 else date.today()
on_leave = {r.worker_id for r in leave_events if r.start <= target <= r.end}

print(f"Staffing on {target}  (leave events loaded: {len(leave_events)})\n")
print(f"{'section':<16}{'shift':<7}{'avail':>6}{'req':>5}  light")
for section, required in sections.items():
    per_shift = defaultdict(int)
    for w in workers:
        if w["section"] != section or w["id"] in on_leave:
            continue
        shift = shift_on(target, w["start_shift"], RotationPattern(w["pattern"]), date.today())
        per_shift[shift] += 1
    for shift in "MTN":
        n = per_shift[shift]
        print(f"{section:<16}{shift:<7}{n:>6}{required:>5}  {traffic_light(n, required)}")
