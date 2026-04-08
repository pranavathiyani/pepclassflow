# PepClassFlow

**A Modular Nextflow Workflow for Reproducible Bioactive Peptide Classification**

> Version 1.0.0 | Demonstrated on Antifungal Peptide (AFP) Prediction

---

## Overview

PepClassFlow is a modular, end-to-end Nextflow DSL2 workflow that automates
the complete machine learning pipeline for bioactive peptide classification —
from raw FASTA input through dataset curation, feature extraction, model
training, evaluation, and SHAP-based explainability — producing a structured
PDF report.

The workflow is **dataset-agnostic**: retargeting to antimicrobial, anticancer,
or anti-inflammatory peptides requires only input substitution.

---

## Pipeline Architecture

```
positive.fasta (user input)
        |
        |---- parallel execution ----|
        |                            |
   PREPROCESS                 FETCH_SWISSPROT
   (Step 2)                   (Step 3: Swiss-Prot)
        |                            |
        |----> GENERATE_NEGATIVE <---|
                    (Step 3)
                       |
              EXTRACT_FEATURES
                    (Step 4)
               AAC + DPC + PCP
                       |
            CONSTRUCT_DATASET
                    (Step 5)
            70% train / 20% test / 10% val
                       |
             TRAIN_EVALUATE
                    (Step 6)
         RF, SVM, XGBoost, LR + 5-fold CV
                       |
                   EXPLAIN
                    (Step 7)
              SHAP + feature importance
                       |
              GENERATE_REPORT
                    (Step 8)
           Markdown → PDF via Pandoc
```

---

## Installation

```bash
# Clone repository
git clone https://github.com/pranavathiyani/pepclassflow.git
cd pepclassflow

# Create and activate conda environment
conda env create -f environment.yml
conda activate pepclassflow

# Install Pandoc (required for PDF report)
# Ubuntu/Debian:
sudo apt-get install pandoc texlive-xetex

# Verify Nextflow
nextflow -version
```

---

## Usage

```bash
# Basic run
nextflow run main.nf --positive_fasta data/positive.fasta

# Custom parameters
nextflow run main.nf \
    --positive_fasta data/positive.fasta \
    --outdir         results \
    --cv_folds       10 \
    --report_title   "AFP Classification Report"

# Resume after interruption
nextflow run main.nf --positive_fasta data/positive.fasta -resume
```

---

## Input

Place your positive peptide FASTA file at `data/positive.fasta`:

```
>peptide_001
ACDEFGHIKLMN
>peptide_002
MNPQRSTVWYAC
```

Swiss-Prot is auto-downloaded if not found at `data/uniprot_sprot.fasta`.

---

## Output

```
results/
├── 01_preprocessing/
├── 02_swissprot/
├── 03_negative/
├── 04_features/
├── 05_dataset/
├── 06_models/
├── 07_explainability/
├── report/
│   ├── PepClassFlow_Report.md
│   └── PepClassFlow_Report.pdf   ← Final deliverable
├── pipeline_dag.png
├── nextflow_report.html
└── timeline.html
```

---

## Parameters

| Parameter | Default | Description |
|---|---|---|
| `positive_fasta` | `data/positive.fasta` | Input positive sequences |
| `swissprot_local` | `data/uniprot_sprot.fasta` | Local Swiss-Prot path |
| `similarity_threshold` | `0.40` | MMseqs2 identity cutoff |
| `test_size` | `0.20` | Test split fraction |
| `val_size` | `0.10` | Validation split fraction |
| `cv_folds` | `5` | Stratified k-fold folds |
| `random_seed` | `42` | Global random seed |
| `outdir` | `results` | Output directory |
| `report_title` | `PepClassFlow...` | PDF report title |

---

## Citation

If you use PepClassFlow in your work, please cite this repository:

```bibtex
@software{pepclassflow2026,
  title   = {PepClassFlow: A Modular Nextflow Workflow for
             Reproducible Bioactive Peptide Classification},
  author  = {Kowsalya J and Pranavathiyani G},
  year    = {2026},
  url     = {https://github.com/pranavathiyani/pepclassflow},
  version = {1.0.0}
}
```

---

## Contributors

| Name | Role |
|---|---|
| Kowsalya J | First Author — Pipeline development |
| Pranavathiyani G | Corresponding Author — Conceptualization, supervision |

See [CONTRIBUTORS.md](CONTRIBUTORS.md) for full details.

---

## License

MIT — see [LICENSE](LICENSE)
