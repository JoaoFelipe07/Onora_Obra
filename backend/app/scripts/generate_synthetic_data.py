"""Gera conjuntos sintéticos para testes locais."""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

RAW_DIR = Path("data/raw")
CUSTOS_DIR = RAW_DIR / "custos"
CRONOGRAMAS_DIR = RAW_DIR / "cronogramas"
SENSORES_DIR = RAW_DIR / "sensores"


def ensure_directories() -> None:
    for directory in (CUSTOS_DIR, CRONOGRAMAS_DIR, SENSORES_DIR):
        directory.mkdir(parents=True, exist_ok=True)


def build_cost_dataset(rng: np.random.Generator, records: int = 240) -> pd.DataFrame:
    materials = {
        "CBUQ": 320.0,
        "BGS": 210.0,
        "Brita": 280.0,
        "Concreto": 450.0,
        "Solo-cimento": 190.0,
    }
    road_types = {
        "Rodovia": 1.0,
        "Marginal": 0.92,
        "Acesso": 0.85,
    }
    locations = {
        "SP": 1.08,
        "RJ": 1.05,
        "MG": 1.0,
        "BA": 0.97,
        "PR": 0.95,
    }

    rows = []
    for project_id in range(1, records + 1):
        material, base_cost = rng.choice(list(materials.items()))
        road_type, road_factor = rng.choice(list(road_types.items()))
        location, location_factor = rng.choice(list(locations.items()))

        quantity = float(rng.uniform(80, 600))
        total_length = float(rng.uniform(0.5, 15.0))
        soil_risk = float(rng.uniform(0.8, 1.3))
        traffic_pressure = float(rng.uniform(0.7, 1.25))

        unit_cost = base_cost * road_factor * location_factor * soil_risk * 0.95
        unit_cost = unit_cost * (0.9 + 0.2 * rng.random())
        unit_cost = round(unit_cost, 2)

        budget = round(unit_cost * quantity * (0.95 + 0.15 * rng.random()), 2)

        rows.append(
            {
                "project_id": project_id,
                "quantity": round(quantity, 2),
                "total_length": round(total_length, 2),
                "budget": budget,
                "material_type": material,
                "road_type": road_type,
                "location": location,
                "soil_risk": round(soil_risk, 3),
                "traffic_pressure": round(traffic_pressure, 3),
                "unit_cost": unit_cost,
            }
        )

    return pd.DataFrame(rows)


def build_schedule_dataset(rng: np.random.Generator, records: int = 80) -> pd.DataFrame:
    rows = []
    for project_id in range(1, records + 1):
        planned_days = rng.integers(90, 360)
        delay_factor = rng.uniform(0.85, 1.2)
        actual_days = int(planned_days * delay_factor)
        weather_risk = round(rng.uniform(0.05, 0.25), 3)
        equipment_uptime = round(rng.uniform(0.6, 0.95), 3)
        rows.append(
            {
                "project_id": project_id,
                "planned_days": int(planned_days),
                "actual_days": actual_days,
                "weather_risk": weather_risk,
                "equipment_uptime": equipment_uptime,
            }
        )
    return pd.DataFrame(rows)


def build_sensors_dataset(rng: np.random.Generator, records: int = 150) -> pd.DataFrame:
    equipment_ids = [f"EQP-{i:03d}" for i in range(1, 26)]
    rows = []
    for _ in range(records):
        rows.append(
            {
                "equipment_id": rng.choice(equipment_ids),
                "timestamp": pd.Timestamp("2024-01-01") + pd.to_timedelta(int(rng.integers(0, 180)), unit="D"),
                "utilization_rate": round(rng.uniform(0.45, 0.98), 3),
                "fuel_consumption_lh": round(rng.uniform(12, 35), 2),
            }
        )
    return pd.DataFrame(rows)


def main() -> None:
    ensure_directories()
    rng = np.random.default_rng(seed=2025)

    cost_df = build_cost_dataset(rng)
    cost_df.to_csv(CUSTOS_DIR / "custos_demo.csv", index=False)

    schedule_df = build_schedule_dataset(rng)
    schedule_df.to_csv(CRONOGRAMAS_DIR / "cronogramas_demo.csv", index=False)

    sensors_df = build_sensors_dataset(rng)
    sensors_df.to_json(SENSORES_DIR / "sensores_demo.json", orient="records", lines=False, date_format="iso")

    print("Conjuntos sintéticos gerados em data/raw")


if __name__ == "__main__":
    main()
