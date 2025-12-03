"""Versionamento simples dos datasets processados."""
from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import Optional

import pandas as pd

PROCESSED_DIR = Path("data/processed")
PROCESSED_DIR.mkdir(parents=True, exist_ok=True)


def version_dataset(frame: pd.DataFrame, name: str, tag: Optional[str] = None) -> Path:
    timestamp = datetime.utcnow().strftime("%Y%m%dT%H%M%SZ")
    safe_tag = f"_{tag}" if tag else ""
    path = PROCESSED_DIR / f"{name}{safe_tag}_{timestamp}.parquet"
    frame.to_parquet(path, index=False)
    return path
