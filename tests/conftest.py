"""Make the template's scripts importable in the tests, as they are when
Quarto runs scripts/render_course.py."""

import sys
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"

if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))
