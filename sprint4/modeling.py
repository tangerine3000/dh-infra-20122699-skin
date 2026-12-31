from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score, precision_score, recall_score, roc_auc_score

META_COLUMNS = {"image_id", "lesion_id", "label"}


@dataclass(frozen=True)
class TrainingResult:
    model: LogisticRegression
    feature_names: list[str]
    feature_defaults: dict[str, float]
    best_c: float
    dev_auc: float


def feature_columns(frame: pd.DataFrame) -> list[str]:
    cols = [c for c in frame.columns if c not in META_COLUMNS]
    if not cols:
        raise ValueError("No feature columns found. Expected engineered feature columns plus label.")
    return cols


def validate_split(frame: pd.DataFrame, split_name: str) -> None:
    if "label" not in frame.columns:
        raise ValueError(f"{split_name} split is missing required 'label' column.")
    if frame.empty:
        raise ValueError(f"{split_name} split is empty.")


def build_feature_defaults(train_features: pd.DataFrame) -> dict[str, float]:
    defaults: dict[str, float] = {}
    for column in train_features.columns:
        series = pd.to_numeric(train_features[column], errors="coerce")
        med = float(series.median())
        defaults[column] = 0.0 if np.isnan(med) else med
    return defaults


def align_feature_frame(
    frame: pd.DataFrame,
    feature_names: list[str],
    feature_defaults: dict[str, float],
) -> pd.DataFrame:
    aligned = pd.DataFrame(index=frame.index)
    for column in feature_names:
        raw = frame[column] if column in frame.columns else pd.Series(index=frame.index, dtype=float)
        numeric = pd.to_numeric(raw, errors="coerce").fillna(feature_defaults[column])
        aligned[column] = numeric.astype(float)
    return aligned


def train_with_dev_selection(
    train_df: pd.DataFrame,
    dev_df: pd.DataFrame,
    c_values: Iterable[float] = (0.1, 1.0, 10.0),
    random_state: int = 42,
) -> TrainingResult:
    validate_split(train_df, "train")
    validate_split(dev_df, "dev")

    feature_names = feature_columns(train_df)
    defaults = build_feature_defaults(train_df[feature_names])

    x_train = align_feature_frame(train_df, feature_names, defaults)
    y_train = train_df["label"].astype(int)
    x_dev = align_feature_frame(dev_df, feature_names, defaults)
    y_dev = dev_df["label"].astype(int)

    best_model: LogisticRegression | None = None
    best_c = 0.0
    best_auc = float("-inf")

    for c_value in c_values:
        model = LogisticRegression(
            C=float(c_value),
            max_iter=5000,
            class_weight="balanced",
            solver="lbfgs",
            random_state=random_state,
        )
        model.fit(x_train, y_train)
        dev_prob = model.predict_proba(x_dev)[:, 1]
        dev_auc = roc_auc_score(y_dev, dev_prob)
        if dev_auc > best_auc:
            best_auc = float(dev_auc)
            best_model = model
            best_c = float(c_value)

    if best_model is None:
        raise RuntimeError("Could not train model: no candidate model was selected.")

    return TrainingResult(
        model=best_model,
        feature_names=feature_names,
        feature_defaults=defaults,
        best_c=best_c,
        dev_auc=best_auc,
    )


def evaluate_model(
    model: LogisticRegression,
    frame: pd.DataFrame,
    feature_names: list[str],
    feature_defaults: dict[str, float],
    threshold: float = 0.5,
) -> dict[str, float]:
    validate_split(frame, "evaluation")
    x = align_feature_frame(frame, feature_names, feature_defaults)
    y = frame["label"].astype(int).to_numpy()
    prob = model.predict_proba(x)[:, 1]
    pred = (prob >= threshold).astype(int)

    tn = int(((pred == 0) & (y == 0)).sum())
    fp = int(((pred == 1) & (y == 0)).sum())
    fn = int(((pred == 0) & (y == 1)).sum())
    tp = int(((pred == 1) & (y == 1)).sum())

    return {
        "auc_roc": float(roc_auc_score(y, prob)),
        "precision": float(precision_score(y, pred, zero_division=0)),
        "recall": float(recall_score(y, pred, zero_division=0)),
        "f1": float(f1_score(y, pred, zero_division=0)),
        "threshold": float(threshold),
        "tn": tn,
        "fp": fp,
        "fn": fn,
        "tp": tp,
        "support": int(len(y)),
    }

