"""Persistence helpers for historical tracking and SQLite storage."""

from __future__ import annotations

import sqlite3
from pathlib import Path

import pandas as pd


def load_previous_leaderboard(leaderboard_path: Path) -> pd.DataFrame:
    """Load the leaderboard from the previous run if it already exists on disk."""
    if not leaderboard_path.exists():
        return pd.DataFrame()

    return pd.read_csv(leaderboard_path)


def save_dataframe_to_sqlite(
    dataframe: pd.DataFrame,
    database_path: Path,
    table_name: str,
    if_exists: str = "replace",
) -> None:
    """Save a dataframe into SQLite so historical queries remain easy to reproduce."""
    with sqlite3.connect(database_path) as connection:
        dataframe.to_sql(table_name, connection, if_exists=if_exists, index=False)


def append_snapshot_to_sqlite(
    dataframe: pd.DataFrame,
    database_path: Path,
    table_name: str,
    run_timestamp_utc: str,
) -> None:
    """Append a run-stamped snapshot table for longitudinal analysis."""
    snapshot = dataframe.copy()
    if "run_timestamp_utc" in snapshot.columns:
        snapshot["run_timestamp_utc"] = run_timestamp_utc
    else:
        snapshot.insert(0, "run_timestamp_utc", run_timestamp_utc)
    save_dataframe_to_sqlite(snapshot, database_path, table_name, if_exists="append")


def append_run_history(summary: dict, history_csv_path: Path) -> pd.DataFrame:
    """Append the current run summary to the persistent history CSV."""
    history = build_run_history(summary, history_csv_path)
    history.to_csv(history_csv_path, index=False)
    return history


def build_run_history(summary: dict, history_csv_path: Path) -> pd.DataFrame:
    """Return the run-history table that would exist after adding this summary."""
    current_row = pd.DataFrame([summary])

    if history_csv_path.exists():
        history = pd.read_csv(history_csv_path)
        history = pd.concat([history, current_row], ignore_index=True)
        history = history.drop_duplicates(subset=["run_timestamp_utc"], keep="last")
    else:
        history = current_row

    history = history.sort_values("run_timestamp_utc").reset_index(drop=True)
    return history


def summarize_leaderboard_changes(
    previous_leaderboard: pd.DataFrame,
    current_leaderboard: pd.DataFrame,
    top_n: int = 10,
) -> dict:
    """Compare the new leaderboard against the previous run for reporting."""
    if previous_leaderboard.empty:
        return {
            "has_previous_run": False,
            "new_entries": [],
            "removed_entries": [],
            "largest_rank_gains": [],
        }

    previous_top = previous_leaderboard.head(top_n).copy()
    current_top = current_leaderboard.head(top_n).copy()

    previous_top["priority_rank"] = previous_top["priority_rank"].astype(int)
    current_top["priority_rank"] = current_top["priority_rank"].astype(int)

    previous_names = set(previous_top["pl_name"])
    current_names = set(current_top["pl_name"])

    new_entries = [name for name in current_top["pl_name"] if name not in previous_names]
    removed_entries = [name for name in previous_top["pl_name"] if name not in current_names]

    merged = current_top.merge(
        previous_top[["pl_name", "priority_rank", "follow_up_priority_score"]],
        on="pl_name",
        how="inner",
        suffixes=("_current", "_previous"),
    )

    if merged.empty:
        largest_rank_gains: list[dict] = []
    else:
        merged["rank_change"] = (
            merged["priority_rank_previous"] - merged["priority_rank_current"]
        )
        merged["score_change"] = (
            merged["follow_up_priority_score_current"]
            - merged["follow_up_priority_score_previous"]
        ).round(3)
        largest_rank_gains = (
            merged.sort_values(["rank_change", "score_change"], ascending=[False, False])
            .head(5)[
                [
                    "pl_name",
                    "priority_rank_previous",
                    "priority_rank_current",
                    "rank_change",
                    "score_change",
                ]
            ]
            .to_dict(orient="records")
        )

    return {
        "has_previous_run": True,
        "new_entries": new_entries,
        "removed_entries": removed_entries,
        "largest_rank_gains": largest_rank_gains,
    }
