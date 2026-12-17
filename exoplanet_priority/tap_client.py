"""Client code for downloading the current PSCompPars catalog from NASA."""

from __future__ import annotations

from io import StringIO

import pandas as pd
import requests

from .config import NasaConfig


def build_pscomppars_query(config: NasaConfig) -> str:
    """Construct the ADQL statement used by the synchronous TAP endpoint."""
    selected_columns = ", ".join(config.select_columns)
    return (
        f"select {selected_columns} "
        f"from {config.table_name} "
        "where pl_controv_flag = 0"
    )


def download_pscomppars_catalog(config: NasaConfig) -> pd.DataFrame:
    """Download the current catalog snapshot directly from the NASA TAP service."""
    query = build_pscomppars_query(config)
    response = requests.get(
        config.tap_sync_url,
        params={"query": query, "format": "csv"},
        timeout=config.request_timeout_seconds,
    )
    response.raise_for_status()
    return pd.read_csv(StringIO(response.text))
