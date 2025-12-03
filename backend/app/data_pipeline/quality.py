"""Verificações de integridade e limpeza dos datasets."""
from __future__ import annotations

from typing import Dict, List

import pandas as pd


def detect_anomalies(frame: pd.DataFrame) -> Dict[str, List[str]]:
    """Identifica anomalias simples: nulos, duplicados e valores negativos."""
    issues: Dict[str, List[str]] = {
        "missing_columns": [],
        "negative_values": [],
        "duplicate_rows": [],
    }
    if frame.empty:
        issues["missing_columns"].append("DataFrame vazio")
        return issues

    null_cols = [col for col in frame.columns if frame[col].isna().any()]
    issues["missing_columns"].extend(null_cols)

    for col in frame.select_dtypes(include=["number"]).columns:
        if (frame[col] < 0).any():
            issues["negative_values"].append(col)

    dup_mask = frame.duplicated()
    if dup_mask.any():
        issues["duplicate_rows"].append(str(dup_mask.sum()))

    return {key: value for key, value in issues.items() if value}


def apply_basic_cleaning(frame: pd.DataFrame) -> pd.DataFrame:
    cleaned = frame.copy()
    cleaned = cleaned.drop_duplicates()
    cleaned = cleaned.fillna(method="ffill").fillna(method="bfill")
    return cleaned
