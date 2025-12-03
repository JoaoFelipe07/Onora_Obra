"""Pipeline de treinamento para modelos de custo."""
from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Tuple

import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error
from sklearn.model_selection import GridSearchCV, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

DATASET_PATH = Path("data/processed/custos_master.parquet")
MODEL_DIR = Path("backend/artifacts")
MODEL_DIR.mkdir(parents=True, exist_ok=True)


@dataclass
class TrainingArtifacts:
    model_path: Path
    metrics_path: Path


def load_dataset(path: Path = DATASET_PATH) -> pd.DataFrame:
    if not path.exists():
        raise FileNotFoundError(f"Dataset não encontrado em {path}")
    return pd.read_parquet(path)


def split_data(df: pd.DataFrame) -> Tuple[pd.DataFrame, pd.DataFrame, pd.Series, pd.Series]:
    features = df.drop(columns=["unit_cost"])
    target = df["unit_cost"]
    return train_test_split(features, target, test_size=0.2, random_state=42)


def build_search_pipeline(df: pd.DataFrame) -> GridSearchCV:
    numeric_features = [col for col in ["quantity", "total_length", "budget"] if col in df.columns]
    categorical_features = [col for col in ["material_type", "road_type", "location"] if col in df.columns]

    transformers = []
    if numeric_features:
        transformers.append(("num", StandardScaler(), numeric_features))
    if categorical_features:
        transformers.append(("cat", OneHotEncoder(handle_unknown="ignore"), categorical_features))

    remainder = "drop" if transformers else "passthrough"
    preprocessor = ColumnTransformer(transformers=transformers, remainder=remainder)

    model = RandomForestRegressor(random_state=42, n_jobs=-1)

    pipe = Pipeline(steps=[("preprocess", preprocessor), ("model", model)])

    search = GridSearchCV(
        pipe,
        param_grid={
            "model__n_estimators": [100, 200],
            "model__max_depth": [None, 10, 20],
        },
        scoring="neg_mean_absolute_error",
        cv=3,
        n_jobs=-1,
    )
    return search


def train_and_persist(dataset_path: Path = DATASET_PATH) -> TrainingArtifacts:
    df = load_dataset(dataset_path)
    X_train, X_test, y_train, y_test = split_data(df)

    search = build_search_pipeline(df)
    search.fit(X_train, y_train)

    predictions = search.predict(X_test)
    metrics = {
        "mae": float(mean_absolute_error(y_test, predictions)),
        "rmse": float(np.sqrt(mean_squared_error(y_test, predictions))),
        "best_params": search.best_params_,
    }

    model_path = MODEL_DIR / "cost_predictor.joblib"
    joblib.dump(search.best_estimator_, model_path)

    metrics_path = MODEL_DIR / "cost_predictor_metrics.json"
    metrics_path.write_text(json.dumps(metrics, indent=2))

    return TrainingArtifacts(model_path=model_path, metrics_path=metrics_path)


if __name__ == "__main__":
    artifacts = train_and_persist()
    print(f"Modelo salvo em {artifacts.model_path}")
    print(f"Métricas registradas em {artifacts.metrics_path}")
