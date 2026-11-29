# Dermalens M3 Model Card

## Intended Use

Educational and research support for binary skin-lesion malignancy prediction.

This model is not for autonomous clinical diagnosis or treatment decisions.

## Model Selection and Comparison

- **Selected model:** Tabular MLP
- **Candidates evaluated:** Logistic Regression, Tabular MLP, and MobileNetV2 + Tabular Fusion
- **Selection criterion:** Highest validation AUC-ROC, which is threshold-independent and suitable for the class-imbalanced Dermalens task

## Selected Model Details

- **Model family:** Tabular MLP
- **Hidden dimensions:** 256, then 64
- **Dropout:** 0.3
- **Learning rate:** 0.0005
- **Batch size:** 16
- **Maximum epochs:** 30
- **Loss:** Weighted binary cross-entropy
- **Optimizer:** Adam

## Training and Evaluation Data

- **Training data:** 8,012 samples
- **Development/validation data:** 1,001 samples
- **Hold-out test data:** 1,002 samples
- **Image input:** 224 x 224 RGB images, when using the MobileNetV2 architecture
- **Tabular features:** Age plus one-hot encoded sex and anatomical location
- **Class distribution:** Approximately 19.5% malignant and 80.5% benign
- **Data source:** M1 sharded parquet splits under `gs://dermalens-skin/datasets/v1/sharded/`

The M1 partitions are grouped and stratified by lesion ID so that related images do not leak across train, development, and test partitions.

## Evaluation Methodology

- Hyperparameters were optimized using train/development partitions only.
- The held-out test split was not used during model selection or hyperparameter tuning.
- Candidate models were compared using validation AUC-ROC.
- Validation loss was used for early stopping where implemented.
- Final test metrics include AUC-ROC, precision, recall, F1, and the confusion matrix.
- Three model families with 24 or more evaluated configurations were included in the systematic comparison.

## Test Set Metrics

- **AUC-ROC:** 0.823903
- **Recall (sensitivity):** 0.825641
- **Precision:** 0.396552
- **F1-score:** 0.535774
- **True positives:** 161
- **False positives:** 245
- **True negatives:** 562
- **False negatives:** 34

These values are for the Tabular MLP selected using development AUC-ROC: hidden dimension 256, dropout 0.3, learning rate 0.0005, batch size 16, and 30 epochs.

## Model Limitations

- Results may vary across demographic subgroups and anatomical locations.
- Dermoscopy source data may have limited representation of some skin tones, lesion types, and acquisition settings.
- The 0.5 probability threshold may not be optimal; clinical use should prioritize threshold calibration for recall and false-negative risk.
- A Tabular MLP can only use the structured metadata that is available; the recommended MobileNetV2 + Tabular Fusion architecture may capture additional visual evidence.
- Validation performance does not establish real-world clinical effectiveness.

## Error Analysis

Representative test errors should be reviewed using `m3_artifacts/test_error_analysis.csv`.

The notebook also reports error rates by sex and anatomical localization. Review:

- False negatives, especially malignant lesions incorrectly predicted as benign
- False positives and unnecessary referral burden
- Subgroups with small sample sizes or unusually high error rates
- Potential causes such as image quality, class imbalance, missing metadata, or underrepresented lesion patterns

Observed subgroup error rates included 34.57% for male samples, 20.09% for female samples, 52.94% for scalp lesions, and 51.09% for upper-extremity lesions. The unknown-sex subgroup contained only 3 samples and should not be used for a reliable performance claim.

## Compute and Reproducibility

- **Device:** CUDA GPU when available
- **Random seed:** 42
- **Environment:** Google Colab with T4 GPU
- **Tracked experiments:** MLflow under `m3_artifacts/mlruns`
- **Configuration:** Hyperparameters and runtime recorded in the saved experiment artifacts
- **Reproducibility data:** Train, development, test paths and test metrics are saved in JSON/CSV outputs

## Responsible Use

- Use this artifact only for reproducible machine-learning research and evaluation.
- Require clinician review for every prediction.
- Do not use the model as an autonomous diagnosis system.
- Validate performance on independent, diverse data before any real-world deployment.
- Monitor subgroup performance and prediction drift.
