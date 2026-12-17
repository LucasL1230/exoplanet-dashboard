"""Feature engineering and heuristic science scoring."""

from __future__ import annotations

import numpy as np
import pandas as pd

from .config import ScoringConfig
from .constants import (
    ATOMIC_MASS_UNIT_KG,
    BOLTZMANN_CONSTANT,
    EARTH_GRAVITY_MS2,
    EARTH_RADIUS_M,
    SOLAR_RADIUS_M,
)


def _clip01(values: pd.Series | np.ndarray) -> pd.Series:
    """Clamp score-like arrays to the 0-1 interval."""
    index = values.index if isinstance(values, pd.Series) else None
    return pd.Series(np.clip(values, 0.0, 1.0), index=index)


def gaussian_score(series: pd.Series, center: float, sigma: float) -> pd.Series:
    """Turn distance from a target value into a smooth 0-1 preference score."""
    return pd.Series(np.exp(-0.5 * ((series - center) / sigma) ** 2), index=series.index)


def robust_percentile_score(
    series: pd.Series,
    higher_is_better: bool,
    log_scale: bool = False,
) -> pd.Series:
    """Map a numeric column into a robust 0-1 score using the 5th and 95th percentiles."""
    working = series.astype(float).copy()
    if log_scale:
        working = np.log10(working.clip(lower=1e-12))

    valid = working.dropna()
    if valid.empty:
        return pd.Series(0.5, index=series.index, dtype=float)

    lower = np.nanpercentile(valid, 5)
    upper = np.nanpercentile(valid, 95)

    if np.isclose(lower, upper):
        scaled = pd.Series(0.5, index=series.index, dtype=float)
    else:
        scaled = (working - lower) / (upper - lower)

    scaled = scaled.clip(0.0, 1.0)
    if not higher_is_better:
        scaled = 1.0 - scaled

    fill_value = float(scaled.dropna().median()) if scaled.dropna().size else 0.5
    return scaled.fillna(fill_value)


def estimate_mass_from_radius(radius_earth: pd.Series) -> pd.Series:
    """Estimate missing rocky-planet masses from a simple radius-mass relation."""
    radius = radius_earth.astype(float)
    estimated_mass = pd.Series(np.nan, index=radius.index, dtype=float)

    small_worlds = radius <= 1.23
    sub_neptunes = radius > 1.23

    estimated_mass.loc[small_worlds] = radius.loc[small_worlds] ** 3.58
    estimated_mass.loc[sub_neptunes] = 1.48 * radius.loc[sub_neptunes] ** 1.70
    return estimated_mass


