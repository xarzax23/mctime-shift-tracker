# McTime · shift and absence tracker

McTime is a Python reference implementation for turn rotation, shift detection, and absence reconciliation in a manufacturing setting. The demo builds a staffing view and uses an idempotent event key to avoid applying the same absence more than once.

## Run locally

Requires Python 3.12. The core and tests use the standard library.

    python scripts/generate_sample_data.py
    python scripts/demo.py
    python -m unittest discover -s tests -t . -v

See [shift rotation](docs/shift-rotation.md) for the rotation model. All workers, sections, and absences are generated examples. This release covers the tested rules and console demo. Attendance integrations and the web application are outside its scope.
