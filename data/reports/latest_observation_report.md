# Exoplanet Follow-up Prioritization Report

## Run Summary
- Run timestamp (UTC): 2026-12-18T17-45-01Z
- Raw catalog rows downloaded: 6429
- Cleaned catalog rows: 6384
- Training-pool rows: 428
- Shortlist rows: 28
- Selected model: gradient_boosting
- Test MAE: 1.954
- Test R2: 0.962

## Interpretation
The final Follow-up Priority Score combines a transparent heuristic science score with a machine-learning regression model trained on the broader transiting small-planet population.

## Top Recommended Targets
| priority_rank | pl_name | follow_up_priority_score | pl_rade | pl_eqt | pl_insol | sy_dist |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | TRAPPIST-1 d | 88.187 | 0.788 | 286.2 | 1.115 | 12.43 |
| 2 | TRAPPIST-1 e | 87.892 | 0.92 | 249.7 | 0.646 | 12.43 |
| 3 | TRAPPIST-1 c | 80.339 | 1.097 | 339.7 | 2.214 | 12.43 |
| 4 | TRAPPIST-1 f | 77.934 | 1.045 | 217.7 | 0.373 | 12.43 |
| 5 | Gliese 12 b | 77.746 | 0.93 | 314.6 | 1.62 | 12.21 |
| 6 | TOI-700 e | 74.058 | 0.919 | 272.9 | 1.27 | 31.126 |
| 7 | TOI-700 d | 73.317 | 1.145 | 268.8 | 0.85 | 31.126 |
| 8 | LP 890-9 c | 72.586 | 1.367 | 272.0 | 0.906 | 32.43 |
| 9 | K2-72 e | 71.634 | 1.29 | 286.34 | 1.2 | 66.432 |
| 10 | Kepler-1649 c | 71.497 | 1.06 | 234.0 | 0.75 | 92.191 |
| 11 | TRAPPIST-1 g | 71.013 | 1.129 | 197.3 | 0.252 | 12.43 |
| 12 | TOI-715 b | 70.925 | 1.55 | 234.0 | 0.67 | 42.405 |
| 13 | TOI-6002 b | 70.72 | 1.65 | 321.4 | 1.682 | 32.027 |
| 14 | Kepler-1649 b | 70.383 | 1.017 | 307.0 | 2.208 | 92.191 |
| 15 | TOI-1452 b | 65.857 | 1.672 | 326.0 | 1.8 | 30.521 |
| 16 | K2-72 c | 65.524 | 1.16 | 333.81 | 2.2 | 66.432 |
| 17 | LHS 1140 b | 65.23 | 1.73 | 226.0 | 0.43 | 14.986 |
| 18 | K2-3 d | 64.091 | 1.458 | 305.2 | 1.44 | 44.073 |
| 19 | Kepler-445 d | 63.431 | 1.25 | 305.0 | 4.314 | 127.201 |
| 20 | TOI-2095 c | 60.887 | 1.33 | 297.0 | 1.84 | 41.918 |
| 21 | TOI-5799 c | 60.395 | 1.76 | 337.0 | 2.42 | 27.812 |
| 22 | TOI-5713 b | 57.812 | 1.77 | 347.2 | 2.255 | 40.867 |
| 23 | Kepler-560 b | 57.59 | 1.72 | 298.0 | 2.46 | 109.308 |
| 24 | TOI-789 d | 55.573 | 1.4 | 336.0 | 3.0 | 43.407 |
| 25 | K2-133 e | 54.948 | 1.73 | 296.0 | 1.8 | 75.17 |

## Changes Since Previous Run
- New top-10 entries: none
- Removed top-10 entries: none
- Largest positive rank changes:
| pl_name | previous_rank | current_rank | rank_change | score_change |
| --- | --- | --- | --- | --- |
| TRAPPIST-1 d | 1 | 1 | 0 | 0.0 |
| TRAPPIST-1 e | 2 | 2 | 0 | 0.0 |
| TRAPPIST-1 c | 3 | 3 | 0 | 0.0 |
| TRAPPIST-1 f | 4 | 4 | 0 | 0.0 |
| Gliese 12 b | 5 | 5 | 0 | 0.0 |

## Recent Run History
| run_timestamp_utc | raw_rows | clean_rows | training_rows | shortlist_rows | selected_model | test_mae | test_rmse | test_r2 | cv_mae_mean | cv_r2_mean |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2026-12-17T04-31-56Z | 6419 | 6374 | 427 | 28 | gradient_boosting | 2.469 | 3.536 | 0.924 | 2.271 | 0.936 |
| 2026-12-17T04-33-45Z | 6419 | 6374 | 427 | 28 | gradient_boosting | 2.469 | 3.536 | 0.924 | 2.271 | 0.936 |
| 2026-12-18T02-05-07Z | 6429 | 6384 | 428 | 28 | gradient_boosting | 1.954 | 2.723 | 0.962 | 2.139 | 0.946 |
| 2026-12-18T17-45-01Z | 6429 | 6384 | 428 | 28 | gradient_boosting | 1.954 | 2.723 | 0.962 | 2.139 | 0.946 |

## Generated Figures
- radius_vs_temperature.png
- habitable_zone_distribution.png
- top_priority_targets.png
- feature_importance.png