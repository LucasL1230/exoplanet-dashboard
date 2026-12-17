"""Generate presentation-oriented deliverables from the latest pipeline outputs."""

from __future__ import annotations

from html import escape
from pathlib import Path

import pandas as pd


PROJECT_REFERENCES = [
    {
        "category": "Primary Data Source",
        "title": "NASA Exoplanet Archive",
        "organization": "NASA Exoplanet Science Institute / Caltech IPAC",
        "url": "https://exoplanetarchive.ipac.caltech.edu/",
        "notes": "Primary public archive used for confirmed exoplanet parameters.",
    },
    {
        "category": "Primary Data Source",
        "title": "Retrieving Exoplanet Archive Data With Table Access Protocol",
        "organization": "NASA Exoplanet Archive",
        "url": "https://exoplanetarchive.ipac.caltech.edu/docs/TAP/usingTAP.html",
        "notes": "Official TAP interface documentation used for automated catalog queries.",
    },
    {
        "category": "Primary Data Source",
        "title": "PS and PSCompPars Table Column Definitions",
        "organization": "NASA Exoplanet Archive",
        "url": "https://exoplanetarchive.ipac.caltech.edu/docs/API_PS_columns.html",
        "notes": "Official field definitions for the Planetary Systems and PSCompPars tables.",
    },
    {
        "category": "Primary Data Source",
        "title": "PSCompPars Browser View",
        "organization": "NASA Exoplanet Archive",
        "url": "https://exoplanetarchive.ipac.caltech.edu/cgi-bin/TblView/nph-tblView?app=ExoTbls&config=PSCompPars",
        "notes": "Browser-accessible view of the composite parameter table used in the project.",
    },
    {
        "category": "Software / Modeling",
        "title": "scikit-learn Documentation",
        "organization": "scikit-learn developers",
        "url": "https://scikit-learn.org/stable/",
        "notes": "Reference for regression models, preprocessing, and evaluation tools.",
    },
    {
        "category": "Software / Data Analysis",
        "title": "pandas Documentation",
        "organization": "pandas developers",
        "url": "https://pandas.pydata.org/docs/",
        "notes": "Reference for tabular data handling and CSV export.",
    },
    {
        "category": "Software / Visualization",
        "title": "Matplotlib Documentation",
        "organization": "Matplotlib developers",
        "url": "https://matplotlib.org/stable/",
        "notes": "Reference for chart generation used in the reports and poster figures.",
    },
]


def _fmt(value: object, decimals: int = 3) -> str:
    """Format values for final reports and poster artifacts."""
    if pd.isna(value):
        return "NA"
    if isinstance(value, (int, float)):
        if float(value).is_integer():
            return str(int(value))
        return f"{float(value):.{decimals}f}"
    return str(value)


def _markdown_table(dataframe: pd.DataFrame) -> str:
    """Render a small dataframe as a Markdown table."""
    columns = list(dataframe.columns)
    header = "| " + " | ".join(columns) + " |"
    divider = "| " + " | ".join(["---"] * len(columns)) + " |"
    rows = [
        "| " + " | ".join(_fmt(value) for value in row) + " |"
        for row in dataframe.itertuples(index=False, name=None)
    ]
    return "\n".join([header, divider, *rows])


def _html_table(dataframe: pd.DataFrame) -> str:
    """Render a compact HTML table for poster layouts."""
    headers = "".join(f"<th>{escape(str(column))}</th>" for column in dataframe.columns)
    rows = []
    for row in dataframe.itertuples(index=False, name=None):
        cells = "".join(f"<td>{escape(_fmt(value))}</td>" for value in row)
        rows.append(f"<tr>{cells}</tr>")
    return (
        '<div class="table-scroll">'
        f"<table><thead><tr>{headers}</tr></thead><tbody>{''.join(rows)}</tbody></table>"
        "</div>"
    )


