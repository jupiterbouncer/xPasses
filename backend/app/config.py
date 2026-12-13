"""Application configuration constants for xPasses."""

import os
from pathlib import Path
from tempfile import gettempdir

APP_TITLE: str = "xPasses API"
APP_DESCRIPTION: str = (
    "Tactical football pass-network explorer with archived match reports and StatsBomb Open Data."
)
APP_VERSION: str = "0.1.0"

STATSBOMB_BASE_URL: str = (
    "https://raw.githubusercontent.com/statsbomb/open-data/master/data"
)

BACKEND_ROOT: Path = Path(__file__).resolve().parent.parent
_default_cache = Path(gettempdir()) / "xpasses" if os.getenv("VERCEL") else BACKEND_ROOT / ".cache"
CACHE_ROOT = Path(os.environ.get("XPASSES_CACHE_DIR", _default_cache))
CACHE_DIR = CACHE_ROOT / "statsbomb"
DEMO_DIR = BACKEND_ROOT / "demo_data"

PITCH_LENGTH: float = 120.0
PITCH_WIDTH: float = 80.0
DEFAULT_ZONE_COLS: int = 12
DEFAULT_ZONE_ROWS: int = 8

# Players with fewer passes than this in the selected window are flagged as low-sample (e.g., substitutes).
LOW_SAMPLE_PASS_THRESHOLD: int = 5

CORS_ORIGINS: list[str] = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "http://localhost:4173",
    "http://127.0.0.1:4173",
]
