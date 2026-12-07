"""Command-line interface for running the Enterprise Power BI ETL pipeline."""

from __future__ import annotations

import argparse
import logging
import sys
import tempfile
from pathlib import Path

from enterprise_bi_etl.cleaners import safe_extract_zip
from enterprise_bi_etl.config_loader import load_config
from enterprise_bi_etl.pipeline import run_etl_pipeline


def _find_extracted_raw_root(extract_dir: Path) -> Path:
    """Locate the folder containing the raw Excel files inside an extracted ZIP."""
    direct_marker = extract_dir / "All Practice_Notes Files"
    if direct_marker.is_dir():
        return direct_marker
    if (extract_dir / "1 - Practice File 1-To -10-Orders Data").is_dir():
        return extract_dir
    for candidate in extract_dir.rglob("1 - Practice File 1-To -10-Orders Data"):
        if candidate.is_dir():
            return candidate.parent
    return extract_dir


def build_parser() -> argparse.ArgumentParser:
    """Construct the CLI argument parser."""
    parser = argparse.ArgumentParser(
        prog="enterprise-bi-etl",
        description=(
            "Clean and transform multi-domain Excel datasets into a Power BI Star Schema workbook."
        ),
    )
    parser.add_argument(
        "--input-dir",
        type=Path,
        default=None,
        help=(
            "Path to raw Excel directory "
            "(default: config/pipeline_config.yaml -> paths.raw_data_dir)."
        ),
    )
    parser.add_argument(
        "--zip",
        dest="zip_path",
        type=Path,
        default=None,
        help="Optional ZIP archive to extract into a temporary folder and process.",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=None,
        help="Output path for the cleaned Excel workbook.",
    )
    parser.add_argument(
        "--config",
        type=Path,
        default=None,
        help="Path to YAML configuration file.",
    )
    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Enable detailed INFO logging.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    """CLI entrypoint."""
    parser = build_parser()
    args = parser.parse_args(argv)

    logging.basicConfig(
        level=logging.INFO if args.verbose else logging.WARNING,
        format="%(levelname)s: %(message)s",
    )

    project_root = Path(__file__).resolve().parents[2]

    try:
        if args.zip_path is not None:
            with tempfile.TemporaryDirectory(prefix="bi_etl_") as tmp_dir:
                extracted = safe_extract_zip(args.zip_path, Path(tmp_dir))
                raw_dir = _find_extracted_raw_root(extracted)
                cfg = load_config(
                    config_path=args.config,
                    project_root=project_root,
                    raw_dir_override=raw_dir,
                    output_override=args.output,
                )
                out_file = run_etl_pipeline(cfg)
        else:
            cfg = load_config(
                config_path=args.config,
                project_root=project_root,
                raw_dir_override=args.input_dir,
                output_override=args.output,
            )
            out_file = run_etl_pipeline(cfg)
    except Exception as exc:  # pragma: no cover - surfaced cleanly to CLI user
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    print(f"Successfully generated cleaned Power BI workbook: {out_file}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
