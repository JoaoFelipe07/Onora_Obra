"""Adaptadores para integrações externas futuras."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, Optional

import httpx


@dataclass
class IntegrationConfig:
    base_url: str
    token: Optional[str] = None


class SupplierAPI:
    def __init__(self, config: IntegrationConfig) -> None:
        self.config = config

    async def fetch_material_prices(self) -> Dict[str, Any]:
        headers = {"Authorization": f"Bearer {self.config.token}"} if self.config.token else {}
        async with httpx.AsyncClient() as client:
            response = await client.get(f"{self.config.base_url}/materials", headers=headers, timeout=5)
            response.raise_for_status()
            return response.json()


class TelemetryAPI:
    def __init__(self, config: IntegrationConfig) -> None:
        self.config = config

    async def fetch_equipment_status(self, equipment_id: str) -> Dict[str, Any]:
        async with httpx.AsyncClient() as client:
            response = await client.get(f"{self.config.base_url}/telemetry/{equipment_id}", timeout=5)
            response.raise_for_status()
            return response.json()


class ERPAPI:
    def __init__(self, config: IntegrationConfig) -> None:
        self.config = config

    async def push_estimation(self, payload: Dict[str, Any]) -> None:
        headers = {"Authorization": f"Bearer {self.config.token}"} if self.config.token else {}
        async with httpx.AsyncClient() as client:
            response = await client.post(f"{self.config.base_url}/estimations", json=payload, headers=headers, timeout=5)
            response.raise_for_status()
