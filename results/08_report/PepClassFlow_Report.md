---
title: "PepClassFlow Classification Report"
subtitle: "Automated ML Report — PepClassFlow v1.0.0"
date: "2026-04-11 21:53 IST"
geometry: "margin=2.5cm"
fontsize: "11pt"
toc: true
toc-depth: 3
colorlinks: true
header-includes:
  - \usepackage{placeins}
  - \usepackage{booktabs}
  - \usepackage{longtable}
---

\newpage

# PepClassFlow — Classification Report

| | |
|---|---|
| **Generated** | 2026-04-11 21:53 IST |
| **Best Model (RF-MDI Top-150)** | Random Forest |
| **Best Model (Boruta)** | XGBoost |

---

## 1. Pipeline Overview

PepClassFlow is a modular, end-to-end Nextflow DSL2 workflow for reproducible
bioactive peptide classification. The pipeline encompasses:

1. Sequence preprocessing (deduplication, invalid AA removal)
2. Negative dataset generation from Swiss-Prot with MMseqs2 redundancy filtering
3. Feature extraction — AAC, DPC, PCP via Pfeature
4. Dataset construction with stratified train / test / val splits
5. Autocorrelation removal — drops features with Pearson r >= 0.95
6. Parallel feature-selection branches:
   - RF-MDI Top-150
   - Boruta (all-relevant feature selection via BorutaPy)
7. SHAP-based explainability on the best-performing model
8. Automated report generation (this document)

---

## 2. Dataset Summary

### 2.1 Positive Sequence Preprocessing

| Metric | Value |
|:---|---:|
| Total Input Sequences | 8993 |
| Removed (Invalid AA) | 431 |
| Removed (Duplicates) | 1961 |
| **Clean Sequences** | **6601** |

### 2.2 Negative Dataset Generation

| Metric | Value |
|:---|---:|
| Candidates Generated | 6601 |
| After MMseqs2 Clustering | 6393 |
| Similarity Threshold | 0.4 |

### 2.3 Final Dataset Partitioning

| Split | Size |
|:---|---:|
| Training (70%) | 8950 |
| Test (20%) | 2557 |
| Validation (10%) | 1279 |
| **Total (Balanced)** | **12786** |
| Feature Dimensions (raw) | 450 |

Feature descriptors: Amino Acid Composition (AAC), Dipeptide Composition (DPC),
and Physicochemical Properties (PCP) extracted using Pfeature.

### 2.4 Autocorrelation Removal

Pairwise Pearson correlation was computed on the **training set only** (no data
leakage). Features where any inter-feature absolute correlation exceeded the
threshold were removed before any downstream selection.

| Metric | Value |
|:---|---:|
| Input Features | 450 |
| Dropped (Pearson r >= 0.95) | 5 |
| **Retained Features** | **445** |

---

## 3. Feature Selection

### 3.1 RF-MDI Top-150

Random Forest Mean Decrease in Impurity (MDI) ranked all 445 retained features. The top **150** features were selected.

### 3.2 Boruta

BorutaPy iteratively compares each feature's importance against shadow (permuted)
feature importances using a Random Forest backend across multiple iterations.

| Category | Count |
|:---|---:|
| Confirmed | 117 |
| Tentative | 0 |
| Rejected | 328 |

All confirmed features (plus tentative if confirmed < 5) were used for the
Boruta training branch.

---

## 4. Model Performance

### 4.1 RF-MDI Top-150 — All Models

| Model               |   AUC-ROC |    MCC |   Sensitivity |   Specificity |   Balanced Accuracy | CV AUC (5-fold)   |
|:--------------------|----------:|-------:|--------------:|--------------:|--------------------:|:------------------|
| Random Forest       |    0.9582 | 0.7868 |        0.878  |        0.9085 |              0.8932 | 0.9517 ± 0.0057   |
| SVM                 |    0.9496 | 0.7768 |        0.8514 |        0.9233 |              0.8874 | 0.9448 ± 0.0066   |
| XGBoost             |    0.9567 | 0.8038 |        0.8929 |        0.9108 |              0.9018 | 0.9534 ± 0.0051   |
| Logistic Regression |    0.9098 | 0.6881 |        0.8319 |        0.856  |              0.844  | 0.9082 ± 0.0066   |

> **Best Model: Random Forest**

\FloatBarrier

![ROC curves — RF-MDI Top-150 feature set](roc_topn.png){width=90%}

\FloatBarrier