def _top_targets_table(shortlist: pd.DataFrame, limit: int = 10) -> pd.DataFrame:
    """Return a consistent target table used across several presentation artifacts."""
    wanted = [
        "priority_rank",
        "pl_name",
        "follow_up_priority_score",
        "pl_rade",
        "pl_eqt",
        "pl_insol",
        "sy_dist",
        "discoverymethod",
    ]
    available = [column for column in wanted if column in shortlist.columns]
    return shortlist.head(limit)[available].round(3)


def write_final_research_report(
    output_path: Path,
    summary: dict,
    shortlist: pd.DataFrame,
    leaderboard_changes: dict,
    history: pd.DataFrame,
    figure_files: list[str],
) -> None:
    """Create a fuller final-report style Markdown document for competitions."""
    top_targets = _top_targets_table(shortlist, limit=10)
    hz_count = int(shortlist["hz_flag"].sum()) if "hz_flag" in shortlist.columns else 0
    nearby_count = int((shortlist["sy_dist"] <= 50).sum()) if "sy_dist" in shortlist.columns else 0

    lines = [
        "# Final Research Report",
        "",
        "## Project Title",
        "",
        "**An Automated Machine Learning Pipeline for Prioritizing Exoplanets for Atmospheric Biosignature Follow-up Observations**",
        "",
        "## Abstract",
        "",
        (
            "This project uses the NASA Exoplanet Archive `pscomppars` table to build an automated "
            "system for ranking exoplanets that are promising targets for future atmospheric biosignature "
            "follow-up observations. The pipeline downloads the newest confirmed exoplanet data, cleans "
            "the catalog, computes a transparent science score, trains a machine-learning model, and "
            "exports updated rankings, reports, and visualizations."
        ),
        "",
        "## Research Question",
        "",
        (
            "Can a student-built automated pipeline use live NASA exoplanet data to prioritize which "
            "transiting planets are most promising for atmospheric spectroscopy follow-up?"
        ),
        "",
        "## Data Source",
        "",
        "- NASA Exoplanet Archive",
        "- `pscomppars` composite parameter table",
        "- TAP API for automated retrieval",
        "",
        "## Methods",
        "",
        "1. Download the latest composite exoplanet catalog from NASA.",
        "2. Clean and standardize numeric planet and stellar parameters.",
        "3. Build a broader machine-learning pool of small transiting planets.",
        "4. Compute habitability, detectability, and observability features.",
        "5. Train multiple regression models and keep the best performer.",
        "6. Apply a stricter shortlist focused on likely rocky, temperate, and nearby worlds.",
        "7. Export ranked outputs, figures, a dashboard, and historical records.",
        "",
        "## Current Run Summary",
        "",
        f"- Run timestamp (UTC): {summary['run_timestamp_utc']}",
        f"- Raw catalog rows: {summary['raw_rows']}",
        f"- Training-pool rows: {summary['training_rows']}",
        f"- Strict shortlist rows: {summary['shortlist_rows']}",
        f"- Selected model: {summary['selected_model']}",
        f"- Test MAE: {_fmt(summary['test_mae'])}",
        f"- Test R²: {_fmt(summary['test_r2'])}",
        "",
        "## Key Observations",
        "",
        f"- Shortlist planets inside the optimistic habitable zone proxy: {hz_count}",
        f"- Shortlist planets within 50 parsecs: {nearby_count}",
        f"- Highest ranked current target: {shortlist.iloc[0]['pl_name'] if not shortlist.empty else 'NA'}",
        "",
        "## Top Ranked Targets",
        "",
        _markdown_table(top_targets),
        "",
        "## Change Tracking",
        "",
    ]

    if leaderboard_changes["has_previous_run"]:
        lines.append(
            "- New top-10 entries: "
            + (", ".join(leaderboard_changes["new_entries"]) if leaderboard_changes["new_entries"] else "none")
        )
        lines.append(
            "- Removed top-10 entries: "
            + (
                ", ".join(leaderboard_changes["removed_entries"])
                if leaderboard_changes["removed_entries"]
                else "none"
            )
        )
    else:
        lines.append("- No previous leaderboard was available; this run sets the baseline.")

    lines.extend(
        [
            "",
            "## Supporting Materials",
            "",
            "- A separate generated references page accompanies this report.",
            "- A separate application packet index accompanies the current deliverable bundle.",
            "",
            "## Limitations",
            "",
            "- Equilibrium temperature is only a simplified climate proxy.",
            "- Atmospheric composition is unknown for most targets.",
            "- Observing feasibility still depends on real telescope scheduling.",
            "- The machine-learning target is a physics-informed ranking proxy rather than a true observed biosignature outcome.",
            "",
            "## Figures",
            "",
        ]
    )
    lines.extend([f"- {figure_name}" for figure_name in figure_files])
    lines.extend(
        [
            "",
            "## Recent Run History",
            "",
            _markdown_table(history.tail(5).round(3)),
            "",
            "## Conclusion",
            "",
            (
                "The project demonstrates that public NASA exoplanet data can be transformed into a "
                "student-built, reproducible decision-support system for atmospheric follow-up prioritization. "
                "Its strongest contribution is the integration of astronomy domain reasoning, explainable "
                "feature engineering, machine learning, and automated historical tracking."
            ),
        ]
    )

    output_path.write_text("\n".join(lines), encoding="utf-8")


