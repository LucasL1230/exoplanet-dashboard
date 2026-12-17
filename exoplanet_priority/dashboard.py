"""Static HTML dashboard generation for presentation-ready project outputs."""

from __future__ import annotations

import json
from html import escape
from pathlib import Path

import pandas as pd


def _fmt_number(value: object, decimals: int = 3) -> str:
    """Format numeric values consistently for HTML display."""
    if pd.isna(value):
        return "NA"
    if isinstance(value, (int, float)):
        if float(value).is_integer():
            return str(int(value))
        return f"{float(value):.{decimals}f}"
    return escape(str(value))


def _html_table(
    dataframe: pd.DataFrame,
    css_class: str,
    numeric_columns: set[str] | None = None,
) -> str:
    """Render a dataframe as a simple HTML table."""
    numeric_columns = numeric_columns or set()
    headers = "".join(f"<th>{escape(str(column))}</th>" for column in dataframe.columns)
    rows: list[str] = []

    for row in dataframe.itertuples(index=False, name=None):
        cells = []
        for column, value in zip(dataframe.columns, row):
            rendered = _fmt_number(value) if column in numeric_columns else escape(str(value))
            cells.append(f"<td>{rendered}</td>")
        rows.append("<tr>" + "".join(cells) + "</tr>")

    return (
        '<div class="table-scroll">'
        f'<table class="{css_class}">'
        f"<thead><tr>{headers}</tr></thead>"
        f"<tbody>{''.join(rows)}</tbody>"
        "</table>"
        "</div>"
    )


def _safe_json(payload: object) -> str:
    """Serialize JSON safely for embedding inside an inline script tag."""
    return json.dumps(payload, ensure_ascii=False).replace("</", "<\\/")


