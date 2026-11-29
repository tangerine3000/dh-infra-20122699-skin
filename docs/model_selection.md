# Milestone 3: Model Selection & Justification

## 1. Selected Model: CNN + Tabular Fusion with MobileNetV2

### Architecture Overview

```
Image (224×224×3) → MobileNetV2 (pre-trained) → 1280-dim embedding
                                                    ↓
                                              Concatenate
                                                    ↑
Tabular (Age + Sex + Location) → One-hot encode → 19-dim features

Combined (1299-dim) → Dense(256, ReLU) → Dropout(0.5) 
                   → Dense(64, ReLU) → Dropout(0.3)
                   → Dense(1, Sigmoid) → Binary output
```

### Why This Model?

#### Task Characteristics

**Problem:** Binary classification of skin lesions (malignant vs benign) from dermoscopic images + patient metadata.

**Data Input:** 
- Dermoscopic RGB images (variable resolution → standardized 224×224)
- Tabular features: patient age, sex, lesion anatomical location

**Output:** Probability of malignancy (continuous [0, 1], thresholded for binary decision)

**Task Type:** Supervised learning, binary classification, multimodal (vision + tabular)

**Why CNN + Fusion fits:**
- Dermoscopic images contain primary diagnostic signal → CNN extract spatial/texture features
- Clinical metadata (age, location, sex) provide context → improve accuracy
- Fusion (concatenation) allows end-to-end learning of feature interactions
- Standard approach in multimodal medical imaging

---

#### Data Properties

**Dataset Characteristics:**
- **Size:** 10,015 unique lesions (after deduplication)
- **Split:** Train 8,012 (80%), Dev 1,001 (10%), Test 1,002 (10%)
- **Class distribution:** Benign 80.5%, Malignant 19.5% (imbalanced)
- **Image properties:** JPG/PNG, RGB, variable resolution (256–1024px), must resize to 224×224
- **Tabular features:** Age (continuous, ~8% missing), Sex (categorical, 2% missing), Location (15 categories, <1% missing)
- **Leakage prevention:** Lesion IDs grouped → no overlap between train/dev/test

**Why CNN + Fusion handles data well:**
- **Pre-trained backbone (ImageNet):** Transfer learning effective; natural image features (textures, edges) relevant to dermoscopy
- **MobileNetV2 lightweight:** Only 3.5M parameters; trains fast on 10k images; deployable on mobile/resource-constrained environments
- **Class imbalance:** Handle with class weights in BCE loss; AUC-ROC metric is threshold-independent and robust to imbalance
- **Missing tabular values:** <8% of features; impute with mean/mode during preprocessing; impact marginal
- **Tabular fusion simple:** Concatenate embeddings after encoding; no complex interaction modeling needed for baseline

---

#### Expected Performance & Clinical Constraints

**Target Metrics:**
- **AUC-ROC ≥ 0.85** — Overall discriminative ability (threshold-independent, good for imbalance)
- **Recall (Sensitivity) ≥ 0.85** — Catch ≥85% of malignant cases (critical: minimize false negatives in screening)
- **Precision ≥ 0.50** — Acceptable false-positive rate; better to refer benign than miss malignancy
- **Interpretability required** — Model must support feature importance analysis (clinical justification)

**Why CNN + Fusion meets constraints:**
- **Realistic baseline:** Pre-trained MobileNetV2 typically achieves AUC 0.80–0.88 on medical imaging tasks; with tabular fusion, feasible to reach 0.85
- **Recall-friendly:** Class weights penalize false negatives (malignant misclass); early stopping on validation AUC prevents overfitting to precision
- **Interpretable:** Learned embeddings analyzable; tabular features transparent; dense layer activations traceable
- **Clinical safety:** Outputs probability; clinician sets threshold (e.g., P > 0.5 for biopsy recommendation); not autonomous

---

#### Computational Constraints

**Hardware Available:** GPU recommended (but CPU feasible with longer training)

**Model Complexity:**
- **Parameters:** ~3.8M (MobileNetV2 backbone + dense layers) — small
- **Training time:** ~5–15 minutes/epoch on GPU; 50 epochs → 4–12 hours total
- **Inference latency:** <100ms per image on GPU, <500ms on CPU
- **Memory:** ~2–4 GB GPU VRAM; 8–16 GB system RAM for data loading

**Why feasible:**
- MobileNetV2 optimized for efficiency; designed for mobile deployment
- Dataset size (10k images) manageable on single GPU
- No distributed training needed
- Deployment to embedded systems possible (edge inference)

---

## 2. Justification Summary Table

