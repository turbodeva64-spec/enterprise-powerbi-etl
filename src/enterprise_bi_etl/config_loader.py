"""Configuration loader supporting YAML config and environment overrides."""

from __future__ import annotations

import datetime
import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

from enterprise_bi_etl.cleaners import DEFAULT_COUNTRY_MAP, DEFAULT_MEMBER_MAP

DEFAULT_VEHICLE_REGIONS: dict[str, str] = {
    "Australia": "OCEANIA",
    "Austria": "EUROPE",
    "Belgium": "EUROPE",
    "Canada": "AMERICAS",
    "Denmark": "EUROPE",
    "Finland": "EUROPE",
    "France": "EUROPE",
    "Germany": "EUROPE",
    "Ireland": "EUROPE",
    "Italy": "EUROPE",
    "Japan": "ASIA",
    "Norway": "EUROPE",
    "Philippines": "ASIA",
    "Singapore": "ASIA",
    "Spain": "EUROPE",
    "Sweden": "EUROPE",
    "Switzerland": "EUROPE",
    "United Kingdom": "EUROPE",
    "United States": "AMERICAS",
}


@dataclass(frozen=True)
class PipelineConfig:
    """Resolved runtime configuration for the ETL pipeline."""

    raw_data_dir: Path
    output_workbook: Path
    start_date: datetime.date = datetime.date(2003, 1, 1)
    end_date: datetime.date = datetime.date(2024, 12, 31)
    hr_reference_date: datetime.date = datetime.date(2024, 12, 31)
    member_types: dict[str, str] = field(default_factory=lambda: dict(DEFAULT_MEMBER_MAP))
    countries: dict[str, str] = field(default_factory=lambda: dict(DEFAULT_COUNTRY_MAP))
    vehicle_country_regions: dict[str, str] = field(
        default_factory=lambda: dict(DEFAULT_VEHICLE_REGIONS)
    )


def _resolve_path(path_value: str | Path, base_dir: Path) -> Path:
    path = Path(path_value)
    return path if path.is_absolute() else (base_dir / path).resolve()


def load_config(
    config_path: Path | None = None,
    project_root: Path | None = None,
    raw_dir_override: Path | None = None,
    output_override: Path | None = None,
) -> PipelineConfig:
    """Load YAML pipeline configuration with environment and CLI overrides."""
    root = (project_root or Path.cwd()).resolve()
    env_cfg = os.getenv("BI_CONFIG_PATH")
    resolved_cfg = config_path or (
        Path(env_cfg) if env_cfg else root / "config" / "pipeline_config.yaml"
    )

    raw_yaml: dict[str, Any] = {}
    if resolved_cfg.is_file():
        with resolved_cfg.open("r", encoding="utf-8") as fh:
            raw_yaml = yaml.safe_load(fh) or {}

    paths_cfg = raw_yaml.get("paths", {})
    cal_cfg = raw_yaml.get("calendar", {})
    std_cfg = raw_yaml.get("standardization", {})

    raw_dir = raw_dir_override or _resolve_path(
        os.getenv("BI_RAW_DIR", paths_cfg.get("raw_data_dir", "data/raw")),
        root,
    )
    out_xlsx = output_override or _resolve_path(
        os.getenv(
            "BI_OUTPUT_XLSX",
            paths_cfg.get("output_workbook", "data/processed/Cleaned_PowerBI_Dataset.xlsx"),
        ),
        root,
    )

    return PipelineConfig(
        raw_data_dir=raw_dir,
        output_workbook=out_xlsx,
        start_date=datetime.date.fromisoformat(str(cal_cfg.get("start_date", "2003-01-01"))),
        end_date=datetime.date.fromisoformat(str(cal_cfg.get("end_date", "2024-12-31"))),
        hr_reference_date=datetime.date.fromisoformat(
            str(cal_cfg.get("hr_reference_date", "2024-12-31"))
        ),
        member_types=dict(std_cfg.get("member_types", DEFAULT_MEMBER_MAP)),
        countries=dict(std_cfg.get("countries", DEFAULT_COUNTRY_MAP)),
        vehicle_country_regions=dict(
            std_cfg.get("vehicle_country_regions", DEFAULT_VEHICLE_REGIONS)
        ),
    )