def write_submission_ready_paper(
    output_path: Path,
    summary: dict,
    shortlist: pd.DataFrame,
    history: pd.DataFrame,
    leaderboard_changes: dict,
    feature_importance: pd.DataFrame,
    figure_files: list[str],
) -> None:
    """Generate a more formal paper-style deliverable for submission packets."""
    top_targets = _top_targets_table(shortlist, limit=12)
    top_features = feature_importance.head(5).copy()
    hz_count = int(shortlist["hz_flag"].sum()) if "hz_flag" in shortlist.columns else 0
    nearest_target = shortlist.nsmallest(1, "sy_dist").iloc[0]["pl_name"] if not shortlist.empty else "NA"

    lines = [
        "# Submission-Ready Research Paper",
        "",
        "## Title",
        "",
        "**An Automated Machine Learning Pipeline for Prioritizing Exoplanets for Atmospheric Biosignature Follow-up Observations**",
        "",
        "## Abstract",
        "",
        (
            "This paper presents a student-built automated pipeline that uses the NASA Exoplanet Archive "
            "to prioritize exoplanets for atmospheric biosignature follow-up observations. The system "
            "downloads the current `pscomppars` table through the archive's TAP interface, cleans the "
            "data, constructs a broader training set of small transiting planets, computes a transparent "
            "heuristic priority score, trains multiple machine-learning regression models, and exports a "
            "strictly filtered shortlist of likely rocky, temperate, and observationally practical worlds. "
            "The final Follow-up Priority Score blends the interpretable heuristic layer with the selected "
            "machine-learning prediction. The pipeline also stores historical runs in SQLite and generates "
            "reports, visualizations, and presentation artifacts automatically."
        ),
        "",
        "## 1. Introduction",
        "",
        (
            "Atmospheric follow-up observations are expensive, and the known exoplanet population is now "
            "large enough that target prioritization matters. This project asks whether an automated, "
            "reproducible student-built system can use public NASA data to rank promising transiting "
            "planets for future atmospheric biosignature investigations."
        ),
        "",
        "## 2. Data",
        "",
        "- Data source: NASA Exoplanet Archive",
        "- Table: `pscomppars`",
        "- Retrieval method: TAP synchronous API query",
        f"- Current run timestamp (UTC): {summary['run_timestamp_utc']}",
        f"- Current raw catalog size: {summary['raw_rows']}",
        "",
        "## 3. Methods",
        "",
        "### 3.1 Filtering Strategy",
        "",
        (
            "The pipeline uses two filter layers. A broader training pool retains small transiting planets "
            "with enough information for feature engineering and model fitting. A stricter shortlist then "
            "keeps likely rocky planets with temperate equilibrium temperatures and manageable distances."
        ),
        "",
        "### 3.2 Feature Engineering",
        "",
        (
            "The system computes features tied to habitability, atmospheric detectability, and practical "
            "observability. These include planet radius, equilibrium temperature, stellar insolation, "
            "orbital eccentricity, host-star properties, transit metrics, brightness proxies, and a "
            "simplified atmospheric transmission signal estimate."
        ),
        "",
        "### 3.3 Machine Learning",
        "",
        (
            "The heuristic science score serves as a physics-informed pseudo-label. Candidate models are "
            "trained on the broader small-planet population, evaluated by cross-validation and test-set "
            "metrics, and the best performer is retained for final ranking."
        ),
        "",
        "## 4. Results",
        "",
        f"- Training-pool size: {summary['training_rows']}",
        f"- Strict shortlist size: {summary['shortlist_rows']}",
        f"- Selected model: {summary['selected_model']}",
        f"- Test MAE: {_fmt(summary['test_mae'])}",
        f"- Test RMSE: {_fmt(summary['test_rmse'])}",
        f"- Test R²: {_fmt(summary['test_r2'])}",
        f"- Habitable-zone proxy members in shortlist: {hz_count}",
        f"- Nearest shortlisted target: {nearest_target}",
        "",
        "### 4.1 Top Ranked Targets",
        "",
        _markdown_table(top_targets),
        "",
        "### 4.2 Most Influential Model Features",
        "",
        _markdown_table(top_features.round(4)),
        "",
        "## 5. Discussion",
        "",
        (
            "The current outputs suggest that the shortlist is dominated by compact transiting systems that "
            "balance habitability-related indicators with realistic follow-up feasibility. The ranking is "
            "intended to support telescope-target triage rather than claim biosignature detection."
        ),
        "",
        "## 6. Change Tracking",
        "",
    ]

    if leaderboard_changes["has_previous_run"]:
        lines.append(
            "- New top-10 entries: "
            + (", ".join(leaderboard_changes["new_entries"]) if leaderboard_changes["new_entries"] else "none")
        )
        lines.append(
            "- Removed top-10 entries: "
            + (", ".join(leaderboard_changes["removed_entries"]) if leaderboard_changes["removed_entries"] else "none")
        )
    else:
        lines.append("- No previous run was available, so this paper records the baseline state.")

    lines.extend(
        [
            "",
            "## 7. Limitations",
            "",
            "- Equilibrium temperature is a simplified climate proxy.",
            "- Atmospheric compositions remain largely unconstrained.",
            "- Telescope scheduling and observatory visibility windows are not modeled directly.",
            "- The supervised learning target is a physics-informed proxy rather than a true observed biosignature outcome.",
            "",
            "## 8. Future Work",
            "",
            "- Add uncertainty propagation.",
            "- Add observatory-specific visibility constraints.",
            "- Compare results against published target lists.",
            "- Explore learning-to-rank methods.",
            "",
            "## 9. Supporting Materials",
            "",
            "- A separate generated references page accompanies this paper.",
            "- A separate application packet index accompanies the current deliverable bundle.",
            "",
            "## 10. Figures",
            "",
        ]
    )
    lines.extend([f"- {figure_name}" for figure_name in figure_files])
    lines.extend(
        [
            "",
            "## 11. Recent Run History",
            "",
            _markdown_table(history.tail(5).round(3)),
            "",
            "## 12. Conclusion",
            "",
            (
                "The project demonstrates that a student researcher can build a technically credible, "
                "fully automated exoplanet prioritization system on top of live NASA data. Its value lies "
                "in combining domain reasoning, explainability, automation, and reproducibility in a form "
                "that can be updated over time."
            ),
        ]
    )

    output_path.write_text("\n".join(lines), encoding="utf-8")


