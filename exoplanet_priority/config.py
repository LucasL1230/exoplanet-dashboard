"""Configuration loading for the exoplanet prioritization project."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml


PROJECT_ROOT = Path(__file__).resolve().parent.parent


@dataclass(frozen=True)
class NasaConfig:
    tap_sync_url: str
    table_name: str
    request_timeout_seconds: int
    select_columns: list[str]


@dataclass(frozen=True)
class StorageConfig:
    raw_data_dir: str
    processed_data_dir: str
    model_dir: str
    report_dir: str
    figure_dir: str
    database_dir: str
    archive_snapshots: bool


@dataclass(frozen=True)
class FilterSpec:
    max_radius_earth: float
    min_eqt_k: float
    max_eqt_k: float
    max_distance_pc: float
    require_transit: bool


@dataclass(frozen=True)
class FiltersConfig:
    critical_columns: list[str]
    training: FilterSpec
    shortlist: FilterSpec


@dataclass(frozen=True)
class ScoreWeights:
    habitability: float
    detectability: float
    observability: float


@dataclass(frozen=True)
class ScoringConfig:
    earth_radius_target: float
    earth_radius_sigma: float
    eqt_target_k: float
    eqt_sigma_k: float
    log_insolation_sigma: float
    optimistic_hz_inner_insolation: float
    optimistic_hz_outer_insolation: float
    eccentricity_penalty_scale: float
    atmospheric_mean_molecular_weight_amu: float
    weights: ScoreWeights


@dataclass(frozen=True)
class ModelingConfig:
    random_seed: int
    test_size: float
    cv_folds: int
    top_n_report: int
    candidate_models: list[str]


@dataclass(frozen=True)
class OutputConfig:
    leaderboard_filename: str
    scored_catalog_filename: str
    shortlist_filename: str
    report_filename: str
    dashboard_filename: str
    final_report_filename: str
    poster_filename: str
    submission_paper_filename: str
    speaker_notes_filename: str
    references_filename: str
    packet_index_filename: str
    metrics_filename: str
    model_filename: str
    raw_snapshot_filename: str
    database_filename: str
    run_history_filename: str


@dataclass(frozen=True)
class ProjectConfig:
    nasa: NasaConfig
    storage: StorageConfig
    filters: FiltersConfig
    scoring: ScoringConfig
    modeling: ModelingConfig
    output: OutputConfig


def _load_yaml(config_path: Path) -> dict[str, Any]:
    with config_path.open("r", encoding="utf-8") as file_handle:
        return yaml.safe_load(file_handle)


def load_config(config_path: str | Path | None = None) -> ProjectConfig:
    """Load the YAML configuration file into strongly typed dataclasses."""
    resolved_path = (
        Path(config_path).resolve()
        if config_path is not None
        else PROJECT_ROOT / "config" / "project_config.yaml"
    )
    raw_config = _load_yaml(resolved_path)

    return ProjectConfig(
        nasa=NasaConfig(**raw_config["nasa"]),
        storage=StorageConfig(**raw_config["storage"]),
        filters=FiltersConfig(
            critical_columns=raw_config["filters"]["critical_columns"],
            training=FilterSpec(**raw_config["filters"]["training"]),
            shortlist=FilterSpec(**raw_config["filters"]["shortlist"]),
        ),
        scoring=ScoringConfig(
            weights=ScoreWeights(**raw_config["scoring"]["weights"]),
            **{
                key: value
                for key, value in raw_config["scoring"].items()
                if key != "weights"
            },
        ),
        modeling=ModelingConfig(**raw_config["modeling"]),
        output=OutputConfig(**raw_config["output"]),
    )
