"""Integrações externas configuráveis."""

from .providers import ERPAPI, SupplierAPI, TelemetryAPI, IntegrationConfig

__all__ = [
    "ERPAPI",
    "SupplierAPI",
    "TelemetryAPI",
    "IntegrationConfig",
]
