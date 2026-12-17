"""Report generation and plotting for the exoplanet prioritization pipeline."""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd


def _markdown_table(dataframe: pd.DataFrame) -> str:
    """Convert a small dataframe into a plain Markdown table without extra dependencies."""
    columns = list(dataframe.columns)
    header = "| " + " | ".join(columns) + " |"
    divider = "| " + " | ".join(["---"] * len(columns)) + " |"
    rows = [
        "| " + " | ".join(str(value) for value in row) + " |"
        for row in dataframe.itertuples(index=False, name=None)
    ]
    return "\n".join([header, divider, *rows])


def create_visualizations(
    scored_catalog: pd.DataFrame,
    shortlist: pd.DataFrame,
    feature_importance: pd.DataFrame,
    figure_dir: Path,
) -> list[str]:
    """Generate the core charts requested in the project brief."""
    generated_files: list[str] = []

    plt.style.use("seaborn-v0_8-whitegrid")

    radius_temperature_path = figure_dir / "radius_vs_temperature.png"
    fig, axis = plt.subplots(figsize=(10, 6))
    scatter = axis.scatter(
        scored_catalog["pl_eqt"],
        scored_catalog["pl_rade"],
        c=scored_catalog["heuristic_priority_score"],
        cmap="viridis",
        alpha=0.7,
        edgecolors="none",
    )
    axis.set_title("Planet Radius vs. Equilibrium Temperature")
    axis.set_xlabel("Equilibrium Temperature (K)")
    axis.set_ylabel("Planet Radius (Earth radii)")
    colorbar = fig.colorbar(scatter, ax=axis)
    colorbar.set_label("Heuristic Priority Score")
    for _, row in shortlist.nlargest(10, "follow_up_priority_score").iterrows():
        axis.annotate(row["pl_name"], (row["pl_eqt"], row["pl_rade"]), fontsize=8)
    fig.tight_layout()
    fig.savefig(radius_temperature_path, dpi=200)
    plt.close(fig)
    generated_files.append(radius_temperature_path.name)

    hz_distribution_path = figure_dir / "habitable_zone_distribution.png"
    fig, axis = plt.subplots(figsize=(10, 6))
    axis.hist(scored_catalog["pl_insol"], bins=30, color="#4C78A8", alpha=0.85)
    axis.axvline(0.32, color="#F58518", linestyle="--", label="Outer HZ bound")
    axis.axvline(1.75, color="#E45756", linestyle="--", label="Inner HZ bound")
    axis.set_title("Incident Insolation Distribution")
    axis.set_xlabel("Insolation (Earth flux)")
    axis.set_ylabel("Number of Planets")
    axis.legend()
    fig.tight_layout()
    fig.savefig(hz_distribution_path, dpi=200)
    plt.close(fig)
    generated_files.append(hz_distribution_path.name)

    leaderboard_path = figure_dir / "top_priority_targets.png"
    top_targets = shortlist.nlargest(10, "follow_up_priority_score").sort_values("follow_up_priority_score")
    fig, axis = plt.subplots(figsize=(10, 6))
    axis.barh(top_targets["pl_name"], top_targets["follow_up_priority_score"], color="#54A24B")
    axis.set_title("Top Follow-up Targets")
    axis.set_xlabel("Follow-up Priority Score")
    fig.tight_layout()
    fig.savefig(leaderboard_path, dpi=200)
    plt.close(fig)
    generated_files.append(leaderboard_path.name)

    if not feature_importance["importance"].isna().all():
        importance_path = figure_dir / "feature_importance.png"
        fig, axis = plt.subplots(figsize=(10, 6))
        top_importance = feature_importance.head(12).sort_values("importance")
        axis.barh(top_importance["feature"], top_importance["importance"], color="#B279A2")
        axis.set_title("Model Feature Importance")
        axis.set_xlabel("Importance")
        fig.tight_layout()
        fig.savefig(importance_path, dpi=200)
        plt.close(fig)
        generated_files.append(importance_path.name)

    return generated_files


def write_markdown_report(
    output_path: Path,
    summary: dict,
    top_targets: pd.DataFrame,
    figure_files: list[str],
    leaderboard_changes: dict,
    history_tail: pd.DataFrame,
) -> None:
    """Create a human-readable science report for the current run."""
    report_lines = [
        "# Exoplanet Follow-up Prioritization Report",
        "",
        "## Run Summary",
        f"- Run timestamp (UTC): {summary['run_timestamp_utc']}",
        f"- Raw catalog rows downloaded: {summary['raw_rows']}",
        f"- Cleaned catalog rows: {summary['clean_rows']}",
        f"- Training-pool rows: {summary['training_rows']}",
        f"- Shortlist rows: {summary['shortlist_rows']}",
        f"- Selected model: {summary['selected_model']}",
        f"- Test MAE: {summary['test_mae']:.3f}",
        f"- Test R2: {summary['test_r2']:.3f}",
        "",
        "## Interpretation",
        "The final Follow-up Priority Score combines a transparent heuristic science score with a machine-learning regression model trained on the broader transiting small-planet population.",
        "",
        "## Top Recommended Targets",
        _markdown_table(top_targets),
        "",
    ]

    report_lines.append("## Changes Since Previous Run")
    if leaderboard_changes["has_previous_run"]:
        if leaderboard_changes["new_entries"]:
            report_lines.append(
                "- New top-10 entries: " + ", ".join(leaderboard_changes["new_entries"])
            )
        else:
            report_lines.append("- New top-10 entries: none")

        if leaderboard_changes["removed_entries"]:
            report_lines.append(
                "- Removed top-10 entries: " + ", ".join(leaderboard_changes["removed_entries"])
            )
        else:
            report_lines.append("- Removed top-10 entries: none")

        if leaderboard_changes["largest_rank_gains"]:
            report_lines.append("- Largest positive rank changes:")
            gain_frame = pd.DataFrame(leaderboard_changes["largest_rank_gains"]).rename(
                columns={
                    "priority_rank_previous": "previous_rank",
                    "priority_rank_current": "current_rank",
                }
            )
            report_lines.append(_markdown_table(gain_frame))
        else:
            report_lines.append("- Largest positive rank changes: none")
    else:
        report_lines.append("- No previous run was available, so change tracking starts with this run.")

    report_lines.extend(
        [
            "",
            "## Recent Run History",
            _markdown_table(history_tail) if not history_tail.empty else "No history rows available.",
            "",
            "## Generated Figures",
        ]
    )
    report_lines.extend([f"- {figure_name}" for figure_name in figure_files])

    with output_path.open("w", encoding="utf-8") as file_handle:
        file_handle.write("\n".join(report_lines))
