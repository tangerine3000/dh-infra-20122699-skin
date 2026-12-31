# Sprint 4: Scalable Inference and Continuous Training

This folder documents the Sprint 4 implementation added to this repository to satisfy rubric sections 4.1–4.5.

## What is implemented

1. **Inference API** (`sprint4/api.py`)
   - FastAPI service with `/health`, `/predict`, `/predict-batch`, and `/reload`.
   - Loads the active model from the local model registry.
   - Enforces a fixed feature contract and rejects unknown features.

2. **Continuous training lifecycle**
   - Initial champion training: `scripts/sprint4_train_champion.py`
   - Retrain with new labelled data: `scripts/sprint4_retrain_and_compare.py`
   - Local model registry and promotions: `sprint4/registry.py`
   - Rollback to previous promoted version: `scripts/sprint4_rollback.py`

3. **Load testing**
   - Concurrent HTTP load test script: `scripts/sprint4_load_test.py`
   - Outputs throughput and latency metrics (`avg`, `p50`, `p95`, `p99`) plus error rate in JSON and CSV.

## Data assumptions

Default training inputs are M2 engineered split files:

- `data/processed/m2_outputs/features_train.parquet`
- `data/processed/m2_outputs/features_dev.parquet`
- `data/processed/m2_outputs/features_test.parquet`

Each split must include:

- `label`
- engineered feature columns (all non-metadata columns)
- optional metadata columns (`image_id`, `lesion_id`) are ignored by training

## End-to-end runbook

### 1) Train and deploy initial champion

```bash
python scripts/sprint4_train_champion.py --version v1
```

This creates:

- `artifacts/sprint4/models/v1/`
- `artifacts/sprint4/model_registry.json` (with `v1` promoted active)

### 2) Start inference service

```bash
uvicorn sprint4.api:app --host 0.0.0.0 --port 8000 --workers 2
```

### 3) Run load tests

```bash
python scripts/sprint4_load_test.py --base-url http://127.0.0.1:8000 --users 1,5,10,20 --duration-seconds 20
```

Results are written under:

- `artifacts/sprint4/load_tests/*.json`
- `artifacts/sprint4/load_tests/*.csv`

### 4) Retrain with new data and compare on unchanged test set

```bash
python scripts/sprint4_retrain_and_compare.py --new-data <path-to-new-labelled-parquet> --version v2 --auto-promote
```

Behavior:

- Appends new labelled rows to train split.
- Keeps the test split unchanged.
- Trains challenger model.
- Compares challenger vs current champion on the same test split.
- Applies promotion gate (`--tolerance`) and optionally promotes.
- Writes comparison report to `artifacts/sprint4/models/v2/comparison_report.json`.

### 5) Roll back if needed

```bash
python scripts/sprint4_rollback.py
```

Then call:

```bash
curl -X POST http://127.0.0.1:8000/reload
```

to force the running API process to load the currently active version.

## Rubric mapping

- **4.1 Inference service architecture and implementation**
  - FastAPI API, fixed contract, model loading, request handling.
- **4.2 Scalability and performance**
  - Worker-based serving and concurrent load-testing results with latency/throughput.
- **4.3 Continuous training pipeline**
  - Retraining from extended data with explicit scripts and gate.
- **4.4 Demonstration/evaluation of retrained model**
  - Champion/challenger comparison report on unchanged test split.
- **4.5 Deployment, lifecycle management, rollback**
  - Registry promotions, active version switching, and rollback script.

