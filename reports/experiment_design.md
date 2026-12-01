# Experiment Design Document

## Hypothesis
- **H₀**: XGBoost model does not improve detection rate vs rule-based system
- **H₁**: XGBoost model improves detection rate by ≥5% relative

## Primary Metric
- **Detection Rate (Recall)** at fixed FPR
- Baseline: 60%
- Target: 63%
- MDE: 5% relative (3.0% absolute)

## Randomization Unit
- **Source IP** - traffic from same IP gets consistent treatment
- Avoids interference, matches operational reality
- Available units: 1,416 unique IPs

## Sample Size
- Effect size (Cohen\'s h): 0.062
- Alpha: 0.05 (two-sided)
- Power: 80%
- Required per group: 4,129 events
- Total: 8,258 events
- Estimated duration: 164 days

## Secondary Metrics
1. False Positive Rate
2. Alert Volume (alerts/day)
3. Mean Time to Detection
4. Precision at K (top 1% alerts)

## Guardrail Metrics
| Metric | Threshold | Action |
|--------|-----------|--------|
| Inference Latency (p99) | > 50ms | Pause rollout |
| Alert Volume Increase | > 50% | Investigate |
| User Complaints | > 5/day | Pause rollout |
| Model Calibration (ECE) | > 0.1 | Retrain |
| Data Drift (PSI) | > 0.2 | Retrain |

## Sequential Testing
- O'Brien-Fleming alpha spending
- Interim analyses at 33%, 66%, 100%
- Futility boundary: conditional power < 20%

## Simulation Results
    f"- Simulated power (lift > 5%): 83.7%
    f"- Mean recall lift: 26.7%
    f"- Mean FPR increase: 0.0099

## Implementation Plan
1. Randomize source IPs 50/50 to control/treatment
2. Deploy XGBoost model to treatment group
3. Run for minimum 164 days
4. Monitor guardrails daily
5. Analyze at interim points (33%, 66%)
6. Final analysis at 164 days
7. Decision: Roll out, iterate, or abandon
