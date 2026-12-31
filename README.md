# Dermalens Skin Cancer Classification Pipeline

**Project:** Data Handling & Infrastructure for AI  
**Task:** Predict skin lesion malignancy from dermoscopic images and patient metadata  
**Status:** Milestone 3 (Model Development & Selection)

## Quick Links

**Repository**
- [GitHub Repository](https://github.com/tangerine3000/dh-infra-20122699-skin)

**Milestone 1**
- [View M1 Notebook](notebook-skin-1.ipynb)
- [Open M1 in Colab](https://colab.research.google.com/github/tangerine3000/dh-infra-20122699-skin/blob/main/notebook-skin-1.ipynb)

**Milestone 2**
- [View M2 Notebook](notebook-skin-2.ipynb)
- [Open M2 in Colab](https://colab.research.google.com/github/tangerine3000/dh-infra-20122699-skin/blob/main/notebook-skin-2.ipynb)

**Milestone 3**
- [View M3 Notebook](notebook-skin-3.ipynb)
- [Open M3 in Colab](https://colab.research.google.com/github/tangerine3000/dh-infra-20122699-skin/blob/main/notebook-skin-3.ipynb)
- [Milestone 3 peer-grading rubric](Milestone-3-Peer-Grading-Rubric-Dermalens.md)
- [M3 implementation prompts](docs/prompts/m3_implementation_prompts.md)
- [M3 Model Selection & Justification](docs/model_selection.md)
- [Baseline Model Architecture](docs/baseline_model.md)
- [M3 Model Card](docs/model_card.md)

**Milestone 4**
- [Sprint 4 implementation guide](docs/sprint4_inference_continuous_training.md)
- [View M4 Notebook](notebook-skin-4.ipynb)
- [Open M4 in Colab](https://colab.research.google.com/github/tangerine3000/dh-infra-20122699-skin/blob/main/notebook-skin-4.ipynb)

- [Milestone 2 peer grading rubric](Milestone-2-Peer-Grading-Rubric-Dermalens.md)
- [Project definition and requirements](#end-user-requirements)
- [Data source and provenance](docs/data_source.md)
- [Governance and licensing](docs/governance_and_licensing.md)
- [Pipeline architecture and storage design](docs/pipeline_architecture.md)
- [Reproducibility guide](docs/reproducibility.md)
- [Dataset README](Dataset_README.md)

---

## Purpose

This project builds an end-to-end machine-learning pipeline that predicts skin lesion malignancy from:
- dermoscopic lesion images;
- age, sex, and anatomical location metadata; and
- a binary target label for malignant vs. benign classification.

The workflow is designed around reproducibility, cloud storage, and transparent data governance. This project is intended to be a transparent, auditable, and reproducible research pipeline rather than a production clinical system.

## Project Overview

This repository contains a notebook-based workflow for:
- loading and validating the Dermalens dataset;
- deriving a binary target label (`label = 1` for malignant classes, `0` otherwise);
- checking for duplicates and leakage across train/dev/test partitions;
- performing exploratory data analysis and feature engineering;
- preparing reproducible feature tables for downstream modeling; and
- storing outputs in a versioned, auditable structure.


## Governance and Licensing Summary

The source data was derived from a public medical-imaging dataset and is subject to the dataset licence and terms of use. The repository documentation records the source provenance, access route, and restrictions in [docs/governance_and_licensing.md](docs/governance_and_licensing.md).

Key points:
- Source dataset: Dermalens / HAM10000-derived public skin lesion data
- Primary licence: CC-BY-NC 4.0 at source level
- Intended use: educational, academic, and research workflows
- Non-commercial use restriction: this project should not be used for commercial deployment without separate rights and legal review
- Clinical status: research-only; not validated for autonomous medical decision-making

## Architecture and Data Flow

This project implements the following end-to-end workflow, matching the actual code and storage choices in the repository:

Source → Ingest → Validate → Store → Transform → Output

```text
Source (Dermalens / HAM10000-derived data)
    ↓
Ingest
  - Download/load parquet and metadata files
  - Load config.yaml and project settings
    ↓
Validate
  - schema checks
  - required-field and type validation
  - duplicate and leakage checks
  - audit of missingness and range constraints
    ↓
Store
  - GCS object storage and versioned data prefixes
  - local/processed parquet outputs for reproducible runs
    ↓
Transform
  - EDA and feature-quality analysis
  - image preprocessing and metadata engineering
  - tabular feature encoding, scaling, and imputation
    ↓
Model (Milestone 3)
  - Hyperparameter optimization across model families
  - MLflow experiment tracking
  - Systematic model selection & evaluation
    ↓
Output
  - train/dev/test feature tables
  - metadata and EDA summary artifacts
  - trained models, metrics, and error analysis
  - model card documentation
```

For a fuller project-level design description and pipeline overview, see [docs/pipeline_architecture.md](docs/pipeline_architecture.md).

## Reproducibility and Setup

### Prerequisites

1. Python 3.10 or 3.11
2. Jupyter Notebook or JupyterLab
3. A Google Cloud project and/or local data directory with the expected M1 outputs

### Install dependencies

```bash
python -m venv .venv
source .venv/bin/activate  # macOS/Linux
.venv\Scripts\activate     # Windows
pip install -r requirements.txt
```

### Run the notebooks

**Option A: Google Colab**

1. Open the notebook in Colab with the GitHub URLs above.
2. Authenticate to Google Cloud if accessing GCS data:

```python
from google.colab import auth
auth.authenticate_user()
```

3. Run all cells from top to bottom.

**Option B: Local Jupyter**

```bash
jupyter notebook notebook-skin-2.ipynb
```

Or:

```bash
jupyter lab notebook-skin-2.ipynb
```

## Milestone 2 Outputs

After running the notebook, expected output artifacts include:
- `data/processed/m2_outputs/features_train.parquet`
- `data/processed/m2_outputs/features_dev.parquet`
- `data/processed/m2_outputs/features_test.parquet`
- `data/processed/m2_outputs/metadata.json`
- EDA visualization files such as `eda_class_distribution.png`

## Milestone 3: Model Development & Selection

Milestone 3 implements systematic model selection, hyperparameter optimization, and experimental tracking.

### Key Activities

1. **Model Selection & Comparison**
   - Candidate 1: Logistic Regression (tabular baseline)
   - Candidate 2: Tabular MLP (non-linear baseline)
   - Candidate 3: MobileNetV2 + Tabular Fusion (recommended architecture)
   - Selection justified in [docs/model_selection.md](docs/model_selection.md)

2. **Systematic Hyperparameter Optimization**
   - Logistic Regression: 12 configurations (grid search over C, solver, max_iter)
   - Tabular MLP: 18 configurations (learning rate, hidden units, dropout, batch size)
   - MobileNetV2: 6 configurations (learning rate, batch size)
   - Early stopping on validation loss to prevent overfitting
   - Total: 36+ configurations evaluated

3. **MLOps & Experiment Tracking**
   - All runs logged to MLflow with parameters and metrics
   - Validation AUC-ROC as primary selection criterion
   - Confusion matrices and subgroup error analysis
   - Reproducible with deterministic seeds (RANDOM_STATE=42)

4. **Model Evaluation**
   - Dev set (1,001 samples) for hyperparameter tuning
   - Test set (1,002 samples) for final evaluation on held-out data
   - No test leakage: test data untouched during training/tuning
   - Metrics: AUC-ROC, Recall, Precision, F1, Confusion Matrix

5. **Documentation & Reproducibility**
   - Model card generation with architecture, training data, metrics, limitations
   - Compute architecture justification (GPU/CPU selection)
   - Error analysis: misclassification patterns, subgroup performance disparities
   - All artifacts saved to `m3_artifacts/` directory

### Milestone 3 Outputs

After running `notebook-skin-3.ipynb`, expected artifacts include:

- `m3_artifacts/logreg_grid_results.csv` — All LogReg hyperparameter configurations and metrics
- `m3_artifacts/mlp_search_results.csv` — All MLP configurations and metrics
- `m3_artifacts/mobilenet_grid_results.csv` — All MobileNetV2 configurations and metrics
- `m3_artifacts/three_way_model_comparison.csv` — Best model from each family (AUC, recall, precision)
- `m3_artifacts/m3_final_results.json` — Selected model, hyperparameters, test metrics
- `m3_artifacts/model_card_m3.md` — Generated model documentation
- `m3_artifacts/test_error_analysis.csv` — Predictions and errors on test set
- `m3_artifacts/subgroup_error_by_sex.csv` — Error rates by demographic subgroup
- `m3_artifacts/subgroup_error_by_localization.csv` — Error rates by lesion location
- `m3_artifacts/mlruns/` — MLflow experiment tracking directory (all runs logged)
- `m3_artifacts/compute_reproducibility_summary.json` — Device, data paths, random seed

### Running Milestone 3

**Prerequisites:**
- Google Colab with T4 GPU runtime (recommended; CPU feasible but slower)
- Google Cloud authentication for GCS data access
- Approximately 1-2 hours total runtime (image loading + 36 model training runs)

**Steps:**

```bash
# Option A: Google Colab (recommended)
# 1. Open notebook-skin-3.ipynb in Colab
# 2. Set runtime to T4 GPU (Runtime → Change runtime type → GPU)
# 3. Authenticate: Run auth cell
# 4. Run all cells from top to bottom

# Option B: Local Jupyter (requires GPU for reasonable runtime)
jupyter notebook notebook-skin-3.ipynb
```

### Specifications Addressed

- ✅ **AI Model Selection (1.0 pts):** 3 architectures tested, justified, alternatives documented
- ✅ **Hyperparameter Optimization (1.5 pts):** 36+ configs, grid + random search, validation strategy, no test leakage
- ✅ **MLOps & Experiment Tracking (1.5 pts):** MLflow logging, runs named, organized for comparison
- ✅ **Analysis & Conclusions (1.5 pts):** Best model selected by validation evidence, trade-offs documented
- ✅ **Compute Architecture (1.0 pts):** GPU/CPU recorded, justified, resource evidence provided
- ✅ **Reproducibility (1.0 pts):** Deterministic seeds, data paths, configs archived
- ✅ **Model Card (1.0 pts):** Generated with purpose, architecture, training data, evaluation, limitations
- ✅ **Error Analysis (1.5 pts):** Confusion matrix, subgroup breakdowns, error patterns analyzed

See [docs/specs/m3_spec.md](docs/specs/m3_spec.md) for full grading rubric.

## Milestone 4: Scalable Inference and Continuous Training

Sprint 4 code is implemented as runnable scripts and a FastAPI service, based on the Lab 10/11/12 workflow:

- Notebook workflow: `notebook-skin-4.ipynb`
- API service: `sprint4/api.py`
- Champion training: `scripts/sprint4_train_champion.py`
- Retraining and challenger comparison: `scripts/sprint4_retrain_and_compare.py`
- Load testing: `scripts/sprint4_load_test.py`
- Rollback: `scripts/sprint4_rollback.py`

### Quick start

```bash
# 1) Train and promote champion model
python scripts/sprint4_train_champion.py --version v1

# 2) Start inference API (worker-based serving)
uvicorn sprint4.api:app --host 0.0.0.0 --port 8000 --workers 2

# 3) Run load tests (latency + throughput evidence)
python scripts/sprint4_load_test.py --base-url http://127.0.0.1:8000 --users 1,5,10,20 --duration-seconds 20
```

For full instructions and rubric mapping, see [docs/sprint4_inference_continuous_training.md](docs/sprint4_inference_continuous_training.md).

## Project Structure

```text
.
├── README.md
├── requirements.txt
├── config.yaml
├── notebook-skin-1.ipynb              # M1: Data acquisition & splitting
├── notebook-skin-2.ipynb              # M2: EDA & feature engineering
├── notebook-skin-3.ipynb              # M3: Model selection & hyperparameter optimization
├── notebook-skin-4.ipynb              # M4: Inference, load testing, continuous training
├── Dataset_README.md
├── docs/
│   ├── project_definition.md
│   ├── data_source.md
│   ├── governance_and_licensing.md
│   ├── pipeline_architecture.md
│   ├── reproducibility.md
│   ├── model_selection.md             # M3: Model architecture justification
│   ├── baseline_model.md              # M3: Architecture plan
│   ├── model_card.md                  # M3: model card
│   ├── sprint4_inference_continuous_training.md
│   ├── specs/
│   │   ├── m1_spec.md
│   │   ├── m2_spec.md
│   │   └── m3_spec.md                 # M3: Grading rubric
│   └── ...
├── sprint4/
│   ├── api.py
│   ├── bundle_io.py
│   ├── modeling.py
│   └── registry.py
├── scripts/
│   ├── sprint4_train_champion.py
│   ├── sprint4_retrain_and_compare.py
│   ├── sprint4_load_test.py
│   └── sprint4_rollback.py
├── m3_artifacts/                      # M3: Generated outputs (after notebook run)
│   ├── logreg_grid_results.csv
│   ├── mlp_search_results.csv
│   ├── mobilenet_grid_results.csv
│   ├── three_way_model_comparison.csv
│   ├── model_card_m3.md
│   ├── test_error_analysis.csv
│   ├── mlruns/                        # MLflow tracking
│   └── ...
├── images/
└── data/
```

