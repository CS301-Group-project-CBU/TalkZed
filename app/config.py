from __future__ import annotations

import os
from pathlib import Path

DEFAULT_DATA_DIR = Path(__file__).resolve().parent.parent.parent / "data"
DATA_DIR = Path(os.environ.get("DICTIONARY_DATA_DIR", str(DEFAULT_DATA_DIR)))

FUZZY_SCORE_CUTOFF = 75.0
FUZZY_MAX_CANDIDATES = 5

# Below this, /detect returns "unknown" rather than guessing.
LANGUAGE_DETECT_CONFIDENCE_FLOOR = 0.2