def build_scored_catalog(dataframe: pd.DataFrame, scoring: ScoringConfig) -> pd.DataFrame:
    """Create derived features and a transparent heuristic priority score."""
    scored = dataframe.copy()

    measured_mass = scored["pl_bmasse"].where(scored["pl_bmasse"] > 0)
    estimated_mass = estimate_mass_from_radius(scored["pl_rade"])
    scored["mass_for_signal_earth"] = measured_mass.fillna(estimated_mass)
    scored["mass_source"] = np.where(measured_mass.notna(), "measured", "estimated")

    scored["gravity_earth"] = scored["mass_for_signal_earth"] / scored["pl_rade"].pow(2)
    scored["gravity_ms2"] = scored["gravity_earth"] * EARTH_GRAVITY_MS2

    mean_molecular_mass = scoring.atmospheric_mean_molecular_weight_amu * ATOMIC_MASS_UNIT_KG
    scored["scale_height_m"] = (
        BOLTZMANN_CONSTANT
        * scored["pl_eqt"]
        / (mean_molecular_mass * scored["gravity_ms2"].clip(lower=0.1))
    )
    scored["scale_height_km"] = scored["scale_height_m"] / 1_000.0

    planet_radius_m = scored["pl_rade"] * EARTH_RADIUS_M
    stellar_radius_m = scored["st_rad"] * SOLAR_RADIUS_M
    scored["atmospheric_signal_ppm"] = (
        2.0
        * scored["scale_height_m"]
        * planet_radius_m
        / stellar_radius_m.pow(2).clip(lower=1.0)
        * 1_000_000.0
    )

    scored["transit_depth_ppm"] = np.where(
        scored["pl_trandep"].notna(),
        scored["pl_trandep"] * 10_000.0,
        scored["pl_ratror"].pow(2) * 1_000_000.0,
    )

    scored["hz_flag"] = (
        scored["pl_insol"].between(
            scoring.optimistic_hz_outer_insolation,
            scoring.optimistic_hz_inner_insolation,
        )
    ).astype(int)

    # Habitability components emphasize Earth-size worlds receiving a roughly
    # Earth-like energy budget. Eccentricity is treated as a soft penalty.
    scored["earth_size_score"] = gaussian_score(
        scored["pl_rade"],
        scoring.earth_radius_target,
        scoring.earth_radius_sigma,
    )
    scored["temperature_score"] = gaussian_score(
        scored["pl_eqt"],
        scoring.eqt_target_k,
        scoring.eqt_sigma_k,
    )
    scored["insolation_score"] = pd.Series(
        np.exp(
            -0.5
            * (
                np.log10(scored["pl_insol"].clip(lower=1e-6))
                / scoring.log_insolation_sigma
            )
            ** 2
        ),
        index=scored.index,
    )
    eccentricity = scored["pl_orbeccen"].fillna(0.0).clip(lower=0.0)
    scored["eccentricity_score"] = pd.Series(
        np.exp(-(eccentricity / scoring.eccentricity_penalty_scale) ** 2),
        index=scored.index,
    )
    scored["habitability_score"] = (
        0.35 * scored["earth_size_score"]
        + 0.25 * scored["temperature_score"]
        + 0.30 * scored["insolation_score"]
        + 0.10 * scored["eccentricity_score"]
    )

    # Detectability focuses on the atmosphere signal proxy, transit depth, and
    # host-star brightness because those directly affect spectroscopy quality.
    scored["atmospheric_signal_score"] = robust_percentile_score(
        scored["atmospheric_signal_ppm"],
        higher_is_better=True,
        log_scale=True,
    )
    scored["transit_depth_score"] = robust_percentile_score(
        scored["transit_depth_ppm"],
        higher_is_better=True,
        log_scale=True,
    )
    scored["brightness_score"] = robust_percentile_score(
        scored["preferred_mag"],
        higher_is_better=False,
        log_scale=False,
    )
    scored["detectability_score"] = (
        0.45 * scored["atmospheric_signal_score"]
        + 0.30 * scored["transit_depth_score"]
        + 0.25 * scored["brightness_score"]
    )

    # Observability captures whether the system is bright, close, and easy to
    # revisit often enough for repeated follow-up campaigns.
    scored["distance_score"] = robust_percentile_score(
        scored["sy_dist"],
        higher_is_better=False,
    )
    scored["period_score"] = robust_percentile_score(
        scored["pl_orbper"],
        higher_is_better=False,
        log_scale=True,
    )
    inclination_offset = (90.0 - scored["pl_orbincl"].fillna(89.0)).abs()
    scored["inclination_score"] = _clip01(1.0 - (inclination_offset / 5.0))
    scored["observability_score"] = (
        0.45 * scored["distance_score"]
        + 0.35 * scored["period_score"]
        + 0.20 * scored["inclination_score"]
    )

    weights = scoring.weights
    scored["heuristic_priority_score"] = 100.0 * (
        weights.habitability * scored["habitability_score"]
        + weights.detectability * scored["detectability_score"]
        + weights.observability * scored["observability_score"]
    )
    scored["heuristic_priority_score"] = scored["heuristic_priority_score"].round(3)

    return scored
