from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from sprint4.bundle_io import save_bundle
from sprint4.modeling import evaluate_model, train_with_dev_selection
from sprint4.registry import promote_model, register_model


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Train and register Sprint 4 champion model.")
    parser.add_argument("--train", default="data/processed/m2_outputs/features_train.parquet")
    parser.add_argument("--dev", default="data/processed/m2_outputs/features_dev.parquet")
    parser.add_argument("--test", default="data/processed/m2_outputs/features_test.parquet")
    parser.add_argument("--version", default="v1")
    parser.add_argument("--registry", default="artifacts/sprint4/model_registry.json")
    parser.add_argument("--output-root", default="artifacts/sprint4/models")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    train_df = pd.read_parquet(args.train)
    dev_df = pd.read_parquet(args.dev)
    test_df = pd.read_parquet(args.test)

    result = train_with_dev_selection(train_df, dev_df)
    test_metrics = evaluate_model(
        result.model,
        test_df,
        result.feature_names,
        result.feature_defaults,
        threshold=0.5,
    )

    bundle_dir = Path(args.output_root) / args.version
    save_bundle(
        bundle_dir,
        model=result.model,
        model_version=args.version,
        feature_names=result.feature_names,
        feature_defaults=result.feature_defaults,
        train_rows=len(train_df),
        dev_rows=len(dev_df),
        test_rows=len(test_df),
        best_c=result.best_c,
        dev_auc=result.dev_auc,
        test_metrics=test_metrics,
        parent_version=None,
    )

    registry_path = Path(args.registry)
    register_model(
        registry_path,
        version=args.version,
        bundle_dir=bundle_dir,
        summary_metrics={"dev_auc_roc": result.dev_auc, "test_auc_roc": test_metrics["auc_roc"]},
        note="Initial champion from M2 engineered features and M3 tabular baseline family.",
        parent_version=None,
    )
    promote_model(registry_path, args.version, reason="Initial Sprint 4 champion deployment.")

    summary_path = bundle_dir / "training_summary.json"
    summary = {
        "version": args.version,
        "best_c": result.best_c,
        "dev_auc_roc": result.dev_auc,
        "test_metrics": test_metrics,
    }
    summary_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))
    print(f"Champion registered and promoted: {args.version}")


if __name__ == "__main__":
    main()

