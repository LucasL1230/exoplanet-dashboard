# Final Research Report

## Project Title

**An Automated Machine Learning Pipeline for Prioritizing Exoplanets for Atmospheric Biosignature Follow-up Observations**

## Abstract

This project uses the NASA Exoplanet Archive `pscomppars` table to build an automated system for ranking exoplanets that are promising targets for future atmospheric biosignature follow-up observations. The pipeline downloads the newest confirmed exoplanet data, cleans the catalog, computes a transparent science score, trains a machine-learning model, and exports updated rankings, reports, and visualizations.

## Research Question

Can a student-built automated pipeline use live NASA exoplanet data to prioritize which transiting planets are most promising for atmospheric spectroscopy follow-up?

## Data Source

- NASA Exoplanet Archive
- `pscomppars` composite parameter table
- TAP API for automated retrieval

## Methods

1. Download the latest composite exoplanet catalog from NASA.
2. Clean and standardize numeric planet and stellar parameters.
3. Build a broader machine-learning pool of small transiting planets.
4. Compute habitability, detectability, and observability features.
5. Train multiple regression models and keep the best performer.
6. Apply a stricter shortlist focused on likely rocky, temperate, and nearby worlds.
7. Export ranked outputs, figures, a dashboard, and historical records.

## Current Run Summary

- Run timestamp (UTC): 2026-12-18T17-45-01Z
- Raw catalog rows: 6429
- Training-pool rows: 428
- Strict shortlist rows: 28
- Selected model: gradient_boosting
- Test MAE: 1.954
- Test R²: 0.962

## Key Observations

- Shortlist planets inside the optimistic habitable zone proxy: 13
- Shortlist planets within 50 parsecs: 20
- Highest ranked current target: TRAPPIST-1 d

## Top Ranked Targets

| priority_rank | pl_name | follow_up_priority_score | pl_rade | pl_eqt | pl_insol | sy_dist | discoverymethod |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | TRAPPIST-1 d | 88.187 | 0.788 | 286.200 | 1.115 | 12.430 | Transit |
| 2 | TRAPPIST-1 e | 87.892 | 0.920 | 249.700 | 0.646 | 12.430 | Transit |
| 3 | TRAPPIST-1 c | 80.339 | 1.097 | 339.700 | 2.214 | 12.430 | Transit |
| 4 | TRAPPIST-1 f | 77.934 | 1.045 | 217.700 | 0.373 | 12.430 | Transit |
| 5 | Gliese 12 b | 77.746 | 0.930 | 314.600 | 1.620 | 12.210 | Transit |
| 6 | TOI-700 e | 74.058 | 0.919 | 272.900 | 1.270 | 31.126 | Transit |
| 7 | TOI-700 d | 73.317 | 1.145 | 268.800 | 0.850 | 31.126 | Transit |
| 8 | LP 890-9 c | 72.586 | 1.367 | 272 | 0.906 | 32.430 | Transit |
| 9 | K2-72 e | 71.634 | 1.290 | 286.340 | 1.200 | 66.432 | Transit |
| 10 | Kepler-1649 c | 71.497 | 1.060 | 234 | 0.750 | 92.191 | Transit |

## Change Tracking

- New top-10 entries: none
- Removed top-10 entries: none

## Supporting Materials

- A separate generated references page accompanies this report.
- A separate application packet index accompanies the current deliverable bundle.

## Limitations

- Equilibrium temperature is only a simplified climate proxy.
- Atmospheric composition is unknown for most targets.
- Observing feasibility still depends on real telescope scheduling.
- The machine-learning target is a physics-informed ranking proxy rather than a true observed biosignature outcome.

## Figures

- radius_vs_temperature.png
- habitable_zone_distribution.png
- top_priority_targets.png
- feature_importance.png

## Recent Run History

| run_timestamp_utc | raw_rows | clean_rows | training_rows | shortlist_rows | selected_model | test_mae | test_rmse | test_r2 | cv_mae_mean | cv_r2_mean |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2026-12-17T04-31-56Z | 6419 | 6374 | 427 | 28 | gradient_boosting | 2.469 | 3.536 | 0.924 | 2.271 | 0.936 |
| 2026-12-17T04-33-45Z | 6419 | 6374 | 427 | 28 | gradient_boosting | 2.469 | 3.536 | 0.924 | 2.271 | 0.936 |
| 2026-12-18T02-05-07Z | 6429 | 6384 | 428 | 28 | gradient_boosting | 1.954 | 2.723 | 0.962 | 2.139 | 0.946 |
| 2026-12-18T17-45-01Z | 6429 | 6384 | 428 | 28 | gradient_boosting | 1.954 | 2.723 | 0.962 | 2.139 | 0.946 |

## Conclusion

The project demonstrates that public NASA exoplanet data can be transformed into a student-built, reproducible decision-support system for atmospheric follow-up prioritization. Its strongest contribution is the integration of astronomy domain reasoning, explainable feature engineering, machine learning, and automated historical tracking.