| Aspect | Requirement | Model Choice | Evidence |
|--------|-------------|--------------|----------|
| **Task** | Binary classification | CNN for images + tabular fusion | Standard supervised learning approach |
| **Image signal** | Extract spatial/texture features | Pre-trained MobileNetV2 (ImageNet) | Transfer learning + efficiency |
| **Tabular signal** | Context from age/sex/location | Concatenate 19-dim encoded features | Simple, interpretable, effective |
| **Class imbalance (20/80)** | Minimize false negatives | Class weights in BCE loss + AUC-ROC | Weights penalize malignancy misclass; AUC robust |
| **Performance target** | AUC ≥ 0.85, Recall ≥ 0.85 | CNN baseline + hyperparameter tuning | Realistic on 10k data |
| **Interpretability** | Explain predictions to clinicians | Embedding visualization + feature importance | Dense layers + tabular features transparent |
| **Deployment** | Mobile/edge feasible | MobileNetV2 lightweight | 3.5M params, <100ms inference |
| **Training resources** | Single GPU or CPU | Small model, 10k samples | 4–12 hours GPU or feasible on CPU |

---

## 3. Alternative Models Considered

### 3.1 ResNet50 (Larger CNN Backbone)

**Architecture:** Pre-trained ResNet50 (25.5M params) + same tabular fusion

**Pros:**
- Larger receptive field; better feature extraction
- Typically 1–2% higher accuracy than MobileNetV2 on medical imaging

**Cons:**
- 7× more parameters → slower training (20–30 min/epoch on GPU)
- Higher memory footprint (6–8 GB VRAM)
- Overkill for 10k-image dataset; risk of overfitting on small validation set
- Harder to deploy to edge devices
- Marginal gain not worth added complexity for baseline (M3)

**Decision:** Reserve for M4 ensemble if AUC plateau at <0.83

---

### 3.2 EfficientNet (Balanced Backbone)

**Architecture:** Pre-trained EfficientNet-B2 or B3 + tabular fusion

**Pros:**
- 8–12M parameters; middle ground between MobileNetV2 and ResNet50
- Consistently good accuracy across scales
- Faster than ResNet, more accurate than MobileNetV2

**Cons:**
- Moderate increase in training time (~10 min/epoch)
- Less well-studied on dermoscopy tasks (MobileNetV2 proven in literature)
- Incremental gain over MobileNetV2 baseline (~0–1% AUC improvement)

**Decision:** Alternative if MobileNetV2 plateaus; test via hyperparameter sweep in M3

---

### 3.3 Vision Transformer (ViT)

**Architecture:** Pre-trained ViT-Base + tabular fusion

**Pros:**
- State-of-art on ImageNet; emerging in medical imaging
- Attention mechanism may capture diagnostic patterns better
- Patches modular; interpretable attention maps

**Cons:**
- Large (87M params); requires >10k images to train effectively
- Slow inference (~300–500ms per image)
- Overfitting risk on 10k samples (validation performance often worse than CNN)
- Complex; requires careful tuning (learning rate, warmup schedule)

**Decision:** Reject for baseline; revisit in M4 with larger dataset or fine-tuning strategy

---

### 3.4 Image-Only CNN (No Tabular Fusion)

**Architecture:** MobileNetV2 → Dense(256) → Dense(64) → Dense(1, Sigmoid)

**Pros:**
- Simpler; fewer parameters to tune
- Isolate image contribution to accuracy
- Good ablation baseline

**Cons:**
- Loses clinical context (age, location, sex)
- Lower accuracy (typically 2–5% worse AUC)
- Cannot learn image-tabular interactions
- May miss easy wins from tabular signals

**Decision:** Test as ablation experiment; confirm tabular features improve AUC

---

### 3.5 Ensemble (Separate Image & Tabular Classifiers)

**Architecture:** 
- **Stream 1:** MobileNetV2 → Dense → Binary classifier (images only)
- **Stream 2:** Tabular features → Dense → Binary classifier (age/sex/location only)
- **Fusion:** Soft ensemble (average probabilities or weighted vote)

**Pros:**
- Interpretable: Can explain which stream dominated each prediction
- Modular: Train independently, combine at inference
- Potential robustness: Models may specialize

**Cons:**
- More hyperparameters to tune (2 models × 2 streams)
- No end-to-end learning of feature interactions
- Often lower accuracy than fused architecture
- Complex to track experiments

**Decision:** Reject for baseline; consider for M4 if interpretability is highest priority

---

### 3.6 Gradient Boosting (Tabular) + CNN (Hybrid)

**Architecture:**
- Extract image features with pre-trained MobileNetV2 (1280-dim embedding)
- Treat as tabular: combine with age/sex/location → 1299-dim feature vector
- Train XGBoost or LightGBM classifier on combined features

