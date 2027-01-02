from __future__ import annotations

import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
import sys

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from sprint4.bundle_io import load_bundle, save_bundle
from sprint4.modeling import evaluate_model, train_with_dev_selection
from sprint4.registry import load_registry, promote_model, register_model


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Retrain with extended data and compare vs active model.")
    parser.add_argument("--new-data", required=True, help="Parquet file with new labelled rows.")
    parser.add_argument("--train", default="data/processed/m2_outputs/features_train.parquet")
    parser.add_argument("--dev", default="data/processed/m2_outputs/features_dev.parquet")
    parser.add_argument("--test", default="data/processed/m2_outputs/features_test.parquet")
    parser.add_argument("--version", default="v2")
    parser.add_argument("--registry", default="artifacts/sprint4/model_registry.json")
    parser.add_argument("--output-root", default="artifacts/sprint4/models")
    parser.add_argument("--tolerance", type=float, default=0.01)
    parser.add_argument("--auto-promote", action="store_true")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    registry_path = Path(args.registry)
    registry = load_registry(registry_path)
    active_version = registry.get("active_version")
    if not active_version:
        raise RuntimeError("No active model found. Train a champion first.")

    active_bundle_dir = Path(registry["models"][active_version]["bundle_dir"])
    active_bundle = load_bundle(active_bundle_dir)
    active_metadata = active_bundle["metadata"]
    feature_names = active_metadata["feature_contract"]["feature_names"]
    feature_defaults = active_metadata["feature_contract"]["feature_defaults"]
    threshold = float(active_metadata["test_metrics"]["threshold"])

    train_df = pd.read_parquet(args.train)
    dev_df = pd.read_parquet(args.dev)
    test_df = pd.read_parquet(args.test)
    new_df = pd.read_parquet(args.new_data)

    required = set(feature_names) | {"label"}
    missing = required - set(new_df.columns)
    if missing:
        raise ValueError(f"New data missing required columns: {sorted(missing)}")
    if new_df.empty:
        raise ValueError("New data is empty.")
    unknown_features = sorted(
        set(new_df.columns)
        - set(feature_names)
        - {"label", "image_id", "lesion_id"}
    )
    if unknown_features:
        raise ValueError(f"New data contains features outside the existing contract: {unknown_features}")
    if new_df["label"].isna().any():
        raise ValueError("New data contains null labels.")
    labels = set(pd.to_numeric(new_df["label"], errors="coerce").dropna().astype(int).tolist())
    if not labels or not labels.issubset({0, 1}):
        raise ValueError("New data labels must contain only binary values 0 and 1.")
    if len(labels) < 2:
        raise ValueError("New data must contain both label classes.")

    for split_name, split_df in (("train", train_df), ("dev", dev_df), ("test", test_df)):
        if split_df.empty:
            raise ValueError(f"{split_name} split is empty.")
        if "label" not in split_df:
            raise ValueError(f"{split_name} split is missing required 'label' column.")
    for id_column in ("image_id", "lesion_id"):
        if id_column not in test_df:
            continue
        test_ids = set(test_df[id_column].dropna())
        for split_name, split_df in (("train", train_df), ("dev", dev_df), ("new-data", new_df)):
            if id_column not in split_df:
                continue
            overlap = set(split_df[id_column].dropna()) & test_ids
            if overlap:
                raise ValueError(
                    f"Held-out test split overlaps with {split_name} data by {id_column}."
                )

    extended_train = pd.concat([train_df, new_df], ignore_index=True)
    result = train_with_dev_selection(extended_train, dev_df)

    challenger_metrics = evaluate_model(
        result.model,
        test_df,
        result.feature_names,
        result.feature_defaults,
        threshold=threshold,
    )
    champion_metrics = evaluate_model(
        active_bundle["model"],
        test_df,
        feature_names,
        feature_defaults,
        threshold=threshold,
    )

    auc_delta = challenger_metrics["auc_roc"] - champion_metrics["auc_roc"]
    approve = bool(challenger_metrics["auc_roc"] >= champion_metrics["auc_roc"] - float(args.tolerance))

    bundle_dir = Path(args.output_root) / args.version
    save_bundle(
        bundle_dir,
        model=result.model,
        model_version=args.version,
        feature_names=result.feature_names,
        feature_defaults=result.feature_defaults,
        train_rows=len(extended_train),
        dev_rows=len(dev_df),
        test_rows=len(test_df),
        best_c=result.best_c,
        dev_auc=result.dev_auc,
        test_metrics=challenger_metrics,
        parent_version=active_version,
    )
    register_model(
        registry_path,
        version=args.version,
        bundle_dir=bundle_dir,
        summary_metrics={"dev_auc_roc": result.dev_auc, "test_auc_roc": challenger_metrics["auc_roc"]},
        note=f"Retrained with {len(new_df)} new rows.",
        parent_version=active_version,
    )

    promoted = False
    if approve and args.auto_promote:
        promote_model(
            registry_path,
            args.version,
            reason=(
                f"Challenger passed gate: auc_delta={auc_delta:.6f}, "
                f"tolerance={float(args.tolerance):.6f}."
            ),
        )
        promoted = True

    results = {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "champion_version_before": active_version,
        "challenger_version": args.version,
        "new_rows": int(len(new_df)),
        "held_out_test": {
            "path": str(Path(args.test)),
            "rows": int(len(test_df)),
            "sha256": hashlib.sha256(Path(args.test).read_bytes()).hexdigest(),
        },
        "champion_test_metrics": champion_metrics,
        "challenger_test_metrics": challenger_metrics,
        "auc_delta": auc_delta,
        "gate_tolerance": float(args.tolerance),
        "gate_passed": approve,
        "promoted": promoted,
    }

    out_path = bundle_dir / "comparison_report.json"
    out_path.write_text(json.dumps(results, indent=2), encoding="utf-8")
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()

