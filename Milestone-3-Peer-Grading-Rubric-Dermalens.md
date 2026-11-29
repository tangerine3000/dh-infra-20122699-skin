# Milestone 3 Peer-Grading Rubric

Milestone 3 evaluates model selection, hyperparameter optimization, experiment tracking, compute decisions, reproducibility, model documentation, and error analysis.

**Maximum: 10 points**

## Grading rubric

| Criterion | Points | Full-credit expectations |
|---|---:|---|
| AI model selection | 1.0 | Selects an appropriate model type for the problem and data, justifies it against task characteristics, data properties, expected performance, and compute constraints, and considers alternatives. |
| Hyperparameter optimization | 1.5 | Performs systematic optimization, reports explored hyperparameters and ranges, explains the search strategy, uses appropriate validation, and avoids test-set leakage. |
| MLOps and experiment tracking | 1.5 | Uses MLflow or an equivalent tool to organize and record model types, hyperparameters, metrics, artifacts, runtime, and resource information. |
| Analysis and conclusions | 1.5 | Uses experimental evidence to identify the best model and hyperparameters, explain trade-offs, and distinguish supported conclusions from assumptions. |
| Compute architecture selection | 1.0 | States and justifies CPU, GPU, or distributed compute using model complexity, dataset size, training time, scalability, and resource cost. |
| Reproducibility | 1.0 | Provides code, data references or versions, configurations, random seeds, dependencies, environment details, and executable instructions. |
| Model card / model documentation | 1.0 | Documents intended use, architecture, training data, evaluation methodology, metrics, limitations, and responsible use. |
| Error analysis and model weaknesses | 1.5 | Examines incorrect predictions or candidate-model weaknesses, identifies patterns or subgroup issues, explains likely causes, and suggests improvements. |

## Point guidance

- **Full points:** Clearly addressed, sufficiently detailed, implemented, and supported by evidence.
- **Partial points:** Addressed but vague, incomplete, weakly justified, or missing important implementation detail.
- **0 points:** Not addressed or fundamentally inappropriate.

## Peer-grading guidance

Provide constructive, specific feedback that explains the assessment. Focus on:

- whether model choices are informed rather than arbitrary;
- whether hyperparameter tuning is systematic rather than a set of informal trials;
- whether validation data were isolated from test selection;
- whether MLflow records support comparison and conclusions;
- whether compute decisions match the workload;
- whether another student could reproduce the experiments;
- whether the model card and error analysis identify practical limitations;
- what specific clarification or improvement would increase the grade.

Trying several hyperparameters is not automatically optimization. Logging an experiment is not automatically analysis. Reporting the best metric is not automatically error analysis. Sharing source code alone is not automatically reproducibility.

---

## Applied evaluation for the Dermalens project

Evidence was evaluated using [notebook-skin-3.ipynb](notebook-skin-3.ipynb), [docs/model_selection.md](docs/model_selection.md), [docs/model_card.md](docs/model_card.md), [docs/specs/m3_spec.md](docs/specs/m3_spec.md), and [requirements.txt](requirements.txt).

| Criterion | Points available | Points awarded | Evidence and feedback |
|---|---:|---:|---|
| AI model selection | 1.0 | 1.0 | The repository compares Logistic Regression, Tabular MLP, and MobileNetV2 + Tabular Fusion. The model-selection document and notebook justify choices using task type, dermoscopic image signal, metadata, model complexity, and compute constraints. |
| Hyperparameter optimization | 1.5 | 1.5 | The notebook performs grid searches for Logistic Regression and Tabular MLP, and an executed MobileNetV2 search. Hyperparameters, ranges, validation AUC-ROC, early stopping, and 18 MLP trials are explicit. The test split is held out until final evaluation. |
| MLOps and experiment tracking | 1.5 | 1.5 | MLflow is configured for model-family, hyperparameter, metric, device, runtime, and named-run logging. Search-result CSVs and M3 JSON artifacts support result comparison. |
| Analysis and conclusions | 1.5 | 1.5 | The results identify Tabular MLP as the highest-development-AUC candidate, report test AUC-ROC, recall, precision, F1, runtime, and confusion-matrix counts, and explain the precision/recall trade-off. |
| Compute architecture selection | 1.0 | 1.0 | CUDA/T4 GPU selection is implemented and the notebook records device and runtime. T4 and CPU trade-offs are discussed, and the MobileNetV2 runtime is reported. |
| Reproducibility | 1.0 | 0.9 | The repository records M1 GCS paths, data version, random seed, environment dependencies, hyperparameters, artifacts, and run instructions. A clean-clone execution record could be strengthened by pinned package versions and explicit exact rerun commands. |
| Model card / model documentation | 1.0 | 1.0 | [docs/model_card.md](docs/model_card.md) documents intended use, selected model, data, evaluation, test metrics, limitations, error analysis, and responsible use. |
| Error analysis and model weaknesses | 1.5 | 1.4 | The notebook analyses the test confusion matrix, false negatives/positives, sex and localization subgroups, and likely causes. It would score fully with representative failed images or lesion-level examples and confidence intervals for subgroup differences. |

**Total: 9.4 / 10**

## Scoring calculation

| Criterion | Points |
|---|---:|
| AI model selection | 1.0 |
| Hyperparameter optimization | 1.5 |
| MLOps and experiment tracking | 1.5 |
| Analysis and conclusions | 1.5 |
| Compute architecture selection | 1.0 |
| Reproducibility | 0.9 |
| Model card / model documentation | 1.0 |
| Error analysis and model weaknesses | 1.4 |
| **Total** | **9.4** |

## Constructive reviewer summary

This is a strong Milestone 3 submission. The project documents model alternatives, performs systematic grid searches, uses MLflow, compares validation and test evidence, identifies model weaknesses, and provides a model card. The strongest remaining improvements are:

- include representative false-positive and false-negative images or lesion IDs;
- report uncertainty or confidence intervals for subgroup error rates;
- document a clean-clone/end-to-end execution procedure;
- evaluate a calibrated threshold rather than relying only on 0.5;
- inspect whether the MobileNetV2 run is implementation-correct and repeat the image-fusion search with more configurations if GPU resources allow.