def write_html_dashboard(
    output_path: Path,
    summary: dict,
    leaderboard: pd.DataFrame,
    history: pd.DataFrame,
    feature_importance: pd.DataFrame,
    leaderboard_changes: dict,
    figure_files: list[str],
) -> None:
    """Build a polished static dashboard that can be opened without a web server."""
    top_ten = leaderboard.head(10).copy()
    history_tail = history.tail(8).copy()
    importance_top = feature_importance.head(10).copy()
    explorer_columns = [
        "priority_rank",
        "pl_name",
        "hostname",
        "follow_up_priority_score",
        "hz_flag",
        "pl_rade",
        "pl_eqt",
        "pl_insol",
        "sy_dist",
        "preferred_mag",
        "discoverymethod",
    ]
    explorer_frame = leaderboard[[column for column in explorer_columns if column in leaderboard.columns]].copy()
    explorer_records = explorer_frame.to_dict(orient="records")

    leaderboard_numeric = {
        "priority_rank",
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
        "disc_year",
    }
    history_numeric = {
        "raw_rows",
        "clean_rows",
        "training_rows",
        "shortlist_rows",
        "test_mae",
        "test_rmse",
        "test_r2",
        "cv_mae_mean",
        "cv_r2_mean",
    }
    importance_numeric = {"importance"}

    figure_cards = "".join(
        [
            (
                '<figure class="figure-card">'
                f'<img src="figures/{escape(figure_name)}" alt="{escape(figure_name)}" />'
                f"<figcaption>{escape(figure_name.replace('_', ' ').replace('.png', '').title())}</figcaption>"
                "</figure>"
            )
            for figure_name in figure_files
        ]
    )

    if leaderboard_changes["has_previous_run"]:
        gains = pd.DataFrame(leaderboard_changes["largest_rank_gains"])
        gains_html = (
            _html_table(
                gains.rename(
                    columns={
                        "priority_rank_previous": "previous_rank",
                        "priority_rank_current": "current_rank",
                    }
                ),
                css_class="data-table compact-table",
                numeric_columns={"previous_rank", "current_rank", "rank_change", "score_change"},
            )
            if not gains.empty
            else "<p class=\"muted\">No positive rank changes were recorded in the top targets.</p>"
        )
        change_summary_html = (
            f"<p><strong>New top-10 entries:</strong> {escape(', '.join(leaderboard_changes['new_entries']) or 'none')}</p>"
            f"<p><strong>Removed top-10 entries:</strong> {escape(', '.join(leaderboard_changes['removed_entries']) or 'none')}</p>"
            f"{gains_html}"
        )
    else:
        change_summary_html = (
            "<p class=\"muted\">No previous leaderboard was available, so this dashboard establishes the historical baseline.</p>"
        )

    highlights = [
        ("Run Timestamp", summary["run_timestamp_utc"]),
        ("Raw Catalog Rows", _fmt_number(summary["raw_rows"], 0)),
        ("Training Pool", _fmt_number(summary["training_rows"], 0)),
        ("Strict Shortlist", _fmt_number(summary["shortlist_rows"], 0)),
        ("Selected Model", escape(str(summary["selected_model"]))),
        ("Test R²", _fmt_number(summary["test_r2"])),
    ]
    highlight_cards = "".join(
        [
            '<div class="metric-card">'
            f'<span class="metric-label">{label}</span>'
            f'<span class="metric-value">{value}</span>'
            "</div>"
            for label, value in highlights
        ]
    )

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Exoplanet Biosignature Follow-up Dashboard</title>
  <style>
    :root {{
      --paper: #f6f1e8;
      --paper-strong: #efe4d0;
      --ink: #1e2a36;
      --ink-soft: #4d5b67;
      --accent: #c96d3d;
      --accent-cool: #2f6f7e;
      --accent-soft: #d8b887;
      --panel: rgba(255, 250, 243, 0.86);
      --line: rgba(30, 42, 54, 0.12);
      --shadow: 0 18px 44px rgba(40, 34, 24, 0.12);
      --radius: 22px;
    }}

    * {{
      box-sizing: border-box;
    }}

    body {{
      margin: 0;
      color: var(--ink);
      background:
        radial-gradient(circle at top left, rgba(201, 109, 61, 0.16), transparent 34%),
        radial-gradient(circle at 85% 12%, rgba(47, 111, 126, 0.15), transparent 26%),
        linear-gradient(180deg, #fbf7f0 0%, var(--paper) 38%, #f2ece2 100%);
      font-family: "Avenir Next", "Segoe UI", sans-serif;
      line-height: 1.55;
    }}

    .shell {{
      width: min(1220px, calc(100% - 32px));
      margin: 0 auto;
      padding: 28px 0 48px;
    }}

    .hero {{
      position: relative;
      overflow: hidden;
      padding: 34px 34px 28px;
      border: 1px solid rgba(47, 111, 126, 0.15);
      border-radius: 32px;
      background-image: url("file:///C:/Users/80878/OneDrive/桌面/Galaxy%20wallpaper.jpg");background-size: cover;
    }}

    .hero::after {{
      content: "";
      position: absolute;
      inset: auto -5% -40px 45%;
      height: 160px;
      background: radial-gradient(circle, rgba(216, 184, 135, 0.24), transparent 68%);
      pointer-events: none;
    }}

    .eyebrow {{
      display: inline-block;
      margin-bottom: 10px;
      padding: 6px 12px;
      border-radius: 999px;
      background: rgba(47, 111, 126, 0.10);
      color: var(--accent-cool);
      font-size: 12px;
      font-weight: 700;
      letter-spacing: 0.08em;
      text-transform: uppercase;
    }}

    h1, h2, h3 {{
      font-family: "Iowan Old Style", "Palatino Linotype", "Book Antiqua", serif;
      letter-spacing: -0.02em;
    }}

    h1 {{
      margin: 0 0 10px;
      max-width: 900px;
      font-size: clamp(2rem, 4vw, 3.4rem);
      line-height: 1.02;
    }}

    .hero p {{
      max-width: 820px;
      margin: 0;
      color: var(--ink-soft);
      font-size: 1.03rem;
    }}

    .metrics-grid {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
      gap: 14px;
      margin-top: 24px;
    }}

    .metric-card,
    .panel {{
      border: 1px solid var(--line);
      border-radius: var(--radius);
      background: var(--panel);
      box-shadow: var(--shadow);
      backdrop-filter: blur(8px);
    }}

    .metric-card {{
      padding: 16px 18px;
      min-height: 110px;
      display: flex;
      flex-direction: column;
      justify-content: space-between;
    }}

    .metric-label {{
      color: var(--ink-soft);
      font-size: 0.8rem;
      text-transform: uppercase;
      letter-spacing: 0.08em;
    }}

    .metric-value {{
      font-size: 1.7rem;
      font-weight: 700;
      color: var(--accent-cool);
    }}

    .section-grid {{
      display: grid;
      grid-template-columns: 1.3fr 0.9fr;
      gap: 18px;
      margin-top: 20px;
    }}

    .stack {{
      display: grid;
      gap: 18px;
    }}

    .section-grid > *,
    .stack > *,
    .panel,
    .table-scroll,
    #interactive-table {{
      min-width: 0;
    }}

    .panel {{
      padding: 22px;
    }}

    h2 {{
      margin: 0 0 10px;
      font-size: 1.6rem;
    }}

    h3 {{
      margin: 0 0 10px;
      font-size: 1.2rem;
    }}

    .lede {{
      color: var(--ink-soft);
      margin: 0 0 14px;
    }}

    .badge {{
      display: inline-block;
      margin-right: 8px;
      margin-bottom: 8px;
      padding: 6px 10px;
      border-radius: 999px;
      background: rgba(201, 109, 61, 0.12);
      color: #96512d;
      font-size: 0.85rem;
      font-weight: 600;
    }}

    .table-scroll {{
      width: 100%;
      max-width: 100%;
      overflow-x: auto;
      overflow-y: hidden;
      -webkit-overflow-scrolling: touch;
      padding-bottom: 4px;
    }}

    .data-table {{
      width: max-content;
      min-width: 100%;
      border-collapse: collapse;
      overflow: hidden;
      border-radius: 16px;
    }}

    .data-table th {{
      padding: 12px 10px;
      text-align: left;
      font-size: 0.78rem;
      letter-spacing: 0.06em;
      text-transform: uppercase;
      color: var(--ink-soft);
      background: rgba(47, 111, 126, 0.08);
    }}

    .data-table td {{
      padding: 11px 10px;
      border-top: 1px solid var(--line);
      font-size: 0.95rem;
      vertical-align: top;
    }}

    .data-table tbody tr:nth-child(odd) {{
      background: rgba(255, 255, 255, 0.36);
    }}

    .compact-table td,
    .compact-table th {{
      font-size: 0.85rem;
      padding: 9px 9px;
    }}

    .figure-grid {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
      gap: 16px;
      margin-top: 14px;
    }}

    .control-grid {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(170px, 1fr));
      gap: 12px;
      margin: 14px 0 12px;
    }}

    .control {{
      display: flex;
      flex-direction: column;
      gap: 6px;
    }}

    .control label {{
      color: var(--ink-soft);
      font-size: 0.82rem;
      font-weight: 600;
      letter-spacing: 0.04em;
      text-transform: uppercase;
    }}

    .control input,
    .control select {{
      width: 100%;
      padding: 10px 12px;
      border: 1px solid var(--line);
      border-radius: 12px;
      background: rgba(255, 255, 255, 0.82);
      color: var(--ink);
      font: inherit;
    }}

    .inline-meta {{
      display: flex;
      flex-wrap: wrap;
      gap: 10px 18px;
      margin: 10px 0 14px;
      color: var(--ink-soft);
      font-size: 0.92rem;
    }}

    .pill {{
      display: inline-flex;
      align-items: center;
      gap: 6px;
      padding: 6px 10px;
      border-radius: 999px;
      background: rgba(47, 111, 126, 0.08);
      color: var(--accent-cool);
      font-weight: 600;
    }}

    .figure-card {{
      margin: 0;
      padding: 12px;
      border-radius: 20px;
      background: rgba(255, 255, 255, 0.72);
      border: 1px solid var(--line);
    }}

    .figure-card img {{
      width: 100%;
      height: auto;
      display: block;
      border-radius: 14px;
    }}

    .figure-card figcaption {{
      margin-top: 8px;
      color: var(--ink-soft);
      font-size: 0.9rem;
    }}

    .muted {{
      color: var(--ink-soft);
    }}

    .footer-note {{
      margin-top: 18px;
      color: var(--ink-soft);
      font-size: 0.9rem;
    }}

    .target-highlight {{
      margin-top: 12px;
      padding: 14px 16px;
      border-radius: 16px;
      background: rgba(201, 109, 61, 0.08);
      border: 1px solid rgba(201, 109, 61, 0.14);
    }}

    .target-highlight strong {{
      color: var(--accent);
    }}

    @media (max-width: 960px) {{
      .section-grid {{
        grid-template-columns: 1fr;
      }}

      .hero {{
        padding: 26px 22px 22px;
      }}

      .panel {{
        padding: 18px;
      }}
    }}

    @media (max-width: 640px) {{
      .shell {{
        width: min(1220px, calc(100% - 20px));
        padding-top: 20px;
      }}

      h2 {{
        font-size: 1.35rem;
      }}

      .metric-value {{
        font-size: 1.45rem;
      }}

      .data-table th,
      .data-table td {{
        padding: 10px 8px;
        font-size: 0.84rem;
      }}
    }}
  </style>
