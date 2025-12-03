"""Rotinas de coleta e padronização de dados históricos."""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Iterable, List, Tuple

import pandas as pd

RAW_DATA_DIR = Path("data/raw")


@dataclass
class DatasetBundle:
    name: str
    frame: pd.DataFrame
    source: Path


def collect_historic_data(patterns: Dict[str, Iterable[str]]) -> List[DatasetBundle]:
    """Carrega diferentes conjuntos de dados com base em padrões glob."""
    bundles: List[DatasetBundle] = []
    for name, glob_patterns in patterns.items():
        frames: List[pd.DataFrame] = []
        sources: List[Path] = []
        for pattern in glob_patterns:
            for file_path in RAW_DATA_DIR.glob(pattern):
                frame = _read_any(file_path)
                if frame.empty:
                    continue
                frame["__dataset_name"] = name
                frame["__source_file"] = file_path.name
                frames.append(frame)
                sources.append(file_path)
        if frames:
            bundles.append(
                DatasetBundle(
                    name=name,
                    frame=pd.concat(frames, ignore_index=True),
                    source=sources[-1],
                )
            )
    return bundles


def _read_any(file_path: Path) -> pd.DataFrame:
    suffix = file_path.suffix.lower()
    if suffix == ".csv":
        return pd.read_csv(file_path)
    if suffix in {".xls", ".xlsx"}:
        return pd.read_excel(file_path)
    if suffix in {".json", ".geojson"}:
        return pd.read_json(file_path)
    raise ValueError(f"Formato não suportado para {file_path}")


def merge_and_align(bundles: Iterable[DatasetBundle], on: List[str]) -> pd.DataFrame:
    """Produz um DataFrame unificado alinhando colunas chave."""
    frames = [bundle.frame for bundle in bundles]
    if not frames:
        return pd.DataFrame()
    base = frames[0]
    for frame in frames[1:]:
        base = base.merge(frame, on=on, how="outer", suffixes=("", "_dup"))
    return base
