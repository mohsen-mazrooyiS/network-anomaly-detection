# Model Evaluation Report

## Model Comparison (Test Set)
| model              |    pr_auc |   roc_auc |        f1 |   precision |    recall |       brier |
|:-------------------|----------:|----------:|----------:|------------:|----------:|------------:|
| IsolationForest    | 0.0471621 |  0.463647 | 0.0536398 |   0.037234  | 0.0958904 |   0.27551   |
| LocalOutlierFactor | 0.0522458 |  0.508048 | 0.0333333 |   0.0280374 | 0.0410959 | nan         |
| LogisticRegression | 0.0480197 |  0.44826  | 0.0951626 |   0.0505051 | 0.821918  |   0.287813  |
| XGBoost            | 0.0717982 |  0.556416 | 0.0991736 |   0.125     | 0.0821918 |   0.103787  |
| LightGBM           | 0.0940008 |  0.556182 | 0.0808081 |   0.153846  | 0.0547945 |   0.0585909 |
| XGBoost_optimal    | 0.0717982 |  0.556416 | 0.0576923 |   0.0967742 | 0.0410959 |   0.103787  |

## Best Model: XGBoost
    f"- **Optimal Threshold**: {optimal_threshold:.4f}
    f"- **Test PR-AUC**: {test_metrics['pr_auc']:.4f}
    f"- **Test ROC-AUC**: {test_metrics['roc_auc']:.4f}
    f"- **Test F1**: {test_metrics['f1']:.4f}
    f"- **Test Precision**: {test_metrics['precision']:.4f}
    f"- **Test Recall**: {test_metrics['recall']:.4f}

## Subgroup Performance

## Calibration
    f"- **Brier Score**: {test_metrics['brier']:.4f}

## Recommendations
1. Deploy XGBoost with threshold {optimal_threshold:.4f}
2. Monitor PR-AUC and calibration drift
3. Consider ensemble with LightGBM for robustness
