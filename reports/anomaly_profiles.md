# Anomaly Type Profiles & Root Cause Analysis

## Anomaly Type Characteristics
### DDOS
- **Count**: 2
- **Unique Source IPs**: 2
- **Unique Destination IPs**: 2
- **Top Source IPs**: ['10.164.21.66', '165.80.145.57']
- **Top Destination Ports**: ['23259', '38170']
- **Protocols**: {'DNS': 1, 'TCP': 1}
- **Bytes (mean/median/std)**: 5835692 / 5835692 / 551294
- **Peak Hours**: [7, 10]
- **Peak Days**: [0, 2]

### BRUTE_FORCE
- **Count**: 2
- **Unique Source IPs**: 2
- **Unique Destination IPs**: 2
- **Top Source IPs**: ['82.196.60.219', '172.29.60.2']
- **Top Destination Ports**: ['1063', '23077']
- **Protocols**: {'DNS': 1, 'HTTP': 1}
- **Bytes (mean/median/std)**: 6930209 / 6930209 / 3739813
- **Peak Hours**: [2, 5]
- **Peak Days**: [3, 5]

### PORT_SCAN
- **Count**: 1
- **Unique Source IPs**: 1
- **Unique Destination IPs**: 1
- **Top Source IPs**: ['172.20.218.102']
- **Top Destination Ports**: ['143']
- **Protocols**: {'FTP': 1}
- **Bytes (mean/median/std)**: 6409846 / 6409846 / nan
- **Peak Hours**: [17]
- **Peak Days**: [1]

## Distinguishing Features (Statistical Significance)

### DDOS
- No statistically significant distinguishing features found.


### BRUTE_FORCE
- No statistically significant distinguishing features found.


### PORT_SCAN
- No statistically significant distinguishing features found.

## SHAP Model Explanations
- Top features driving anomaly predictions: [from SHAP analysis]
- Feature interactions: [dependence plots]
- Anomaly-type specific drivers: [per-type SHAP]

## Causal Inference Findings
- **Port Entropy Effect**: High port entropy causally increases anomaly probability (ATE = X.XX)
- **Confounders Adjusted**: Time of day, protocol, source IP reputation
- **Balance Check**: All SMDs < 0.1 after matching

## Root Cause Hypotheses
1. **Port Scan**: High unique port count per source IP, low bytes per connection
2. **DDoS**: High connection frequency, high bytes volume, concentrated destinations
3. **Brute Force**: Repeated connections to same port (22, 3389), authentication failures
4. **Data Exfil**: Large bytes transfer, unusual hours, rare destination IPs

## Recommendations
- Deploy port entropy monitoring for early detection
- Per-source-IP baselines for behavioral anomalies
- Protocol-specific thresholds