def write_science_fair_poster(
    output_path: Path,
    summary: dict,
    shortlist: pd.DataFrame,
    figure_files: list[str],
) -> None:
    """Generate a print-friendly one-page HTML poster artifact."""
    top_targets = shortlist.head(8)[
        ["priority_rank", "pl_name", "follow_up_priority_score", "pl_rade", "pl_eqt", "sy_dist"]
    ].round(3)
    figure_cards = "".join(
        [
            (
                '<figure class="figure-card">'
                f'<img src="figures/{escape(figure_name)}" alt="{escape(figure_name)}" />'
                f'<figcaption>{escape(figure_name.replace("_", " ").replace(".png", "").title())}</figcaption>'
                "</figure>"
            )
            for figure_name in figure_files[:4]
        ]
    )

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Science Fair Poster</title>
  <style>
    :root {{
      --bg: #fff8ef;
      --panel: #fffdf8;
      --ink: #1d2430;
      --soft: #596574;
      --accent: #ba6236;
      --cool: #2f6d79;
      --line: rgba(29, 36, 48, 0.14);
    }}

    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      background:
        linear-gradient(135deg, rgba(186,98,54,0.10), transparent 30%),
        linear-gradient(215deg, rgba(47,109,121,0.10), transparent 28%),
        var(--bg);
      color: var(--ink);
      font-family: "Avenir Next", "Segoe UI", sans-serif;
    }}
    .poster {{
      width: min(1380px, calc(100% - 28px));
      margin: 0 auto;
      padding: 20px 0 28px;
    }}
    .hero {{
      padding: 28px;
      border-radius: 26px;
      background: linear-gradient(120deg, rgba(255,255,255,0.96), rgba(255,245,232,0.94));
      border: 1px solid var(--line);
    }}
    h1, h2 {{
      font-family: "Iowan Old Style", "Palatino Linotype", serif;
      letter-spacing: -0.02em;
    }}
    h1 {{
      margin: 0 0 8px;
      font-size: clamp(2.2rem, 4vw, 3.5rem);
      line-height: 1.02;
    }}
    .subtitle {{
      margin: 0;
      color: var(--soft);
      font-size: 1.05rem;
    }}
    .grid {{
      display: grid;
      grid-template-columns: 0.9fr 1.1fr 0.9fr;
      gap: 18px;
      margin-top: 18px;
    }}
    .grid > *,
    .panel,
    .table-scroll {{
      min-width: 0;
    }}
    .panel {{
      padding: 18px;
      border-radius: 22px;
      border: 1px solid var(--line);
      background: var(--panel);
    }}
    h2 {{
      margin: 0 0 10px;
      font-size: 1.45rem;
    }}
    p, li {{
      color: var(--soft);
      font-size: 0.97rem;
      line-height: 1.52;
    }}
    ul {{
      margin: 0;
      padding-left: 18px;
    }}
    .metric-strip {{
      display: grid;
      grid-template-columns: repeat(4, 1fr);
      gap: 12px;
      margin-top: 16px;
    }}
    .metric {{
      padding: 14px;
      border-radius: 18px;
      background: rgba(47,109,121,0.07);
      border: 1px solid rgba(47,109,121,0.14);
    }}
    .metric strong {{
      display: block;
      color: var(--cool);
      font-size: 1.45rem;
    }}
    .table-scroll {{
      width: 100%;
      max-width: 100%;
      overflow-x: auto;
      overflow-y: hidden;
      -webkit-overflow-scrolling: touch;
      padding-bottom: 4px;
    }}
    table {{
      width: max-content;
      min-width: 100%;
      border-collapse: collapse;
      margin-top: 12px;
    }}
    th {{
      text-align: left;
      font-size: 0.78rem;
      letter-spacing: 0.05em;
      text-transform: uppercase;
      color: var(--soft);
      padding: 10px 8px;
      background: rgba(186,98,54,0.08);
    }}
    td {{
      padding: 10px 8px;
      border-top: 1px solid var(--line);
      font-size: 0.9rem;
    }}
    .figure-grid {{
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 12px;
      margin-top: 12px;
    }}
    .figure-card {{
      margin: 0;
    }}
    .figure-card img {{
      width: 100%;
      border-radius: 16px;
      border: 1px solid var(--line);
      display: block;
      background: white;
    }}
    .figure-card figcaption {{
      margin-top: 6px;
      color: var(--soft);
      font-size: 0.85rem;
    }}
    .callout {{
      padding: 14px 16px;
      border-radius: 18px;
      background: rgba(186,98,54,0.08);
      color: var(--ink);
    }}
    @media print {{
      body {{ background: white; }}
      .poster {{ width: 100%; margin: 0; padding: 0; }}
    }}
    @media (max-width: 1080px) {{
      .grid {{ grid-template-columns: 1fr; }}
      .metric-strip {{ grid-template-columns: repeat(2, 1fr); }}
    }}
    @media (max-width: 720px) {{
      .poster {{ width: min(1380px, calc(100% - 20px)); padding: 16px 0 24px; }}
      .hero,
      .panel {{ padding: 16px; }}
      h2 {{ font-size: 1.25rem; }}
      .figure-grid {{ grid-template-columns: 1fr; }}
    }}
    @media (max-width: 480px) {{
      .metric-strip {{ grid-template-columns: 1fr; }}
    }}
  </style>
