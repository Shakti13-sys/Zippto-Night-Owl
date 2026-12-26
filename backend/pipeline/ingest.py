"""Read the original ZIP in memory. Nothing is extracted to disk or written back."""
import hashlib
import io
import json
import zipfile

import pandas as pd

from . import config
from .errors import require

CSV_FILES = ["orders", "customers", "stores", "riders", "experiment_assignment", "cost_rider_by_hour"]


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def load_raw(zip_path=config.RAW_ZIP, expected_sha=config.RAW_ZIP_SHA256):
    digest = sha256_file(zip_path)
    require(expected_sha is None or digest == expected_sha, f"Raw ZIP hash mismatch: {digest}")
    tables, members = {}, {}
    with zipfile.ZipFile(zip_path) as z:
        for name in CSV_FILES:
            blob = z.read(f"{name}.csv")
            # Everything stays text here; typing is an explicit cleaning step.
            tables[name] = pd.read_csv(io.BytesIO(blob), dtype=str, keep_default_na=False)
            members[f"{name}.csv"] = hashlib.sha256(blob).hexdigest()
        blob = z.read("cost_sheet.json")
        tables["cost_sheet"] = json.loads(blob)
        members["cost_sheet.json"] = hashlib.sha256(blob).hexdigest()
    return tables, {"zip_sha256": digest, "members": members}
