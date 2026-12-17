"""Input and output helpers for datasets, models, and report artifacts."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import pandas as pd

from .config import PROJECT_ROOT, StorageConfig


def resolve_project_path(relative_path: str) -> Path:
    """Resolve a repository-relative path into an absolute path."""
    return PROJECT_ROOT / relative_path


def ensure_output_directories(storage: StorageConfig) -> dict[str, Path]:
    """Create output directories once so all later write operations succeed."""
    directories = {
        "raw": resolve_project_path(storage.raw_data_dir),
        "processed": resolve_project_path(storage.processed_data_dir),
        "models": resolve_project_path(storage.model_dir),
        "reports": resolve_project_path(storage.report_dir),
        "figures": resolve_project_path(storage.figure_dir),
        "database": resolve_project_path(storage.database_dir),
    }

    for path in directories.values():
        path.mkdir(parents=True, exist_ok=True)

    return directories


def utc_timestamp() -> str:
    """Return a stable UTC timestamp string used in metadata and archive names."""
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H-%M-%SZ")


def save_dataframe(
    dataframe: pd.DataFrame,
    output_path: Path,
    archive_dir: Path | None = None,
    archive_enabled: bool = False,
    archive_prefix: str | None = None,
) -> None:
    """Persist a CSV file and optionally create a timestamped archive copy."""
    dataframe.to_csv(output_path, index=False)

    if archive_enabled and archive_dir is not None and archive_prefix is not None:
        archive_name = f"{archive_prefix}_{utc_timestamp()}.csv"
        dataframe.to_csv(archive_dir / archive_name, index=False)


def save_json(payload: dict[str, Any], output_path: Path) -> None:
    """Write JSON using a consistent indentation style for easy diffs."""
    with output_path.open("w", encoding="utf-8") as file_handle:
        json.dump(payload, file_handle, indent=2, sort_keys=True)
