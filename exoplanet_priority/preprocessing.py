"""Catalog cleaning and candidate filtering logic."""

from __future__ import annotations

import pandas as pd

from .config import FilterSpec


def clean_raw_catalog(raw_catalog: pd.DataFrame) -> pd.DataFrame:
    """Standardize the raw NASA download into a cleaner working table."""
    cleaned = raw_catalog.copy()

    # The archive may include duplicated planet names in edge cases if the table
    # changes format. Keeping one row per planet simplifies downstream ranking.
    cleaned = cleaned.drop_duplicates(subset=["pl_name"]).reset_index(drop=True)

    # Force important numeric fields to numeric types so later comparisons do not
    # silently fail when the TAP service returns unexpected strings.
    numeric_columns = [
        "pl_rade",
        "pl_bmasse",
        "pl_eqt",
        "pl_insol",
        "st_teff",
        "st_mass",
        "st_rad",
        "st_lum",
        "pl_orbsmax",
        "pl_orbeccen",
        "tran_flag",
        "pl_orbper",
        "pl_trandep",
        "pl_trandur",
        "pl_ratror",
        "pl_orbincl",
        "sy_dist",
        "sy_jmag",
        "sy_kmag",
        "sy_vmag",
        "sy_gaiamag",
    ]
    for column in numeric_columns:
        if column in cleaned.columns:
            cleaned[column] = pd.to_numeric(cleaned[column], errors="coerce")

    # Remove rows with physically impossible values that would break the scoring
    # model, such as negative radii or non-positive stellar radii.
    positivity_columns = ["pl_rade", "pl_eqt", "pl_insol", "st_mass", "st_rad", "pl_orbsmax", "sy_dist"]
    for column in positivity_columns:
        cleaned = cleaned[cleaned[column].isna() | (cleaned[column] > 0)]

    return cleaned.reset_index(drop=True)


def apply_candidate_filters(
    dataframe: pd.DataFrame,
    filter_spec: FilterSpec,
    critical_columns: list[str],
) -> pd.DataFrame:
    """Apply the science-driven filtering rules for either training or shortlist data."""
    filtered = dataframe.copy()

    # Critical columns represent the minimum information needed to compute the
    # core habitability and observability metrics requested in the project brief.
    filtered = filtered.dropna(subset=critical_columns)

    filtered = filtered[filtered["pl_rade"] <= filter_spec.max_radius_earth]
    filtered = filtered[filtered["pl_eqt"].between(filter_spec.min_eqt_k, filter_spec.max_eqt_k)]
    filtered = filtered[filtered["sy_dist"] <= filter_spec.max_distance_pc]

    if filter_spec.require_transit:
        filtered = filtered[filtered["tran_flag"] == 1]

    # Requiring either a published transit depth or radius ratio ensures we have
    # enough information to estimate how detectable the atmosphere could be.
    has_transit_signal = (
        filtered["pl_trandep"].fillna(0).gt(0)
        | filtered["pl_ratror"].fillna(0).gt(0)
    )
    filtered = filtered[has_transit_signal]

    return filtered.reset_index(drop=True)


def choose_preferred_magnitude(dataframe: pd.DataFrame) -> pd.DataFrame:
    """Collapse several brightness columns into one preferred magnitude value."""
    enriched = dataframe.copy()
    magnitude_candidates = ["sy_jmag", "sy_kmag", "sy_gaiamag", "sy_vmag"]
    magnitude_frame = enriched[magnitude_candidates]

    # J-band is preferred for infrared follow-up, but we step down to other
    # bands if the archive does not provide a J magnitude for a given host star.
    enriched["preferred_mag"] = magnitude_frame.bfill(axis=1).iloc[:, 0]
    enriched["preferred_mag_band"] = magnitude_frame.notna().idxmax(axis=1)
    enriched.loc[magnitude_frame.isna().all(axis=1), "preferred_mag_band"] = pd.NA

    return enriched
