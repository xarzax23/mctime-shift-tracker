# Shift-rotation algorithms

## Projection (`rotation.py`)

Each pattern is a cycle; the worker advances to the next element every week.

| Pattern | Cycle |
|---|---|
| standard | M → N → T → M |
| supervisor | M → T → N → M |
| no morning | N ↔ T |
| no afternoon | N ↔ M |
| no night | T ↔ M |
| fixed | never changes |

The first shift lasts only until Sunday of the current week; the result is a list of
729 daily codes (104 weeks + today). `today` is injected for deterministic tests.

## Inference (`shift_detection.py`)

Given the weekly schedule labels (oldest first):

1. Each label becomes M / T / N (by keyword, otherwise by start time:
   05:00–14:00 morning, 14:00–22:00 afternoon, else night).
2. With fewer than 9 weeks of history the latest label wins.
3. Otherwise the history is cut into three 3-week cycles and the number of distinct
   shifts per cycle is compared: 1 → fixed, 2 → partial rotation, 3 → full rotation
   (predict the next shift, direction depending on contract type).
4. If no structure repeats, the last observed shift is returned.

## Reconciliation (`ShiftReconciler.java`)

The first clock-in of the day (00–05 night, 05–12 morning, otherwise afternoon)
overrides the planned label while preserving partial-rotation constraints.
