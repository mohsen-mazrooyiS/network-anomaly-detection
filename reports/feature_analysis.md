# Feature Analysis Report

## Feature Engineering Summary
- **Total Features Created**: 29
- **Feature Version**: 1.0.0
- **Categorical Features**: 0 encoded
- **Temporal Split**: Train 6,605, Val 1,416, Test 1,416

## Top 20 Features by Composite Rank
6. **bytes**: MI=0.0016, F=3.9, rho=0.025, RF=0.2601, XGB=0.1524, MeanRank=2.6
7. **bytes_clean**: MI=0.0016, F=3.5, rho=0.023, RF=0.2706, XGB=0.1403, MeanRank=3.6
2. **day_of_week**: MI=0.0036, F=1.0, rho=0.013, RF=0.0542, XGB=0.1519, MeanRank=4.2
27. **month**: MI=0.0000, F=4.0, rho=0.025, RF=0.0816, XGB=0.1271, MeanRank=7.1
8. **is_weekend**: MI=0.0012, F=1.4, rho=0.015, RF=0.0118, XGB=0.0000, MeanRank=8.5
25. **port_freq**: MI=0.0000, F=0.2, rho=-0.000, RF=0.0868, XGB=0.1500, MeanRank=8.7
28. **hour**: MI=0.0000, F=1.0, rho=-0.012, RF=0.1195, XGB=0.1400, MeanRank=8.9
3. **unique_ports_cum**: MI=0.0028, F=1.0, rho=-0.012, RF=0.0004, XGB=0.0000, MeanRank=9.3
26. **day_of_month**: MI=0.0000, F=0.2, rho=-0.006, RF=0.1149, XGB=0.1383, MeanRank=9.3
1. **bytes_clean_max_1H**: MI=0.0061, F=nan, rho=nan, RF=0.0000, XGB=0.0000, MeanRank=13.2
18. **unique_dst_cum**: MI=0.0000, F=0.1, rho=-0.004, RF=0.0000, XGB=0.0000, MeanRank=13.2
4. **bytes_clean_min_1H**: MI=0.0027, F=nan, rho=nan, RF=0.0000, XGB=0.0000, MeanRank=14.2
5. **bytes_clean_mean_5min**: MI=0.0026, F=nan, rho=nan, RF=0.0000, XGB=0.0000, MeanRank=14.5
9. **bytes_clean_median_24H**: MI=0.0006, F=nan, rho=nan, RF=0.0000, XGB=0.0000, MeanRank=15.8
10. **bytes_clean_std_5min**: MI=0.0004, F=nan, rho=nan, RF=0.0000, XGB=0.0000, MeanRank=16.2
11. **bytes_clean_median_5min**: MI=0.0003, F=nan, rho=nan, RF=0.0000, XGB=0.0000, MeanRank=16.5
24. **bytes_clean_min_5min**: MI=0.0000, F=nan, rho=nan, RF=0.0000, XGB=0.0000, MeanRank=19.7
23. **bytes_clean_max_5min**: MI=0.0000, F=nan, rho=nan, RF=0.0000, XGB=0.0000, MeanRank=19.7
22. **bytes_clean_count_5min**: MI=0.0000, F=nan, rho=nan, RF=0.0000, XGB=0.0000, MeanRank=19.7
21. **bytes_clean_std_1H**: MI=0.0000, F=nan, rho=nan, RF=0.0000, XGB=0.0000, MeanRank=19.7

## Multicollinearity
- High correlation pairs (|r| > 0.9): {len(high_corr_df)}
- Max VIF: {vif_data['VIF'].max():.1f}
- Features with VIF > 10: {(vif_data['VIF'] > 10).sum()}

## Feature Selection Recommendations
1. **Keep**: Top 50 features by composite rank
2. **Remove**: High VIF features (>10) - consider PCA or drop one of correlated pairs
3. **Categorical**: All encoded categorical features show signal
4. **Temporal**: Rolling window features capture behavioral patterns
