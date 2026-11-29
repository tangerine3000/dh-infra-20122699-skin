# M3 Model Specification

## 1. Purpose

This specification defines the minimum model-development requirements for Milestone 3. The project must justify model selection, run systematic hyperparameter optimization, track experiments, choose a suitable compute architecture, document the selected model, and analyse model weaknesses.

## 2. Scope

The solution must provide evidence for:
- model selection and alternatives
- hyperparameter search and validation
- experiment tracking
- evidence-based conclusions
- compute architecture selection
- reproducibility
- model documentation
- error analysis

## 3. Functional Requirements

### 3.1 AI Model Selection

Requirement: Select an appropriate AI/ML model type for the task and data.

Acceptance criteria:
- The selected model type matches the task and data characteristics.
- The choice is justified with reference to expected performance and computational constraints.
- Relevant alternatives or architectures are considered where appropriate.
- A clear selection decision is reported.

Points: 1.0

### 3.2 Hyperparameter Optimization

Requirement: Perform systematic hyperparameter optimization.

Acceptance criteria:
- Hyperparameters and candidate values or search ranges are identified.
- The optimization strategy is explained, such as grid search, random search, or Bayesian optimization.
- An appropriate validation strategy is used.
- Test-set leakage is avoided.
- The number or scope of configurations is reported.
- The best configuration is selected using validation evidence.

Points: 1.5

### 3.3 MLOps and Experiment Tracking

Requirement: Use an MLOps or experiment-tracking solution to record and organize experiments.

Acceptance criteria:
- Experiments are recorded in MLflow, Weights & Biases, or an equivalent tool.
- Relevant model types, architectures, hyperparameters, metrics, artifacts, and resource data are tracked.
- Runs are named and organized sufficiently to support comparison.
- The tracked evidence supports the final analysis.

Points: 1.5

### 3.4 Analysis and Conclusions

Requirement: Draw clear conclusions supported by the experiment results.

Acceptance criteria:
- The best-performing model, architecture, and/or hyperparameters are identified.
- Selection decisions explain observed validation or test evidence.
- Trade-offs between performance, training time, inference cost, and resource use are discussed.
- Conclusions distinguish results from assumptions or implementation preferences.

Points: 1.5

### 3.5 Compute Architecture Selection

Requirement: Select and justify an appropriate compute architecture.

Acceptance criteria:
- The CPU, GPU, or distributed setup is stated.
- Model complexity, dataset size, training time, scalability, and resource cost are considered.
- The decision is appropriate for the workload.
- Resource evidence is provided where available.

Points: 1.0

### 3.6 Reproducibility

Requirement: Provide sufficient information to reproduce the main experiments.

Acceptance criteria:
- Code and data references or versions are provided.
- Model configurations and experiment instructions are included.
- Relevant random seeds are documented.
- Environment and dependency versions are recorded.
- Another student can run the main experiment and obtain comparable results.

Points: 1.0

### 3.7 Model Card or Model Documentation

Requirement: Document the selected model in a model card or equivalent artifact.

Acceptance criteria:
- Intended purpose is stated.
- Architecture and training data are described.
- Evaluation methodology and performance metrics are reported.
- Limitations and appropriate use considerations are included.

Points: 1.0

### 3.8 Error Analysis and Model Weaknesses

Requirement: Analyse mistakes made by the selected model or candidate models.

Acceptance criteria:
- Representative failures or incorrect predictions are identified.
- Patterns in errors or problematic data subsets are analysed.
- Likely reasons for weaknesses are discussed.
- Model limitations are stated.
- Possible improvements are suggested where appropriate.

Points: 1.5

## 4. Peer-Grading Expectations

Feedback must be constructive and explain the assessment.

The reviewer should:
- identify weak model-selection decisions
- assess whether hyperparameter optimization is systematic
- verify that experiments are properly tracked
- determine whether conclusions are supported by observed results
- highlight test leakage, insufficient experimentation, poor reproducibility, ambiguity, or overlooked weaknesses
- suggest specific clarification or improvement

## 5. Scoring Summary

| Criterion | Points |
| --- | ---: |
| AI model selection | 1.0 |
| Hyperparameter optimization | 1.5 |
| MLOps and experiment tracking | 1.5 |
| Analysis and conclusions | 1.5 |
| Compute architecture selection | 1.0 |
| Reproducibility | 1.0 |
| Model card / model documentation | 1.0 |
| Error analysis and model weaknesses | 1.5 |

**Total: 10.0 points**

## 6. Point Guidance

- **Full points:** The criterion is clearly addressed, sufficiently detailed, implemented, and supported by evidence.
- **Partial points:** The criterion is addressed but vague, incomplete, weakly justified, or missing implementation detail.
- **0 points:** The criterion is absent or fundamentally inappropriate.

Trying several hyperparameters is not automatically hyperparameter optimization. Logging a run is not automatically analysis. Reporting a best metric is not automatically error analysis. Sharing source code alone is not automatically reproducibility.

## 7. Acceptance Summary

The specification is complete when another student can understand why a model and architecture were selected, how hyperparameters were optimized, how experiments were tracked, what conclusions follow from the evidence, how to reproduce the main experiments, and what weaknesses remain.