</head>
<body>
  <main class="poster">
    <section class="hero">
      <h1>An Automated Machine Learning Pipeline for Prioritizing Exoplanets for Atmospheric Biosignature Follow-up Observations</h1>
      <p class="subtitle">A student-built NASA data pipeline for ranking transiting exoplanets that may be strong future atmospheric spectroscopy targets.</p>
      <div class="metric-strip">
        <div class="metric">Raw Catalog<strong>{escape(_fmt(summary["raw_rows"], 0))}</strong></div>
        <div class="metric">Training Pool<strong>{escape(_fmt(summary["training_rows"], 0))}</strong></div>
        <div class="metric">Shortlist<strong>{escape(_fmt(summary["shortlist_rows"], 0))}</strong></div>
        <div class="metric">Test R²<strong>{escape(_fmt(summary["test_r2"]))}</strong></div>
      </div>
    </section>

    <section class="grid">
      <section class="panel">
        <h2>Question</h2>
        <p>Can public NASA exoplanet data be turned into an automated system that ranks promising targets for atmospheric follow-up?</p>
        <h2>Data Source</h2>
        <ul>
          <li>NASA Exoplanet Archive</li>
          <li>`pscomppars` composite table</li>
          <li>TAP API for automated updates</li>
        </ul>
        <h2>Methods</h2>
        <ul>
          <li>Download newest confirmed planet parameters</li>
          <li>Clean and filter small transiting planets</li>
          <li>Engineer habitability and detectability features</li>
          <li>Train machine-learning regressors</li>
          <li>Export ranked targets, reports, and visuals</li>
        </ul>
      </section>

      <section class="panel">
        <h2>Top Current Targets</h2>
        {_html_table(top_targets)}
        <div class="callout">
          <strong>Current lead target:</strong> {escape(str(shortlist.iloc[0]["pl_name"]) if not shortlist.empty else "NA")}<br />
          <strong>Selected model:</strong> {escape(str(summary["selected_model"]))}<br />
          <strong>Run timestamp:</strong> {escape(str(summary["run_timestamp_utc"]))}
        </div>
        <h2>Interpretation</h2>
        <p>
          The ranking balances habitability-related physics with observational practicality. It does not claim to detect life.
          Instead, it prioritizes which planets may deserve more atmospheric follow-up attention first.
        </p>
      </section>

      <section class="panel">
        <h2>Visual Results</h2>
        <div class="figure-grid">
          {figure_cards}
        </div>
        <h2>Conclusion</h2>
        <p>
          This project shows that live NASA exoplanet data can support a reproducible, explainable,
          student-built decision-support system for biosignature follow-up prioritization.
        </p>
        <h2>Limitations</h2>
        <ul>
          <li>Equilibrium temperature is an imperfect climate proxy.</li>
          <li>Atmospheric composition is mostly unknown.</li>
          <li>Real telescope scheduling is not modeled directly.</li>
        </ul>
      </section>
    </section>
  </main>
