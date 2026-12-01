# Feature Analysis Report

## Feature Engineering Summary
- **Total Features Created**: 33
- **Feature Version**: 1.0.0
- **Categorical Features**: 0 encoded
- **Temporal Split**: Train 6,605, Val 1,416, Test 1,416

## Top 20 Features by Composite Rank
9. **bytes**: MI=0.0017, F=3.9, rho=0.025, RF=0.2698, XGB=0.1518, MeanRank=3.0
10. **bytes_clean**: MI=0.0016, F=3.5, rho=0.023, RF=0.2556, XGB=0.1333, MeanRank=4.6
11. **day_of_week**: MI=0.0015, F=1.0, rho=0.013, RF=0.0506, XGB=0.1428, MeanRank=6.6
6. **port_freq**: MI=0.0024, F=0.2, rho=-0.000, RF=0.0894, XGB=0.1409, MeanRank=6.8
19. **month**: MI=0.0003, F=4.0, rho=0.025, RF=0.0822, XGB=0.1246, MeanRank=6.8
4. **src_ip_freq**: MI=0.0025, F=1.6, rho=-0.015, RF=0.0033, XGB=0.0355, MeanRank=7.8
3. **is_weekend**: MI=0.0036, F=1.4, rho=0.015, RF=0.0110, XGB=0.0000, MeanRank=8.2
31. **day_of_month**: MI=0.0000, F=0.2, rho=-0.006, RF=0.1138, XGB=0.1391, MeanRank=10.9
32. **hour**: MI=0.0000, F=1.0, rho=-0.012, RF=0.1231, XGB=0.1320, MeanRank=10.9
2. **unique_dst_cum**: MI=0.0042, F=1.1, rho=-0.013, RF=0.0001, XGB=0.0000, MeanRank=11.0
7. **conn_count_cum**: MI=0.0023, F=1.2, rho=-0.013, RF=0.0003, XGB=0.0000, MeanRank=11.6
12. **unique_ports_cum**: MI=0.0013, F=1.0, rho=-0.012, RF=0.0001, XGB=0.0000, MeanRank=13.0
17. **dst_ip_freq**: MI=0.0004, F=0.7, rho=-0.010, RF=0.0003, XGB=0.0000, MeanRank=13.6
1. **bytes_clean_min_5min**: MI=0.0050, F=nan, rho=nan, RF=0.0000, XGB=0.0000, MeanRank=15.3
21. **time_since_last_conn**: MI=0.0000, F=0.9, rho=-0.013, RF=0.0002, XGB=0.0000, MeanRank=16.5
5. **bytes_clean_count_1H**: MI=0.0025, F=nan, rho=nan, RF=0.0000, XGB=0.0000, MeanRank=16.7
8. **bytes_clean_max_24H**: MI=0.0019, F=nan, rho=nan, RF=0.0000, XGB=0.0000, MeanRank=17.7
13. **bytes_clean_max_1H**: MI=0.0012, F=nan, rho=nan, RF=0.0000, XGB=0.0000, MeanRank=19.3
14. **bytes_clean_median_24H**: MI=0.0012, F=nan, rho=nan, RF=0.0000, XGB=0.0000, MeanRank=19.7
15. **bytes_clean_median_5min**: MI=0.0006, F=nan, rho=nan, RF=0.0000, XGB=0.0000, MeanRank=20.0

## Multicollinearity
- High correlation pairs (|r| > 0.9): {len(high_corr_df)}
- Max VIF: {vif_data['VIF'].max():.1f}
- Features with VIF > 10: {(vif_data['VIF'] > 10).sum()}

## Feature Selection Recommendations
1. **Keep**: Top 50 features by composite rank
2. **Remove**: High VIF features (>10) - consider PCA or drop one of correlated pairs
3. **Categorical**: All encoded categorical features show signal
4. **Temporal**: Rolling window features capture behavioral patterns
