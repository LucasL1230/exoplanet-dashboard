# Submission-Ready Research Paper

## Title

**An Automated Machine Learning Pipeline for Prioritizing Exoplanets for Atmospheric Biosignature Follow-up Observations**

## Abstract

This paper presents a student-built automated pipeline that uses the NASA Exoplanet Archive to prioritize exoplanets for atmospheric biosignature follow-up observations. The system downloads the current `pscomppars` table through the archive's TAP interface, cleans the data, constructs a broader training set of small transiting planets, computes a transparent heuristic priority score, trains multiple machine-learning regression models, and exports a strictly filtered shortlist of likely rocky, temperate, and observationally practical worlds. The final Follow-up Priority Score blends the interpretable heuristic layer with the selected machine-learning prediction. The pipeline also stores historical runs in SQLite and generates reports, visualizations, and presentation artifacts automatically.

## 1. Introduction

Atmospheric follow-up observations are expensive, and the known exoplanet population is now large enough that target prioritization matters. This project asks whether an automated, reproducible student-built system can use public NASA data to rank promising transiting planets for future atmospheric biosignature investigations.

## 2. Data

- Data source: NASA Exoplanet Archive
- Table: `pscomppars`
- Retrieval method: TAP synchronous API query
- Current run timestamp (UTC): 2026-12-18T17-45-01Z
- Current raw catalog size: 6429

## 3. Methods

### 3.1 Filtering Strategy

The pipeline uses two filter layers. A broader training pool retains small transiting planets with enough information for feature engineering and model fitting. A stricter shortlist then keeps likely rocky planets with temperate equilibrium temperatures and manageable distances.

### 3.2 Feature Engineering

The system computes features tied to habitability, atmospheric detectability, and practical observability. These include planet radius, equilibrium temperature, stellar insolation, orbital eccentricity, host-star properties, transit metrics, brightness proxies, and a simplified atmospheric transmission signal estimate.

### 3.3 Machine Learning

The heuristic science score serves as a physics-informed pseudo-label. Candidate models are trained on the broader small-planet population, evaluated by cross-validation and test-set metrics, and the best performer is retained for final ranking.

## 4. Results

- Training-pool size: 428
- Strict shortlist size: 28
- Selected model: gradient_boosting
- Test MAE: 1.954
- Test RMSE: 2.723
- Test R²: 0.962
- Habitable-zone proxy members in shortlist: 13
- Nearest shortlisted target: Gliese 12 b

### 4.1 Top Ranked Targets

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
| 11 | TRAPPIST-1 g | 71.013 | 1.129 | 197.300 | 0.252 | 12.430 | Transit |
| 12 | TOI-715 b | 70.925 | 1.550 | 234 | 0.670 | 42.405 | Transit |

### 4.2 Most Influential Model Features

| feature | importance |
| --- | --- |
| st_mass | 0.398 |
| st_rad | 0.123 |
| pl_insol | 0.114 |
| sy_dist | 0.101 |
| st_teff | 0.096 |

## 5. Discussion

The current outputs suggest that the shortlist is dominated by compact transiting systems that balance habitability-related indicators with realistic follow-up feasibility. The ranking is intended to support telescope-target triage rather than claim biosignature detection.

## 6. Change Tracking

- New top-10 entries: none
- Removed top-10 entries: none

## 7. Limitations

- Equilibrium temperature is a simplified climate proxy.
- Atmospheric compositions remain largely unconstrained.
- Telescope scheduling and observatory visibility windows are not modeled directly.
- The supervised learning target is a physics-informed proxy rather than a true observed biosignature outcome.

## 8. Future Work

- Add uncertainty propagation.
- Add observatory-specific visibility constraints.
- Compare results against published target lists.
- Explore learning-to-rank methods.

## 9. Supporting Materials

- A separate generated references page accompanies this paper.
- A separate application packet index accompanies the current deliverable bundle.

## 10. Figures

- radius_vs_temperature.png
- habitable_zone_distribution.png
- top_priority_targets.png
- feature_importance.png

## 11. Recent Run History

| run_timestamp_utc | raw_rows | clean_rows | training_rows | shortlist_rows | selected_model | test_mae | test_rmse | test_r2 | cv_mae_mean | cv_r2_mean |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2026-12-17T04-31-56Z | 6419 | 6374 | 427 | 28 | gradient_boosting | 2.469 | 3.536 | 0.924 | 2.271 | 0.936 |
| 2026-12-17T04-33-45Z | 6419 | 6374 | 427 | 28 | gradient_boosting | 2.469 | 3.536 | 0.924 | 2.271 | 0.936 |
| 2026-12-18T02-05-07Z | 6429 | 6384 | 428 | 28 | gradient_boosting | 1.954 | 2.723 | 0.962 | 2.139 | 0.946 |
| 2026-12-18T17-45-01Z | 6429 | 6384 | 428 | 28 | gradient_boosting | 1.954 | 2.723 | 0.962 | 2.139 | 0.946 |

## 12. Conclusion

The project demonstrates that a student researcher can build a technically credible, fully automated exoplanet prioritization system on top of live NASA data. Its value lies in combining domain reasoning, explainability, automation, and reproducibility in a form that can be updated over time.