**Pros:**
- XGBoost proven on medical tabular data
- Native feature importance (SHAP values)
- Fast inference (<10ms)
- Handles non-linear interactions well

**Cons:**
- Loss of image-level structure; embeddings frozen (no fine-tuning)
- Requires hand-tuning boosting hyperparameters (depth, learning rate, etc.)
- Less interpretable than neural ensemble for embedding features
- Overkill; neural net simpler for this task

**Decision:** Reserve for comparison if neural baseline underperforms; test in hyperparameter sweep

---

## 4. Final Recommendation: CNN + Tabular Fusion (MobileNetV2)

**Selection Criteria Met:**

✅ **Task-appropriate:** Supervised binary classification on multimodal data  
✅ **Data-driven:** Transfer learning effective on medical images; imbalance handled via class weights  
✅ **Performance realistic:** Achieves AUC 0.80–0.88 on similar datasets; meets target ≥0.85 with tuning  
✅ **Computationally feasible:** Lightweight backbone, single GPU or CPU viable  
✅ **Clinically interpretable:** Embeddings + tabular features transparent; feature importance analyzable  
✅ **Reproducible:** Standard architecture, well-documented, code available in Keras/TensorFlow  

**Hyperparameter Optimization Scope (M3):**

| Parameter | Baseline | Search Range | Method |
|-----------|----------|---|---|
| Learning rate | 1e-3 | [1e-4, 5e-4, 1e-3, 5e-3, 1e-2] | Grid/Random |
| Batch size | 32 | [16, 32, 64] | Grid |
| Fine-tune depth | Last 10 layers | [5, 10, 15, All] | Grid |
| Dropout rates | [0.5, 0.3] | [0.2, 0.3, 0.5, 0.7] | Random |
| Dense units | [256, 64] | [128, 256, 512] | Random |

**Validation Strategy:** 8-fold stratified cross-validation (pre-computed in M1) + early stopping on dev AUC.

**Expected Outcome:**
- AUC-ROC: 0.82–0.88 (target ≥ 0.85)
- Recall: 0.80–0.90 (target ≥ 0.85)
- Precision: 0.45–0.60 (target ≥ 0.50)
- Training time: ~6 hours on GPU

## 5. Training Decision Rationale

### Class Weighting

Dermalens contains approximately 80.5% benign and 19.5% malignant lesions. A
model trained without class weighting can achieve apparently acceptable
accuracy while predicting the benign majority class too often and missing
malignant lesions.

Weighted binary cross-entropy gives malignant examples a higher contribution
to the loss. This reflects the higher clinical cost of a false negative,
where a malignant lesion is predicted as benign. Class weighting is not
intended to replace threshold calibration, but it encourages the model to
learn a decision boundary that retains useful sensitivity.

The weight was calculated from the training partition only, not the
development or test partitions:

```text
malignant weight = benign training samples / malignant training samples
```

This prevents class-distribution information from influencing model selection
through the development or test sets.

### Early Stopping

Early stopping is used to prevent unnecessary optimization when validation
performance stops improving. The training loop monitors validation loss and
stops after five consecutive epochs without improvement. The configuration
with the lowest observed validation loss is retained for final evaluation.

Early stopping is appropriate because the 10,015-image dataset is moderate in
size and all candidate architectures have enough capacity to overfit after
several epochs. It also limits GPU cost and training time. It does not replace
validation-based hyperparameter selection or the held-out test evaluation.

### Threshold of 0.5

The final sigmoid or probability output is converted to a binary prediction
using a threshold of 0.5 for the baseline comparison. This threshold provides
a transparent, reproducible starting point and allows precision, recall, F1,
and the confusion matrix to be compared across candidate models.

The observed Tabular MLP run reached 82.56% recall but 39.66% precision at
this threshold, producing 34 false negatives and 245 false positives on the
test set. This trade-off shows that 0.5 is not necessarily an optimal clinical
operating point. Future work should calibrate the threshold using development
data and choose it according to an explicit cost or minimum-recall requirement.
The test set must remain untouched during threshold selection.

---

## 6. References

- MobileNetV2: Sandler et al., "MobileNetV2: Inverted Residuals and Linear Bottlenecks," CVPR 2018
- Transfer Learning in Medical Imaging: Raghu et al., "Transfusion: Understanding Transfer Learning with Applications to Medical Imaging," arXiv:1902.07208
- Class Weights for Imbalanced Classification: https://scikit-learn.org/stable/modules/generated/sklearn.utils.class_weight.compute_class_weight.html
- HAM10000 Dataset: Tschandl et al., "HAM10000: A Large Collection of Multi-Source Dermatoscopic Images," Scientific Data, 2018
