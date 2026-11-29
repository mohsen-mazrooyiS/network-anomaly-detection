# EDA Summary Report

## Dataset Overview
- **Total Records**: 10,300
- **Clean Records**: 9,437 (91.6%)
- **Quarantined Records**: 986 (8.4%)
- **Time Range**: 2024-01-01 01:15:45+00:00 to 2024-12-31 23:14:19+00:00
- **Features**: 15 columns

## Data Quality Issues Found
- **DUPLICATE_RECORD**: 288 records (2.8%)\n- **INVALID_IP**: 166 records (1.6%)\n- **INVALID_TIMESTAMP**: 134 records (1.3%)\n- **INVALID_PORT**: 125 records (1.2%)\n- **MISSING_REQUIRED_FIELD**: 123 records (1.2%)\n- **TIMESTAMP_OUT_OF_RANGE**: 100 records (1.0%)\n- **NEGATIVE_BYTES**: 50 records (0.5%)\n
## Target Distribution
- **Benign**: 8,978 (95.1%)
- **Malicious**: 459 (4.9%)
- **Class Imbalance Ratio**: 1:20

## Anomaly Types
- **brute_force**: 5 records, 5 unique sources, top ports: ['32702', '23077', '14980']\n- **data_exfil**: 2 records, 2 unique sources, top ports: ['8443', '35827']\n- **ddos**: 5 records, 5 unique sources, top ports: ['65073', '38170', '24008']\n- **port_scan**: 1 records, 1 unique sources, top ports: ['143']\n
## Key Findings
1. **Temporal Patterns**: [Add observations from hourly/daily analysis]
2. **Protocol/Port Signatures**: [Add observations]
3. **Bytes Distribution**: [Add observations]
4. **IP Behavior**: [Add observations]
5. **Statistical Significance**: [Add test results]

## Recommendations for Modeling
- Use temporal splits (not random) to avoid leakage
- Address class imbalance with appropriate techniques
- Consider IP-based features for behavioral modeling
- Port and protocol are strong categorical signals
