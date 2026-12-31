from __future__ import annotations

import os
import time
from pathlib import Path

import pandas as pd
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, ConfigDict, Field

from sprint4.bundle_io import load_bundle
from sprint4.registry import load_registry


class PredictRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    features: dict[str, float] = Field(
        description="Feature-value mapping. Unknown features are rejected.",
        min_length=1,
    )


class PredictResponse(BaseModel):
    model_version: str
    predicted_probability: float
    predicted_class: int
    threshold: float
    latency_ms: float


class BatchRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    rows: list[PredictRequest] = Field(min_length=1, max_length=256)


app = FastAPI(title="Dermalens Sprint 4 Inference API", version="1.0.0")
STATE: dict[str, object] = {}


def _registry_path() -> Path:
    return Path(os.getenv("SPRINT4_REGISTRY_PATH", "artifacts/sprint4/model_registry.json"))


def _load_active_bundle() -> None:
    registry = load_registry(_registry_path())
    active = registry.get("active_version")
    if not active:
        raise RuntimeError("No active model in registry. Train and promote a model first.")
    model_entry = registry["models"].get(active)
    if not model_entry:
        raise RuntimeError(f"Active model '{active}' is missing from registry.")

    bundle = load_bundle(Path(model_entry["bundle_dir"]))
    metadata = bundle["metadata"]
    feature_names = metadata["feature_contract"]["feature_names"]
    feature_defaults = metadata["feature_contract"]["feature_defaults"]
    threshold = float(metadata["test_metrics"]["threshold"])

    STATE["model"] = bundle["model"]
    STATE["metadata"] = metadata
    STATE["feature_names"] = feature_names
    STATE["feature_defaults"] = feature_defaults
    STATE["threshold"] = threshold


@app.on_event("startup")
def startup_event() -> None:
    _load_active_bundle()


@app.get("/health")
def health() -> dict[str, object]:
    md = STATE["metadata"]
    return {
        "status": "ok",
        "model_version": md["model_version"],
        "model_family": md["model_family"],
        "feature_count": len(STATE["feature_names"]),
    }


@app.post("/reload")
def reload_active_bundle() -> dict[str, str]:
    _load_active_bundle()
    md = STATE["metadata"]
    return {"status": "reloaded", "model_version": md["model_version"]}


def _vector_from_payload(payload: dict[str, float]) -> pd.DataFrame:
    feature_names = STATE["feature_names"]
    defaults = STATE["feature_defaults"]
    unknown = sorted(set(payload.keys()) - set(feature_names))
    if unknown:
        raise HTTPException(status_code=422, detail=f"Unknown features: {unknown}")

    values: list[float] = []
    for feature in feature_names:
        if feature in payload:
            values.append(float(payload[feature]))
        else:
            values.append(float(defaults[feature]))
    return pd.DataFrame([values], columns=feature_names, dtype=float)


@app.post("/predict", response_model=PredictResponse)
def predict(request: PredictRequest) -> PredictResponse:
    start = time.perf_counter()
    vec = _vector_from_payload(request.features)
    prob = float(STATE["model"].predict_proba(vec)[0, 1])
    threshold = float(STATE["threshold"])
    pred = int(prob >= threshold)
    latency_ms = (time.perf_counter() - start) * 1000.0
    return PredictResponse(
        model_version=STATE["metadata"]["model_version"],
        predicted_probability=prob,
        predicted_class=pred,
        threshold=threshold,
        latency_ms=latency_ms,
    )


@app.post("/predict-batch")
def predict_batch(request: BatchRequest) -> dict[str, object]:
    start = time.perf_counter()
    rows = []
    feature_names = STATE["feature_names"]
    for row in request.rows:
        vec = _vector_from_payload(row.features)
        rows.append(vec.iloc[0].tolist())
    matrix = pd.DataFrame(rows, columns=feature_names, dtype=float)
    probs = STATE["model"].predict_proba(matrix)[:, 1]
    threshold = float(STATE["threshold"])
    preds = (probs >= threshold).astype(int).tolist()
    latency_ms = (time.perf_counter() - start) * 1000.0

    return {
        "model_version": STATE["metadata"]["model_version"],
        "count": len(request.rows),
        "latency_ms": latency_ms,
        "predictions": [
            {"predicted_probability": float(p), "predicted_class": int(c), "threshold": threshold}
            for p, c in zip(probs.tolist(), preds)
        ],
    }

