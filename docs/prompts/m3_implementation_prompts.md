# M3 Implementation Prompts

Record of AI prompts used to generate the Milestone 3 model-development deliverables.

---

## Initial Planning

**Prompt 1: M3 Specification**
```
make a new spec called m3_spec.md
```
→ Generated: the Milestone 3 rubric and functional requirements

**Prompt 2: Model Selection**
```
what AI model is good for this project
```
→ Added: CNN + tabular fusion using MobileNetV2, with alternatives and justification

**Prompt 3: Notebook Planning**
```
modify notebook-skin-3 for dermalens data and to fulfill the m3_spec grading rubric
and use sharding and other logic from notebook-skin-1 and notebook-skin-2 as needed
```
→ Directed: rebuilding M3 around Dermalens train/dev/test shards and M2 feature preparation

**Prompt 4: Spec Coverage Check**
```
check notebook-skin-3 against m3_spec grading rubric
```
→ Identified: criteria coverage, evidence locations, and remaining improvements

**Prompt 5: Peer Rubric**
```
create a Milestone-3-Peer-Grading-Rubric-Dermalens
```
→ Generated: the project-specific Milestone 3 peer-grading rubric and applied score

---

## Data and Notebook Prompts

**Prompt: Dataset Sharding**
```
modify this to match the sharding in milestone-1 for skin
```
→ Replaced Titanic CSV loading with M1 Dermalens parquet shards:
- `gs://dermalens-skin/datasets/v1/sharded/train.parquet`
- `gs://dermalens-skin/datasets/v1/sharded/dev.parquet`
- `gs://dermalens-skin/datasets/v1/sharded/test.parquet`

**Prompt: Tabular Preprocessing**
```
modify this for dermalens data
```
→ Prepared:
- age
- one-hot sex
- one-hot anatomical location
- train-only median imputation
- train-fitted scaling

**Prompt: Image Schema**
```
why is this code looking for image_bytes
refactor to look for image format found in data
```
→ Updated image loading to detect the `image` column first and `image_bytes` as a fallback, supporting bytes, PIL images, NumPy arrays, paths, and Hugging Face image dictionaries.

**Prompt: Reproducibility**
```
make the modification and add comments
```
→ Added Python, NumPy, and PyTorch seeds plus deterministic CUDA/CuDNN settings.

---

## Model and Experiment Prompts

**Prompt: Hyperparameters**
```
modify this cell with appropriate values
```
→ Replaced Titanic constants with Dermalens tabular input dimensions, MobileNetV2 input shape, and documented search ranges.

**Prompt: Candidate Model Comparison**
```
update this section with results
```
→ Recorded executed results:
- Logistic Regression development AUC-ROC: 0.791045
- Tabular MLP development AUC-ROC: 0.794850
- MobileNetV2 + Tabular Fusion development AUC-ROC: 0.789034
- Selected model: Tabular MLP
- Test AUC-ROC: 0.823903
- Test recall: 0.825641
- Test precision: 0.396552
- Test F1: 0.535774

**Prompt: GPU Memory**
```
I am getting OutOfMemoryError in Google Colab
```
→ Used batched validation instead of moving the complete validation image tensor to GPU and added memory cleanup and lower batch-size guidance.

**Prompt: Training Decisions**
```
add explanation for Clarify why class weighting, early stopping, and threshold 0.5 were chosen in the model_selection file
```
→ Documented:
- class-weight rationale for malignant/benign imbalance;
- early stopping on validation loss;
- threshold 0.5 as a reproducible baseline;
- need for development-only threshold calibration.

---

## MLOps and Artifact Prompts

**Prompt: MLflow**
```
check whether the requirements include all dependencies
```
→ Added pinned `mlflow` and `torch` dependencies to `requirements.txt`.

**Prompt: Experiment Outputs**
```
persist the search and error-analysis artifacts
```
→ Generated CSV/JSON outputs in `m3_artifacts/`, including:
- Logistic Regression search results
- Tabular MLP search results
- MobileNetV2 search results
- three-way model comparison
- test error analysis
- sex and localization subgroup results
- final test metrics
- reproducibility and compute summary

---

## Model Card Prompts

**Prompt: Create Model Card**
```
save this as a model card to the docs folder
```
→ Generated `docs/model_card.md` with intended use, model details, data, evaluation, metrics, limitations, and responsible-use guidance.

**Prompt: Rename Model Card**
```
rename m3_model_card to model_card and refactor references
```
→ Standardized the repository path to `docs/model_card.md` and updated README/notebook references.

---

## Documentation and Repository Prompts

**Prompt: README Links**
```
add a link to peer grading rubric 3 here
```
→ Added the M3 peer-grading rubric link under the Milestone 3 section in `README.md`.

**Prompt: Model-Selection Reference**
```
add a link to justify to the model_selection.md
```
→ Linked the notebook model-selection section to `docs/model_selection.md`.

---

## Expected M3 Deliverables

- `notebook-skin-3.ipynb`
- `docs/model_selection.md`
- `docs/model_card.md`
- `docs/specs/m3_spec.md`
- `docs/prompts/m3_implementation_prompts.md`
- `Milestone-3-Peer-Grading-Rubric-Dermalens.md`
- `m3_artifacts/`
- Updated `requirements.txt`
- Updated `README.md`
