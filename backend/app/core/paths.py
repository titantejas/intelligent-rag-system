
import os
from pathlib import Path

# Installed application can specify its writable data directory.
configured_dir = os.getenv("RAG_DATA_DIR")

if configured_dir:
    DATA_DIR = Path(configured_dir).expanduser().resolve()
else:
    # Development fallback: project_root/data
    DATA_DIR = Path(__file__).resolve().parents[3] / "data"

CHROMA_DIR = DATA_DIR / "chroma"
UPLOAD_DIR = DATA_DIR / "uploads"
LOG_DIR = DATA_DIR / "logs"
MODEL_DIR = DATA_DIR / "models"

for directory in (
    DATA_DIR,
    CHROMA_DIR,
    UPLOAD_DIR,
    LOG_DIR,
    MODEL_DIR,
):
    directory.mkdir(parents=True, exist_ok=True)