![Confusion matrices — RF-MDI Top-150 feature set](cm_topn.png){width=100%}

\FloatBarrier

**Cross-Validation Summary — RF-MDI Top-150**

| Model               |   Mean AUC |   Std AUC |
|:--------------------|-----------:|----------:|
| Logistic Regression |     0.9082 |    0.0074 |
| Random Forest       |     0.9517 |    0.0064 |
| SVM                 |     0.9448 |    0.0074 |
| XGBoost             |     0.9534 |    0.0057 |

---

### 4.2 Boruta — All Models

| Model               |   AUC-ROC |    MCC |   Sensitivity |   Specificity |   Balanced Accuracy | CV AUC (5-fold)   |
|:--------------------|----------:|-------:|--------------:|--------------:|--------------------:|:------------------|
| Random Forest       |    0.9551 | 0.783  |        0.8749 |        0.9077 |              0.8913 | 0.9508 ± 0.0051   |
| SVM                 |    0.9416 | 0.7654 |        0.8491 |        0.9147 |              0.8819 | 0.9406 ± 0.0050   |
| XGBoost             |    0.9556 | 0.796  |        0.889  |        0.9069 |              0.8979 | 0.9526 ± 0.0053   |
| Logistic Regression |    0.9066 | 0.6757 |        0.8233 |        0.8521 |              0.8377 | 0.9069 ± 0.0062   |

> **Best Model: XGBoost**

\FloatBarrier

![ROC curves — Boruta-selected feature set](roc_boruta.png){width=90%}

\FloatBarrier

![Confusion matrices — Boruta-selected feature set](cm_boruta.png){width=100%}

\FloatBarrier

**Cross-Validation Summary — Boruta**

| Model               |   Mean AUC |   Std AUC |
|:--------------------|-----------:|----------:|
| Logistic Regression |     0.9069 |    0.007  |
| Random Forest       |     0.9508 |    0.0057 |
| SVM                 |     0.9406 |    0.0056 |
| XGBoost             |     0.9526 |    0.0059 |

---

### 4.3 Method Comparison — Best Model per Strategy

| Method         | Model         |   AUC-ROC |    MCC |   Sensitivity |   Specificity |   Balanced Accuracy | CV AUC (5-fold)   |
|:---------------|:--------------|----------:|-------:|--------------:|--------------:|--------------------:|:------------------|
| RF-MDI Top-150 | Random Forest |    0.9582 | 0.7868 |         0.878 |        0.9085 |              0.8932 | 0.9517 ± 0.0057   |
| Boruta         | XGBoost       |    0.9556 | 0.796  |         0.889 |        0.9069 |              0.8979 | 0.9526 ± 0.0053   |

---

## 5. Explainability Analysis (Best Model: Random Forest)

### 5.1 SHAP Summary Plot

\FloatBarrier

![SHAP summary — Random Forest](shap_summary.png){width=88%}

\FloatBarrier

### 5.2 Feature Importance Bar Chart

![Top 20 features by mean |SHAP| — Random Forest](feature_importance.png){width=88%}

\FloatBarrier

### 5.3 Top 10 Features by SHAP

| Feature   |   Mean_SHAP |
|:----------|------------:|
| PCP_NC    |   0.0577158 |
| AAC_C     |   0.0407734 |
| AAC_E     |   0.0369889 |
| PCP_Z4    |   0.0365838 |
| AAC_K     |   0.0292862 |
| PCP_PC    |   0.0254099 |
| PCP_SA_BU |   0.0222912 |
| AAC_D     |   0.0204481 |
| PCP_SA_IN |   0.0197176 |
| PCP_NT    |   0.0193927 |

---

## 6. Reproducibility

| Item | Detail |
|:---|:---|
| Workflow | Nextflow DSL2 |
| Environment | Single conda environment (`environment.yml`) |
| Redundancy Removal | MMseqs2 easy-cluster |
| Autocorrelation Cutoff | Pearson r >= 0.95 |
| Top-N Features Used | 150 |
| Random Seed | 42 (fixed across all steps) |
| Execution Log | `nextflow_report.html`, `timeline.html` |

---

## 7. Citation

If you use PepClassFlow, please cite:

> Kowsalya J, Pranavathiyani G. *PepClassFlow: A Modular Nextflow Workflow
> for Reproducible Bioactive Peptide Classification.* AI x Life 2026, SASTRA
> Deemed University, Thanjavur, India.

---

*Report auto-generated by PepClassFlow v1.0.0 on 2026-04-11 21:53 IST*
