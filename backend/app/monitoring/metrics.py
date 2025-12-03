"""Registro simples de métricas e drifts para a IA."""
from __future__ import annotations

from collections import defaultdict, deque
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import datetime
from typing import Deque, Dict, Generator, Tuple

from fastapi import Request


@dataclass
class MetricRecord:
    timestamp: datetime
    path: str
    status_code: int
    duration_ms: float


class MetricsRegistry:
    def __init__(self) -> None:
        self._requests: Deque[MetricRecord] = deque(maxlen=500)
        self._errors: Dict[str, int] = defaultdict(int)

    def add(self, record: MetricRecord) -> None:
        self._requests.append(record)
        if record.status_code >= 400:
            self._errors[record.path] += 1

    def summary(self) -> Dict[str, Dict[str, float]]:
        total = len(self._requests)
        if not total:
            return {"requests": {"count": 0}}
        mean_duration = sum(r.duration_ms for r in self._requests) / total
        return {
            "requests": {
                "count": total,
                "mean_duration_ms": round(mean_duration, 2),
                "last_path": self._requests[-1].path,
            },
            "errors": dict(self._errors),
        }


REGISTRY = MetricsRegistry()


@contextmanager
def capture_request_metric(path: str) -> Generator[None, None, None]:
    start = datetime.utcnow()
    yield
    end = datetime.utcnow()
    duration = (end - start).total_seconds() * 1000
    REGISTRY.add(
        MetricRecord(
            timestamp=end,
            path=path,
            status_code=200,
            duration_ms=duration,
        )
    )


def record_from_request(request: Request, status_code: int, duration_ms: float) -> None:
    REGISTRY.add(
        MetricRecord(
            timestamp=datetime.utcnow(),
            path=request.url.path,
            status_code=status_code,
            duration_ms=duration_ms,
        )
    )
