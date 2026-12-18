# Speaker Notes And Q&A Prep

## 1. Two-Minute Version

I built an automated research pipeline that downloads live exoplanet data from the NASA Exoplanet Archive, computes habitability and observability features, trains a machine-learning model, and ranks which planets are the strongest candidates for future atmospheric follow-up observations. The project is designed as a decision-support system, not a life-detection claim.

## 2. Five-Minute Presentation Flow

1. Explain why telescope time is scarce and target prioritization matters.
2. Introduce NASA `pscomppars` as the live data source.
3. Describe the filtering layers: broader training pool, stricter shortlist.
4. Explain the heuristic score: habitability, detectability, observability.
5. Explain the machine-learning layer as a stabilizer over the broader catalog.
6. Share the current result: 28 shortlisted planets and TRAPPIST-1 d ranked first.
7. End by emphasizing automation, reproducibility, and historical tracking.

## 3. Current Talking Points

- Current top target: TRAPPIST-1 d
- Second-ranked target: TRAPPIST-1 e
- Current selected model: gradient_boosting
- Current test R²: 0.962
- Current training-pool size: 428
- Most influential model features right now: st_mass, st_rad, pl_insol, sy_dist

## 4. Questions You Should Expect

### Why did you use `pscomppars`?

Because it is NASA's composite parameter table and is much more convenient for a long-running automated project than manually merging many separate tables.

### Why do you require transiting planets?

Because transmission spectroscopy needs planets that pass in front of their host stars, so transiting systems are the most practical starting point for atmospheric follow-up.

### Why use machine learning if you already have a heuristic score?

The heuristic score provides interpretability, while the model learns nonlinear relationships across the broader catalog and helps stabilize the ranking.

### Does this project detect life?

No. It only prioritizes which planets may be stronger follow-up candidates for future atmospheric biosignature observations.

### What are the biggest limitations?

Equilibrium temperature is only a proxy, atmospheric composition is usually unknown, and real observational feasibility still depends on telescope scheduling and instrument constraints.

### How is this more than a one-time script?

It automatically updates from NASA data, stores historical runs in SQLite, exports repeatable reports and dashboards, and can run on a schedule through GitHub Actions.

## 5. Strong Closing Lines

> "I built an automated scientific decision-support system that ranks exoplanet follow-up targets using live NASA data."

> "The project shows how astronomy, machine learning, and software engineering can be combined into a reproducible student research workflow."

## 6. If Asked About Improvements

- Add uncertainty-aware scoring.
- Add observatory-specific constraints.
- Compare the shortlist against published target lists.
- Extend the dashboard into a multi-run historical explorer.

## 7. Change Notes

- New top-10 entries since the previous run: TOI-700 d, LP 890-9 c
- Removed top-10 entries since the previous run: Kepler-1649 b, TRAPPIST-1 g