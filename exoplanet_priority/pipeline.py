"""Top-level orchestration for the exoplanet prioritization workflow."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from .config import load_config
from .dashboard import write_html_dashboard
from .features import build_modeling_frame
from .io_utils import ensure_output_directories, save_dataframe, save_json, utc_timestamp
from .modeling import persist_model, train_priority_model
from .persistence import (
    build_run_history,
    append_run_history,
    append_snapshot_to_sqlite,
    load_previous_leaderboard,
    save_dataframe_to_sqlite,
    summarize_leaderboard_changes,
)
from .presentation import (
    write_application_packet_index,
    write_final_research_report,
    write_references_and_bibliography,
    write_science_fair_poster,
    write_speaker_notes_and_qa,
    write_submission_ready_paper,
)
from .preprocessing import apply_candidate_filters, choose_preferred_magnitude, clean_raw_catalog
from .reporting import create_visualizations, write_markdown_report
from .scoring import build_scored_catalog
from .tap_client import download_pscomppars_catalog


def run_pipeline(config_path: str | Path | None = None, skip_plots: bool = False) -> dict:
    """Execute the full data-fetch, scoring, modeling, and reporting pipeline."""
    config = load_config(config_path)
    directories = ensure_output_directories(config.storage)
    run_timestamp = utc_timestamp()

    raw_catalog = download_pscomppars_catalog(config.nasa)
    raw_output_path = directories["raw"] / config.output.raw_snapshot_filename
    save_dataframe(
        raw_catalog,
        raw_output_path,
        archive_dir=directories["raw"],
        archive_enabled=config.storage.archive_snapshots,
        archive_prefix="pscomppars_snapshot",
    )

    clean_catalog = clean_raw_catalog(raw_catalog)
    clean_catalog = choose_preferred_magnitude(clean_catalog)

    training_pool = apply_candidate_filters(
        clean_catalog,
        config.filters.training,
        config.filters.critical_columns,
    )
    scored_catalog = build_scored_catalog(training_pool, config.scoring)

    modeling_frame = build_modeling_frame(scored_catalog)
    model_artifacts = train_priority_model(modeling_frame, config.modeling)
    scored_catalog["ml_predicted_priority_score"] = model_artifacts.pipeline.predict(
        scored_catalog[model_artifacts.feature_columns]
    )

    # The combined score preserves transparent heuristic reasoning while still
    # letting the model smooth nonlinear interactions across the feature space.
    scored_catalog["follow_up_priority_score"] = (
        0.40 * scored_catalog["heuristic_priority_score"]
        + 0.60 * scored_catalog["ml_predicted_priority_score"]
    ).round(3)

    shortlist = apply_candidate_filters(
        scored_catalog,
        config.filters.shortlist,
        config.filters.critical_columns,
    ).sort_values("follow_up_priority_score", ascending=False, ignore_index=True)
    shortlist["priority_rank"] = shortlist.index + 1

    scored_output_path = directories["processed"] / config.output.scored_catalog_filename
    shortlist_output_path = directories["processed"] / config.output.shortlist_filename
    leaderboard_output_path = directories["processed"] / config.output.leaderboard_filename
    model_output_path = directories["models"] / config.output.model_filename
    metrics_output_path = directories["models"] / config.output.metrics_filename
    report_output_path = directories["reports"] / config.output.report_filename
    dashboard_output_path = directories["reports"] / config.output.dashboard_filename
    final_report_output_path = directories["reports"] / config.output.final_report_filename
    poster_output_path = directories["reports"] / config.output.poster_filename
    submission_paper_output_path = directories["reports"] / config.output.submission_paper_filename
    speaker_notes_output_path = directories["reports"] / config.output.speaker_notes_filename
    references_output_path = directories["reports"] / config.output.references_filename
    packet_index_output_path = directories["reports"] / config.output.packet_index_filename
    history_output_path = directories["processed"] / config.output.run_history_filename
    database_path = directories["database"] / config.output.database_filename

    previous_leaderboard = load_previous_leaderboard(leaderboard_output_path)

    save_dataframe(scored_catalog, scored_output_path)
    save_dataframe(shortlist, shortlist_output_path)
    leaderboard_columns = [
        "priority_rank",
        "pl_name",
        "hostname",
        "follow_up_priority_score",
        "heuristic_priority_score",
        "ml_predicted_priority_score",
        "hz_flag",
        "pl_rade",
        "pl_eqt",
        "pl_insol",
        "sy_dist",
        "preferred_mag",
        "atmospheric_signal_ppm",
        "discoverymethod",
        "disc_year",
        "disc_facility",
    ]
    available_leaderboard_columns = [
        column for column in leaderboard_columns if column in shortlist.columns
    ]
    leaderboard = shortlist[available_leaderboard_columns].copy()
    save_dataframe(leaderboard, leaderboard_output_path)

    persist_model(model_artifacts, str(model_output_path))

    summary = {
        "run_timestamp_utc": run_timestamp,
        "raw_rows": int(len(raw_catalog)),
        "clean_rows": int(len(clean_catalog)),
        "training_rows": int(len(scored_catalog)),
        "shortlist_rows": int(len(shortlist)),
        "selected_model": model_artifacts.model_name,
        "test_mae": float(model_artifacts.metrics["test_mae"]),
        "test_rmse": float(model_artifacts.metrics["test_rmse"]),
        "test_r2": float(model_artifacts.metrics["test_r2"]),
        "cv_mae_mean": float(model_artifacts.metrics["cv_mae_mean"]),
        "cv_r2_mean": float(model_artifacts.metrics["cv_r2_mean"]),
    }
    history = build_run_history(summary, history_output_path)
    leaderboard_changes = summarize_leaderboard_changes(
        previous_leaderboard=previous_leaderboard,
        current_leaderboard=leaderboard,
        top_n=10,
    )

    metrics_payload = {
        "summary": summary,
        "feature_columns": model_artifacts.feature_columns,
        "feature_importance": model_artifacts.feature_importance.to_dict(orient="records"),
        "candidate_evaluations": model_artifacts.metrics["candidate_evaluations"],
    }
    save_json(metrics_payload, metrics_output_path)

    figure_files: list[str] = []
    if not skip_plots:
        figure_files = create_visualizations(
            scored_catalog,
            shortlist,
            model_artifacts.feature_importance,
            directories["figures"],
        )

    top_targets = shortlist.head(config.modeling.top_n_report)[
        [
            "priority_rank",
            "pl_name",
            "follow_up_priority_score",
            "pl_rade",
            "pl_eqt",
            "pl_insol",
            "sy_dist",
        ]
    ].round(3)
    history_tail = history.tail(5).round(3)
    write_markdown_report(
        report_output_path,
        summary,
        top_targets,
        figure_files,
        leaderboard_changes,
        history_tail,
    )
    write_html_dashboard(
        dashboard_output_path,
        summary,
        leaderboard,
        history,
        model_artifacts.feature_importance,
        leaderboard_changes,
        figure_files,
    )
    write_final_research_report(
        final_report_output_path,
        summary,
        shortlist,
        leaderboard_changes,
        history,
        figure_files,
    )
    write_science_fair_poster(
        poster_output_path,
        summary,
        shortlist,
        figure_files,
    )
    write_submission_ready_paper(
        submission_paper_output_path,
        summary,
        shortlist,
        history,
        leaderboard_changes,
        model_artifacts.feature_importance,
        figure_files,
    )
    write_speaker_notes_and_qa(
        speaker_notes_output_path,
        summary,
        shortlist,
        leaderboard_changes,
        model_artifacts.feature_importance,
    )
    write_references_and_bibliography(
        references_output_path,
        summary,
    )

    packet_entries = [
        {
            "order": "1",
            "artifact": "Research Abstract",
            "path": "docs/RESEARCH_ABSTRACT.md",
            "purpose": "Shortest overview for reviewers who want a fast summary.",
        },
        {
            "order": "2",
            "artifact": "Application Project Summary",
            "path": "docs/APPLICATION_PROJECT_SUMMARY.md",
            "purpose": "Resume-ready and application-ready language for the project.",
        },
        {
            "order": "3",
            "artifact": "Final Research Report",
            "path": str(final_report_output_path.relative_to(directories["reports"].parent.parent)),
            "purpose": "Readable narrative report tied to the latest pipeline run.",
        },
        {
            "order": "4",
            "artifact": "Submission-Ready Paper",
            "path": str(submission_paper_output_path.relative_to(directories["reports"].parent.parent)),
            "purpose": "More formal paper-style version for submission packets.",
        },
        {
            "order": "5",
            "artifact": "Science Fair Poster",
            "path": str(poster_output_path.relative_to(directories["reports"].parent.parent)),
            "purpose": "Print-friendly visual artifact for posters or showcases.",
        },
        {
            "order": "6",
            "artifact": "Interactive Dashboard",
            "path": str(dashboard_output_path.relative_to(directories["reports"].parent.parent)),
            "purpose": "Interactive browser-based artifact for portfolio review.",
        },
        {
            "order": "7",
            "artifact": "Speaker Notes And Q&A",
            "path": str(speaker_notes_output_path.relative_to(directories["reports"].parent.parent)),
            "purpose": "Oral-defense preparation and likely interviewer questions.",
        },
        {
            "order": "8",
            "artifact": "References And Bibliography",
            "path": str(references_output_path.relative_to(directories["reports"].parent.parent)),
            "purpose": "Official sources and software references supporting the project.",
        },
        {
            "order": "9",
            "artifact": "Presentation Outline",
            "path": "docs/PRESENTATION_OUTLINE.md",
            "purpose": "Slide order and speaking structure for a presentation deck.",
        },
        {
            "order": "10",
            "artifact": "Latest Leaderboard CSV",
            "path": str(leaderboard_output_path.relative_to(directories["reports"].parent.parent)),
            "purpose": "Underlying ranked shortlist data for reviewers who want raw outputs.",
        },
    ]
    write_application_packet_index(
        packet_index_output_path,
        summary,
        packet_entries,
    )

    # SQLite stores both latest-state tables and append-only history tables so
    # the project can support long-term trend analysis instead of one-off CSVs.
    save_dataframe_to_sqlite(raw_catalog, database_path, "raw_catalog_latest")
    save_dataframe_to_sqlite(scored_catalog, database_path, "scored_catalog_latest")
    save_dataframe_to_sqlite(shortlist, database_path, "shortlist_latest")
    save_dataframe_to_sqlite(leaderboard, database_path, "leaderboard_latest")
    save_dataframe_to_sqlite(history, database_path, "pipeline_runs_latest")

    append_snapshot_to_sqlite(raw_catalog, database_path, "raw_catalog_history", run_timestamp)
    append_snapshot_to_sqlite(scored_catalog, database_path, "scored_catalog_history", run_timestamp)
    append_snapshot_to_sqlite(shortlist, database_path, "shortlist_history", run_timestamp)
    append_snapshot_to_sqlite(leaderboard, database_path, "leaderboard_history", run_timestamp)
    append_snapshot_to_sqlite(pd.DataFrame([summary]), database_path, "pipeline_runs_history", run_timestamp)
    append_run_history(summary, history_output_path)

    return {
        **summary,
        "raw_output_path": str(raw_output_path),
        "scored_output_path": str(scored_output_path),
        "shortlist_output_path": str(shortlist_output_path),
        "leaderboard_output_path": str(leaderboard_output_path),
        "report_output_path": str(report_output_path),
        "dashboard_output_path": str(dashboard_output_path),
        "final_report_output_path": str(final_report_output_path),
        "poster_output_path": str(poster_output_path),
        "submission_paper_output_path": str(submission_paper_output_path),
        "speaker_notes_output_path": str(speaker_notes_output_path),
        "references_output_path": str(references_output_path),
        "packet_index_output_path": str(packet_index_output_path),
        "history_output_path": str(history_output_path),
        "database_path": str(database_path),
    }