</body>
</html>
"""

    output_path.write_text(html, encoding="utf-8")


def write_speaker_notes_and_qa(
    output_path: Path,
    summary: dict,
    shortlist: pd.DataFrame,
    leaderboard_changes: dict,
    feature_importance: pd.DataFrame,
) -> None:
    """Generate oral-defense notes plus likely Q&A answers."""
    top_target = shortlist.iloc[0]["pl_name"] if not shortlist.empty else "NA"
    second_target = shortlist.iloc[1]["pl_name"] if len(shortlist) > 1 else "NA"
    top_features = ", ".join(feature_importance.head(4)["feature"].astype(str).tolist())

    lines = [
        "# Speaker Notes And Q&A Prep",
        "",
        "## 1. Two-Minute Version",
        "",
        (
            "I built an automated research pipeline that downloads live exoplanet data from the NASA "
            "Exoplanet Archive, computes habitability and observability features, trains a machine-learning "
            "model, and ranks which planets are the strongest candidates for future atmospheric follow-up "
            "observations. The project is designed as a decision-support system, not a life-detection claim."
        ),
        "",
        "## 2. Five-Minute Presentation Flow",
        "",
        "1. Explain why telescope time is scarce and target prioritization matters.",
        "2. Introduce NASA `pscomppars` as the live data source.",
        "3. Describe the filtering layers: broader training pool, stricter shortlist.",
        "4. Explain the heuristic score: habitability, detectability, observability.",
        "5. Explain the machine-learning layer as a stabilizer over the broader catalog.",
        f"6. Share the current result: {summary['shortlist_rows']} shortlisted planets and {top_target} ranked first.",
        "7. End by emphasizing automation, reproducibility, and historical tracking.",
        "",
        "## 3. Current Talking Points",
        "",
        f"- Current top target: {top_target}",
        f"- Second-ranked target: {second_target}",
        f"- Current selected model: {summary['selected_model']}",
        f"- Current test R²: {_fmt(summary['test_r2'])}",
        f"- Current training-pool size: {summary['training_rows']}",
        f"- Most influential model features right now: {top_features}",
        "",
        "## 4. Questions You Should Expect",
        "",
        "### Why did you use `pscomppars`?",
        "",
        (
            "Because it is NASA's composite parameter table and is much more convenient for a long-running "
            "automated project than manually merging many separate tables."
        ),
        "",
        "### Why do you require transiting planets?",
        "",
        (
            "Because transmission spectroscopy needs planets that pass in front of their host stars, so "
            "transiting systems are the most practical starting point for atmospheric follow-up."
        ),
        "",
        "### Why use machine learning if you already have a heuristic score?",
        "",
        (
            "The heuristic score provides interpretability, while the model learns nonlinear relationships "
            "across the broader catalog and helps stabilize the ranking."
        ),
        "",
        "### Does this project detect life?",
        "",
        (
            "No. It only prioritizes which planets may be stronger follow-up candidates for future "
            "atmospheric biosignature observations."
        ),
        "",
        "### What are the biggest limitations?",
        "",
        (
            "Equilibrium temperature is only a proxy, atmospheric composition is usually unknown, and real "
            "observational feasibility still depends on telescope scheduling and instrument constraints."
        ),
        "",
        "### How is this more than a one-time script?",
        "",
        (
            "It automatically updates from NASA data, stores historical runs in SQLite, exports repeatable "
            "reports and dashboards, and can run on a schedule through GitHub Actions."
        ),
        "",
        "## 5. Strong Closing Lines",
        "",
        '> "I built an automated scientific decision-support system that ranks exoplanet follow-up targets using live NASA data."',
        "",
        '> "The project shows how astronomy, machine learning, and software engineering can be combined into a reproducible student research workflow."',
        "",
        "## 6. If Asked About Improvements",
        "",
        "- Add uncertainty-aware scoring.",
        "- Add observatory-specific constraints.",
        "- Compare the shortlist against published target lists.",
        "- Extend the dashboard into a multi-run historical explorer.",
        "",
        "## 7. Change Notes",
        "",
    ]

    if leaderboard_changes["has_previous_run"]:
        lines.append(
            "- New top-10 entries since the previous run: "
            + (", ".join(leaderboard_changes["new_entries"]) if leaderboard_changes["new_entries"] else "none")
        )
        lines.append(
            "- Removed top-10 entries since the previous run: "
            + (", ".join(leaderboard_changes["removed_entries"]) if leaderboard_changes["removed_entries"] else "none")
        )
    else:
        lines.append("- This run establishes the initial historical baseline.")

    output_path.write_text("\n".join(lines), encoding="utf-8")


def write_references_and_bibliography(
    output_path: Path,
    summary: dict,
) -> None:
    """Generate a concise references page tied to the current run."""
    lines = [
        "# References And Bibliography",
        "",
        f"- Generated from pipeline run: {summary['run_timestamp_utc']}",
        "",
        "## Recommended Citation Use",
        "",
        (
            "This page collects the main official sources and software references that support the "
            "current version of the project. It is intended for science fair reports, school applications, "
            "and portfolio submissions."
        ),
        "",
    ]

    categories = []
    for reference in PROJECT_REFERENCES:
        if reference["category"] not in categories:
            categories.append(reference["category"])

    for category in categories:
        lines.extend([f"## {category}", ""])
        for reference in [item for item in PROJECT_REFERENCES if item["category"] == category]:
            lines.extend(
                [
                    f"- **{reference['title']}**",
                    f"  - Organization: {reference['organization']}",
                    f"  - URL: {reference['url']}",
                    f"  - Notes: {reference['notes']}",
                ]
            )
        lines.append("")

    lines.extend(
        [
            "## Suggested Citation Language",
            "",
            (
                "A concise methods citation sentence could be: "
                "\"This project used the NASA Exoplanet Archive `pscomppars` composite parameter table, "
                "retrieved through the archive's official TAP interface, and was implemented with pandas, "
                "scikit-learn, and Matplotlib.\""
            ),
        ]
    )

    output_path.write_text("\n".join(lines), encoding="utf-8")


def write_application_packet_index(
    output_path: Path,
    summary: dict,
    generated_files: list[dict[str, str]],
) -> None:
    """Generate an index page that explains the recommended submission packet order."""
    packet_table = pd.DataFrame(generated_files)
    lines = [
        "# Application Packet Index",
        "",
        f"- Generated from pipeline run: {summary['run_timestamp_utc']}",
        f"- Current top target count in strict shortlist: {summary['shortlist_rows']}",
        "",
        "## Recommended Submission Order",
        "",
        _markdown_table(packet_table),
        "",
        "## Suggested Use",
        "",
        "1. Start with the abstract and short project summary if the reviewer wants a fast overview.",
        "2. Follow with the final report or submission-ready paper for the full technical narrative.",
        "3. Include the poster or dashboard when a visual artifact is useful.",
        "4. Keep the speaker notes and Q&A page for interviews, presentations, or oral defense practice.",
        "",
        "## Note",
        "",
        (
            "All run-generated files in this index are refreshed automatically whenever the main pipeline "
            "is executed, so the packet stays aligned with the most recent NASA catalog update."
        ),
    ]

    output_path.write_text("\n".join(lines), encoding="utf-8")
