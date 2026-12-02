#!/usr/bin/env python3
"""Generate fully synthetic workers and leave records (deterministic seed).

Nothing here derives from real people or from any company: names are
"Worker 001", section sizes are arbitrary.
"""
import json
import random
import sys
from datetime import date, timedelta
from pathlib import Path

SECTIONS = {            # section -> operators required per shift (arbitrary demo values)
    "screen_printing": 3, "laser": 3, "embroidery": 2, "digital": 3,
    "heat_press": 3, "sublimation": 3, "packing": 3,
}
SHIFTS = ["M", "T", "N"]
LEAVE_KINDS = ["Vacaciones", "Baja Medica EC", "Permiso", "Falta al trabajo injustificada"]


def build(seed: int = 42, workers_per_section: int = 9):
    rng = random.Random(seed)
    workers, leaves, wid = [], [], 0
    today = date.today()
    for section in SECTIONS:
        for _ in range(workers_per_section):
            wid += 1
            workers.append({"id": wid, "name": f"Worker {wid:03d}", "section": section,
                            "start_shift": rng.choice(SHIFTS),
                            "pattern": rng.choices(["standard", "supervisor", "fixed"], [8, 1, 2])[0]})
            for _ in range(rng.randint(0, 2)):
                start = today + timedelta(days=rng.randint(0, 40))
                leaves.append({"worker_id": wid, "start": start.isoformat(),
                               "end": (start + timedelta(days=rng.randint(0, 9))).isoformat(),
                               "kind": rng.choice(LEAVE_KINDS)})
    return workers, leaves


if __name__ == "__main__":
    out = Path(__file__).resolve().parents[1] / "sample_data"
    out.mkdir(exist_ok=True)
    workers, leaves = build()
    (out / "workers.json").write_text(json.dumps(workers, indent=2), encoding="utf-8")
    (out / "leave_records.json").write_text(json.dumps(leaves, indent=2), encoding="utf-8")
    (out / "sections.json").write_text(json.dumps(SECTIONS, indent=2), encoding="utf-8")
    print(f"wrote {len(workers)} workers, {len(leaves)} leave records to {out}", file=sys.stderr)
