# Milestone 4 Specification: Scalable Inference and Continuous Training

## 1. Purpose

This specification defines the minimum deployment and lifecycle requirements for Milestone 4. The project must expose a trained model through a reliable inference service, demonstrate scalable performance, retrain the model with new labelled data, evaluate a challenger against the current champion, and manage deployment, promotion, and rollback safely.

## 2. Scope

The solution must provide evidence for:

- inference service architecture and implementation
- scalability and performance testing
- a reproducible continuous-training pipeline
- comparison of champion and retrained challenger models
- model versioning, deployment, promotion, and rollback
- reproducible operation and documented lifecycle decisions

## 3. Functional Requirements

### 3.1 Inference Service Architecture and Implementation

**Requirement:** Deploy the selected model through an API suitable for real-time inference.

Acceptance criteria:

- The service exposes at least health and prediction endpoints.
- A documented request and response schema defines the feature contract.
- Unknown or invalid request data is rejected with an explicit error.
- The active model is loaded from a versioned registry or equivalent persistent source.
- Predictions return the model version, probability or score, and final class where applicable.
- Batch inference is supported where required by the expected workload.
- The service can be started using documented commands.

Points: 2.0

### 3.2 Scalability and Performance

**Requirement:** Demonstrate that the inference service performs acceptably under concurrent load.

Acceptance criteria:

- The serving architecture states the process or worker strategy used.
- Load tests exercise multiple concurrency levels.
- The implementation records request count, throughput, and error rate.
- Latency evidence includes average and/or percentile values such as p50, p95, and p99.
- Results are retained as reproducible JSON, CSV, or equivalent artifacts.
- The report interprets performance changes as concurrency increases.
- Bottlenecks, limitations, and a scaling recommendation are discussed.

Points: 2.0

### 3.3 Continuous Training Pipeline

**Requirement:** Provide a repeatable pipeline that retrains a model when new labelled data becomes available.

Acceptance criteria:

- The original and new training data are loaded using documented paths or arguments.
- New data is validated against the existing feature and label contract.
- The training, development, and test datasets remain conceptually separate.
- The held-out test split is unchanged during retraining and model comparison.
- Model configuration, data sizes, parent version, and evaluation metadata are recorded.
- The pipeline produces a distinct challenger model rather than overwriting the champion.
- Failure conditions are explicit and do not silently accept malformed data.

Points: 2.0

### 3.4 Champion and Challenger Evaluation

**Requirement:** Evaluate the retrained challenger fairly against the currently active champion.

Acceptance criteria:

- Champion and challenger are evaluated on the same held-out dataset.
- The comparison uses the same feature contract and decision threshold.
- Metrics relevant to the task, including at least AUC-ROC, are reported for both models.
- The metric delta between challenger and champion is calculated.
- A documented promotion gate determines whether promotion is allowed.
- The decision distinguishes metric evidence from subjective preference.
- A machine-readable comparison report is generated.
- Rejected challengers remain unavailable to the serving API unless a later decision promotes them.

Points: 2.0

### 3.5 Deployment, Lifecycle Management, and Rollback

**Requirement:** Manage model versions and deployment changes throughout the model lifecycle.

Acceptance criteria:

- Each model version has a unique identifier and persistent bundle.
- The registry records model location, summary metrics, registration time, lineage, and active version.
- Promotion and rollback actions are recorded with a reason and timestamp.
- The API can reload the active model without requiring a code change.
- The rollback procedure returns the registry to a previously promoted version.
- The process for deploying, verifying, promoting, and rolling back a model is documented.
- The repository contains no secrets, credentials, private access tokens, or unnecessarily sensitive data.

Points: 2.0

## 4. Required Repository Evidence

The repository should include:

- an inference service with an explicit feature contract
- a script or equivalent workflow to train and register an initial champion
- a continuous-training script that creates a challenger from additional labelled data
- a champion/challenger comparison report
- a version registry and immutable or separately stored model bundles
- a load-testing script and retained performance results
- promotion and rollback commands with history
- a notebook or runbook demonstrating the end-to-end lifecycle
- documented setup, execution, and expected artifact paths

The repository implementation for this project is mapped to:

| Requirement | Evidence |
| --- | --- |
| Inference API | `sprint4/api.py` |
| Champion training | `scripts/sprint4_train_champion.py` |
| Continuous training and comparison | `scripts/sprint4_retrain_and_compare.py` |
| Load testing | `scripts/sprint4_load_test.py` |
| Model bundles | `sprint4/bundle_io.py` |
| Registry and promotion | `sprint4/registry.py` |
| Rollback | `scripts/sprint4_rollback.py` |
| End-to-end notebook | `notebook-skin-4.ipynb` |
| Runbook | `docs/sprint4_inference_continuous_training.md` |

## 5. Evaluation Expectations

The milestone report and repository evidence must be consistent. Claims about latency, throughput, model quality, or successful rollback must be supported by generated outputs rather than screenshots or logs alone.

At minimum, the submission should demonstrate:

1. successful training and registration of the initial champion;
2. successful inference requests against that active version;
3. concurrent load testing at multiple user levels;
4. successful retraining with additional labelled rows;
5. comparison of champion and challenger on the unchanged test split;
6. an explicit promotion or rejection decision;
7. a working rollback to a prior promoted version;
8. reproducible commands for every stage.

## 6. Peer-Grading Expectations

Feedback must be constructive and explain the assessment.

The reviewer should:

- verify that the API contract, active model, and prediction behavior are coherent
- assess whether load tests are meaningful, reproducible, and correctly interpreted
- check for test-set reuse or leakage during retraining and selection
- confirm that promotion is governed by an explicit evidence-based gate
- verify model lineage, registry history, reload behavior, and rollback
- identify unsupported performance claims, silent failures, overwritten artifacts, manual hidden steps, or security risks
- suggest specific operational or lifecycle improvements

## 7. Scoring Summary

| Criterion | Points |
| --- | ---: |
| Inference service architecture and implementation | 2.0 |
| Scalability and performance | 2.0 |
| Continuous training pipeline | 2.0 |
| Champion and challenger evaluation | 2.0 |
| Deployment, lifecycle management, and rollback | 2.0 |

**Total: 10.0 points**

## 8. Point Guidance

- **Full points:** The criterion is implemented, reproducible, appropriately justified, and supported by retained evidence.
- **Partial points:** The criterion is present but incomplete, weakly tested, manually driven, ambiguous, or insufficiently evidenced.
- **0 points:** The criterion is absent, fundamentally inappropriate, or cannot be verified.

An API alone does not demonstrate scalability. Running a model with new data is not a continuous-training lifecycle. A metric report alone does not establish a safe promotion process. A deployment without version history and tested rollback is incomplete.

## 9. Acceptance Summary

The specification is complete when another student can start the service, perform inference, reproduce the load test, add labelled data, train a challenger, compare it with the unchanged champion, decide whether to promote it, reload the service, and roll back to the previous model using documented commands and retained artifacts.
