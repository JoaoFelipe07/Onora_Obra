"""Pipelines de coleta, limpeza e versionamento de dados históricos."""

from .collector import collect_historic_data
from .quality import detect_anomalies
from .versioning import version_dataset

__all__ = [
    "collect_historic_data",
    "detect_anomalies",
    "version_dataset",
]
