from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import joblib


def save_bundle(
    bundle_dir: Path,
    *,
    model: Any,
    model_version: str,
    feature_names: list[str],
    feature_defaults: dict[str, float],
    train_rows: int,
    dev_rows: int,
    test_rows: int,
    best_c: float,
    dev_auc: float,
    test_metrics: dict[str, float],
    parent_version: str | None,
) -> None:
    bundle_dir.mkdir(parents=True, exist_ok=True)
    model_path = bundle_dir / "model.joblib"
    metadata_path = bundle_dir / "metadata.json"

    joblib.dump(model, model_path)

    metadata = {
        "model_version": model_version,
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "model_family": "logistic_regression",
        "best_hyperparameters": {"C": best_c, "solver": "lbfgs", "class_weight": "balanced"},
        "selection_metric": {"dev_auc_roc": dev_auc},
        "parent_version": parent_version,
        "feature_contract": {
            "feature_names": feature_names,
            "feature_defaults": feature_defaults,
        },
        "dataset_sizes": {"train": train_rows, "dev": dev_rows, "test": test_rows},
        "test_metrics": test_metrics,
    }
    metadata_path.write_text(json.dumps(metadata, indent=2), encoding="utf-8")


def load_bundle(bundle_dir: Path) -> dict[str, Any]:
    model_path = bundle_dir / "model.joblib"
    metadata_path = bundle_dir / "metadata.json"
    if not model_path.exists():
        raise FileNotFoundError(f"Missing model file: {model_path}")
    if not metadata_path.exists():
        raise FileNotFoundError(f"Missing metadata file: {metadata_path}")

    metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
    model = joblib.load(model_path)
    return {"model": model, "metadata": metadata}

