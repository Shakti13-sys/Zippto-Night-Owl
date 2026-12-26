import os
from pathlib import Path

from backend.pipeline import config as pipeline

DB_PATH = Path(os.environ.get("NIGHT_OWL_DB", pipeline.DB_PATH))
ARTIFACTS = Path(os.environ.get("NIGHT_OWL_ARTIFACTS", pipeline.ROOT / "data" / "analytics" / "artifacts.json"))
CORS_ORIGINS = os.environ.get("CORS_ORIGINS", "http://localhost:3000,http://127.0.0.1:3000").split(",")
MEMO_AUTHOR = os.environ.get("MEMO_AUTHOR") or None          # never invented (decision A14)
CITIES = ["Bengaluru", "Gurugram", "Hyderabad", "Mumbai"]
DATA_START, DATA_END, LAUNCH = pipeline.DATA_START, pipeline.DATA_END, pipeline.LAUNCH.date()
