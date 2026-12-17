"""Command-line entry point for the exoplanet prioritization workflow."""

from __future__ import annotations

import argparse
import json

from .pipeline import run_pipeline


def build_parser() -> argparse.ArgumentParser:
    """Create the command-line interface definition."""
    parser = argparse.ArgumentParser(
        description="Prioritize exoplanets for atmospheric biosignature follow-up.",
    )
    parser.add_argument(
        "--config",
        default=None,
        help="Optional path to a custom YAML configuration file.",
    )
    parser.add_argument(
        "--skip-plots",
        action="store_true",
        help="Skip PNG figure generation if you only need CSV outputs.",
    )
    return parser


def main() -> None:
    """Parse CLI arguments, run the pipeline, and print a JSON summary."""
    parser = build_parser()
    args = parser.parse_args()
    summary = run_pipeline(config_path=args.config, skip_plots=args.skip_plots)
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