</head>
<body>
  <main class="shell">
    <section class="hero">
      <span class="eyebrow">NASA Data Pipeline</span>
      <h1>Exoplanet Biosignature Follow-up Dashboard</h1>
      <p>
        This static dashboard translates the pipeline outputs into a presentation-ready research view.
        It highlights the strongest atmospheric follow-up candidates, summarizes model performance,
        and preserves historical context for a long-running student science project.
      </p>
      <div class="metrics-grid">
        {highlight_cards}
      </div>
    </section>

    <section class="section-grid">
      <div class="stack">
        <section class="panel">
          <h2>Research Framing</h2>
          <p class="lede">
            The ranking emphasizes planets that are small, temperate, transiting, and observationally practical
            for future atmospheric spectroscopy. The score is a follow-up prioritization signal, not a life-detection claim.
          </p>
          <span class="badge">Transparent heuristic score</span>
          <span class="badge">Machine-learning ranking layer</span>
          <span class="badge">Weekly NASA updates</span>
          <span class="badge">SQLite history tracking</span>
        </section>

        <section class="panel">
          <h2>Top Priority Targets</h2>
          <p class="lede">These are the current top-ranked shortlist planets for atmospheric biosignature follow-up planning.</p>
          {_html_table(top_ten, "data-table", leaderboard_numeric)}
        </section>

        <section class="panel">
          <h2>Interactive Shortlist Explorer</h2>
          <p class="lede">
            This table runs entirely inside the browser. It lets a reviewer search the shortlist,
            isolate habitable-zone candidates, and sort by different follow-up priorities without needing a server.
          </p>
          <div class="control-grid">
            <div class="control">
              <label for="search-box">Planet Search</label>
              <input id="search-box" type="search" placeholder="Search by planet or host star" />
            </div>
            <div class="control">
              <label for="hz-filter">Habitable Zone Filter</label>
              <select id="hz-filter">
                <option value="all">All shortlist planets</option>
                <option value="hz">Habitable-zone proxy only</option>
                <option value="non_hz">Outside habitable-zone proxy</option>
              </select>
            </div>
            <div class="control">
              <label for="score-filter">Minimum Score</label>
              <input id="score-filter" type="number" min="0" max="100" step="0.5" value="0" />
            </div>
            <div class="control">
              <label for="sort-select">Sort By</label>
              <select id="sort-select">
                <option value="score_desc">Score: high to low</option>
                <option value="rank_asc">Rank: best to worst</option>
                <option value="distance_asc">Distance: near to far</option>
                <option value="temp_asc">Temperature: cool to warm</option>
                <option value="radius_asc">Radius: small to large</option>
              </select>
            </div>
          </div>
          <div class="inline-meta">
            <span class="pill">Filtered Targets: <span id="filtered-count">0</span></span>
            <span class="pill">Best Visible Match: <span id="best-match">Loading</span></span>
          </div>
          <div id="interactive-target-highlight" class="target-highlight"></div>
          <div id="interactive-table"></div>
        </section>

        <section class="panel">
          <h2>Visualization Gallery</h2>
          <p class="lede">The dashboard reuses the pipeline figures so a reviewer can move from rank tables to pattern recognition quickly.</p>
          <div class="figure-grid">
            {figure_cards}
          </div>
        </section>
      </div>

      <div class="stack">
        <section class="panel">
          <h2>Model Snapshot</h2>
          <p><strong>Selected model:</strong> {escape(str(summary["selected_model"]))}</p>
          <p><strong>Test MAE:</strong> {_fmt_number(summary["test_mae"])}</p>
          <p><strong>Test RMSE:</strong> {_fmt_number(summary["test_rmse"])}</p>
          <p><strong>Cross-validation R²:</strong> {_fmt_number(summary["cv_r2_mean"])}</p>
          <p class="footer-note">
            The machine-learning layer learns the nonlinear structure of the physics-informed heuristic score across the broader transiting small-planet population.
          </p>
        </section>

        <section class="panel">
          <h2>Feature Importance</h2>
          <p class="lede">The most influential variables in the selected model give a compact explanation of what drives the ranking.</p>
          {_html_table(importance_top, "data-table compact-table", importance_numeric)}
        </section>

        <section class="panel">
          <h2>Leaderboard Changes</h2>
          {change_summary_html}
        </section>

        <section class="panel">
          <h2>Run History</h2>
          <p class="lede">This table shows the recent execution history of the pipeline and supports long-term monitoring.</p>
          {_html_table(history_tail, "data-table compact-table", history_numeric)}
        </section>
      </div>
    </section>
  </main>
  <script>
    const shortlistData = {_safe_json(explorer_records)};

    const searchBox = document.getElementById("search-box");
    const hzFilter = document.getElementById("hz-filter");
    const scoreFilter = document.getElementById("score-filter");
    const sortSelect = document.getElementById("sort-select");
    const filteredCount = document.getElementById("filtered-count");
    const bestMatch = document.getElementById("best-match");
    const tableContainer = document.getElementById("interactive-table");
    const highlight = document.getElementById("interactive-target-highlight");

    function renderTable(rows) {{
      if (!rows.length) {{
        tableContainer.innerHTML = '<p class="muted">No shortlist planets match the current filters.</p>';
        highlight.innerHTML = '<strong>No target selected.</strong> Broaden the filters to restore shortlist rows.';
        filteredCount.textContent = '0';
        bestMatch.textContent = 'None';
        return;
      }}

      const headers = [
        'Rank', 'Planet', 'Host', 'Score', 'HZ', 'Radius', 'Temperature', 'Insolation', 'Distance', 'Mag', 'Method'
      ];
      const headerHtml = headers.map((header) => `<th>${{header}}</th>`).join('');
      const bodyHtml = rows.map((row) => `
        <tr>
          <td>${{row.priority_rank}}</td>
          <td>${{row.pl_name}}</td>
          <td>${{row.hostname}}</td>
          <td>${{Number(row.follow_up_priority_score).toFixed(3)}}</td>
          <td>${{row.hz_flag === 1 ? 'Yes' : 'No'}}</td>
          <td>${{Number(row.pl_rade).toFixed(3)}}</td>
          <td>${{Number(row.pl_eqt).toFixed(1)}} K</td>
          <td>${{Number(row.pl_insol).toFixed(3)}}</td>
          <td>${{Number(row.sy_dist).toFixed(3)}} pc</td>
          <td>${{row.preferred_mag == null ? 'NA' : Number(row.preferred_mag).toFixed(3)}}</td>
          <td>${{row.discoverymethod}}</td>
        </tr>
      `).join('');

      tableContainer.innerHTML = `
        <div class="table-scroll">
          <table class="data-table compact-table">
            <thead><tr>${{headerHtml}}</tr></thead>
            <tbody>${{bodyHtml}}</tbody>
          </table>
        </div>
      `;

      const top = rows[0];
      filteredCount.textContent = String(rows.length);
      bestMatch.textContent = top.pl_name;
      highlight.innerHTML = `
        <strong>${{top.pl_name}}</strong> around <strong>${{top.hostname}}</strong> remains the best match under the current filters.
        Its Follow-up Priority Score is <strong>${{Number(top.follow_up_priority_score).toFixed(3)}}</strong>,
        with radius <strong>${{Number(top.pl_rade).toFixed(3)}} R⊕</strong>,
        equilibrium temperature <strong>${{Number(top.pl_eqt).toFixed(1)}} K</strong>,
        and distance <strong>${{Number(top.sy_dist).toFixed(3)}} pc</strong>.
      `;
    }}

    function applyFilters() {{
      const query = searchBox.value.trim().toLowerCase();
      const hzMode = hzFilter.value;
      const minScore = Number(scoreFilter.value || 0);
      const sortMode = sortSelect.value;

      let rows = shortlistData.filter((row) => {{
        const text = `${{row.pl_name}} ${{row.hostname}} ${{row.discoverymethod}}`.toLowerCase();
        const queryOk = !query || text.includes(query);
        const hzOk =
          hzMode === 'all' ||
          (hzMode === 'hz' && row.hz_flag === 1) ||
          (hzMode === 'non_hz' && row.hz_flag !== 1);
        const scoreOk = Number(row.follow_up_priority_score) >= minScore;
        return queryOk && hzOk && scoreOk;
      }});

      const comparators = {{
        score_desc: (a, b) => Number(b.follow_up_priority_score) - Number(a.follow_up_priority_score),
        rank_asc: (a, b) => Number(a.priority_rank) - Number(b.priority_rank),
        distance_asc: (a, b) => Number(a.sy_dist) - Number(b.sy_dist),
        temp_asc: (a, b) => Number(a.pl_eqt) - Number(b.pl_eqt),
        radius_asc: (a, b) => Number(a.pl_rade) - Number(b.pl_rade),
      }};

      rows = rows.slice().sort(comparators[sortMode] || comparators.score_desc);
      renderTable(rows);
    }}

    [searchBox, hzFilter, scoreFilter, sortSelect].forEach((element) => {{
      element.addEventListener('input', applyFilters);
      element.addEventListener('change', applyFilters);
    }});

    applyFilters();
  </script>
</body>
</html>
"""

    with output_path.open("w", encoding="utf-8") as file_handle:
        file_handle.write(html)
