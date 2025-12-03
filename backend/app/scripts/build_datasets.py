"""CLI para montar datasets consolidados."""
from __future__ import annotations

import argparse
from pathlib import Path

from app.data_pipeline import collect_historic_data, detect_anomalies, version_dataset


def main() -> None:
    parser = argparse.ArgumentParser(description="Gera dataset mestre de custos")
    parser.add_argument("--tag", help="Tag opcional para versionamento", default=None)
    args = parser.parse_args()

    bundles = collect_historic_data(
        {
            "custos": ["custos/*.csv", "custos/*.parquet"],
            "cronogramas": ["cronogramas/*.csv"],
            "sensores": ["sensores/*.json"],
        }
    )

    if not bundles:
        raise SystemExit("Nenhum dataset encontrado em data/raw")

    custos_bundle = next((b for b in bundles if b.name == "custos"), None)
    if custos_bundle is None:
        raise SystemExit("Dataset de custos é obrigatório para o treinamento")

    issues = detect_anomalies(custos_bundle.frame)
    if issues:
        print("Problemas encontrados:", issues)

    cleaned = custos_bundle.frame.dropna(subset=["unit_cost"])  # garante alvo
    dest = version_dataset(cleaned, name="custos_master", tag=args.tag)
    print(f"Dataset versionado em {dest}")

    latest_snapshot = Path("data/processed/custos_master.parquet")
    cleaned.to_parquet(latest_snapshot, index=False)
    print(f"Snapshot atual salvo em {latest_snapshot}")


if __name__ == "__main__":
    main()
