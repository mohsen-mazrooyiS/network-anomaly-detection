# Network Anomaly Analytics — Senior Data Scientist Task

## Overview

Comprehensive data science analysis for network anomaly detection. Focus on statistical rigor, experimental design, causal inference, and business communication.

---

## Quickstart

### Prerequisites
- Python 3.10+
- Jupyter Lab/Notebook

### Setup
```bash
cd data-scientist
pip install -r requirements.txt -r requirements-dev.txt

# Start Jupyter
jupyter lab
# or
jupyter notebook
```

### Run Notebooks in Order
```bash
# All notebooks must run sequentially
jupyter nbconvert --execute --to notebook --inplace notebooks/01_eda_cleaning.ipynb
jupyter nbconvert --execute --to notebook --inplace notebooks/02_feature_engineering.ipynb
jupyter nbconvert --execute --to notebook --inplace notebooks/03_modeling.ipynb
jupyter nbconvert --execute --to notebook --inplace notebooks/04_experiment_design.ipynb
jupyter nbconvert --execute --to notebook --inplace notebooks/05_root_cause_analysis.ipynb
jupyter nbconvert --execute --to notebook --inplace notebooks/06_business_impact.ipynb
```

---

## Project Structure

```
data-scientist/
├── CANDIDATE_TASK_SPEC.md      # Full requirements
├── DATA_DICTIONARY.md          # Schema & cleaning rules
├── network_logs_dirty.csv      # Raw data (10,300 records)
├── generate_dirty_data.py      # Regeneration script
├── requirements.txt
├── requirements-dev.txt
├── data/
│   ├── cleaning.py
│   └── feature_engineering.py
├── features/
│   └── engineered_features.parquet
├── models/
│   ├── best_model.pkl
│   └── model_comparison.csv
├── notebooks/
│   ├── 01_eda_cleaning.ipynb
│   ├── 02_feature_engineering.ipynb
│   ├── 03_modeling.ipynb
│   ├── 04_experiment_design.ipynb
│   ├── 05_root_cause_analysis.ipynb
│   └── 06_business_impact.ipynb
├── reports/
│   ├── eda_summary.md
│   ├── feature_analysis.md
│   ├── model_evaluation.md
│   ├── experiment_design.md
│   ├── anomaly_profiles.md
│   ├── executive_summary.md
│   └── full_analysis_report.md
└── README.md
```

---

## Task Phases Summary

| Phase | Notebook | Focus | Key Outputs |
|-------|----------|-------|-------------|
| 1 | `01_eda_cleaning.ipynb` | Cleaning + EDA | Clean data, EDA visualizations, summary report |
| 2 | `02_feature_engineering.ipynb` | Feature eng + selection | Engineered features, importance rankings |
| 3 | `03_modeling.ipynb` | Modeling (≥3 approaches) | Trained models, comparison metrics, evaluation |
| 4 | `04_experiment_design.ipynb` | A/B test design | Experiment design doc, power analysis, simulation |
| 5 | `05_root_cause_analysis.ipynb` | RCA + causal inference | Anomaly profiles, SHAP, causal estimates |
| 6 | `06_business_impact.ipynb` | Business impact | Cost curves, ROI, executive summary |

---

## Key Expectations

### Statistical Rigor
- Proper temporal splits (no data leakage)
- Confidence intervals & p-values for claims
- Multiple comparison correction where appropriate
- Calibration assessment for probabilistic predictions

### Causal Thinking
- Distinguish correlation from causation
- Use DAGs or structural reasoning
- Address confounding in root cause analysis
- Counterfactual reasoning for experiment design

### Communication
- Executive summary: 1 page, non-technical
- Technical report: max 10 pages, reproducible
- Visualizations: publication-quality, self-explanatory
- Notebooks: clear narrative, markdown explanations

---

## Evaluation Focus

| Area | Weight | What We Look For |
|------|--------|------------------|
| EDA & Cleaning | 15% | Thoroughness, statistical soundness, cleaning rationale |
| Feature Engineering | 15% | Creativity, selection rigor, leakage prevention |
| Modeling | 20% | Diversity of approaches, proper evaluation, interpretation |
| Experiment Design | 15% | Statistical validity, practical feasibility, simulation |
| Root Cause Analysis | 15% | Causal methods, anomaly profiling, actionable insights |
| Business Impact | 10% | Cost-aware thresholds, ROI, executive communication |
| Code Quality | 10% | Modularity, reproducibility, documentation |

---

## Submission Checklist

- [ ] All 6 notebooks execute end-to-end without errors
- [ ] `reports/executive_summary.md` (1 page)
- [ ] `reports/full_analysis_report.md` (≤10 pages)
- [ ] `models/best_model.pkl` + `model_comparison.csv`
- [ ] `features/engineered_features.parquet`
- [ ] `data/cleaning.py` and `data/feature_engineering.py` modularized
- [ ] No `network_logs_dirty.csv` in repo
- [ ] Git repo shared with commit history

---

## Questions?

Focus on:
- **Statistical validity** over model complexity
- **Causal reasoning** over correlation hunting
- **Business value** over academic metrics
- **Clear communication** over technical jargon

The dataset is the same as other roles — but your lens is **analytics, experimentation, and decision support**, not pipeline engineering or MLOps.