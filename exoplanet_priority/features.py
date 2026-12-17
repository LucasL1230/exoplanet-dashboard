"""Feature table definitions used by the machine-learning stage."""

from __future__ import annotations

import pandas as pd


MODEL_FEATURE_COLUMNS = [
    "pl_rade",
    "pl_eqt",
    "pl_insol",
    "st_teff",
    "st_mass",
    "st_rad",
    "pl_orbsmax",
    "pl_orbeccen",
    "pl_orbper",
    "pl_trandep",
    "pl_trandur",
    "pl_ratror",
    "pl_orbincl",
    "sy_dist",
    "preferred_mag",
    "mass_for_signal_earth",
    "gravity_earth",
    "atmospheric_signal_ppm",
    "transit_depth_ppm",
    "hz_flag",
]

TARGET_COLUMN = "heuristic_priority_score"


def build_modeling_frame(scored_catalog: pd.DataFrame) -> pd.DataFrame:
    """Return the feature/target table that feeds the regression model."""
    available_columns = [column for column in MODEL_FEATURE_COLUMNS if column in scored_catalog.columns]
    return scored_catalog[["pl_name", TARGET_COLUMN, *available_columns]].copy()
