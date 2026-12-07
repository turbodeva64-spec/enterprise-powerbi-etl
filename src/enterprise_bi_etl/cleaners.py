"""Pure data-cleaning, parsing, standardization, and archive-safety utilities."""

from __future__ import annotations

import datetime
import zipfile
from pathlib import Path
from typing import Any, Mapping

DEFAULT_COUNTRY_MAP: dict[str, str] = {
    "USA": "United States",
    "United States of America": "United States",
    "UK": "United Kingdom",
    "Czech Republic": "Czechia",
    "Islamic Republic of Iran": "Iran",
    "Lao People's Democratic Republic": "Laos",
    "Lao": "Laos",
    "Libyan Arab Jamahiriya": "Libya",
    "Macedonia TFYR": "North Macedonia",
    "Tanzania, United Republic of": "Tanzania",
    "Viet Nam": "Vietnam",
    "Russian Federation": "Russia",
    "Korea, Republic of": "South Korea",
    "Korea, Democratic People's Republic of": "North Korea",
    "Syrian Arab Republic": "Syria",
    "Venezuela, Bolivarian Republic of": "Venezuela",
    "Bolivia, Plurinational State of": "Bolivia",
    "Moldova, Republic of": "Moldova",
    "Congo, Democratic Republic of the": "Democratic Republic of Congo",
    "Palestine, State of": "Palestine",
}

DEFAULT_MEMBER_MAP: dict[str, str] = {
    "G": "Gold",
    "R": "Regular",
    "Gold": "Gold",
    "Regular": "Regular",
}

_DATE_FORMATS = ("%Y-%m-%d", "%m/%d/%Y %H:%M", "%m/%d/%Y", "%d-%m-%Y", "%B %Y")


def clean_str(val: Any, default: str = "") -> str:
    """Return a trimmed string, or ``default`` when ``val`` is None or blank."""
    if val is None:
        return default
    text = str(val).strip()
    return text if text else default


def safe_int(val: Any, field_name: str = "value") -> int:
    """Convert ``val`` to int with a descriptive error on failure."""
    if val is None or isinstance(val, bool):
        raise ValueError(f"Expected integer for {field_name}, got {val!r}")
    try:
        return int(val)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"Invalid integer for {field_name}: {val!r}") from exc


def safe_float(val: Any, field_name: str = "value", ndigits: int = 2) -> float:
    """Convert ``val`` to rounded float with a descriptive error on failure."""
    if val is None or isinstance(val, bool):
        raise ValueError(f"Expected number for {field_name}, got {val!r}")
    try:
        return round(float(val), ndigits)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"Invalid float for {field_name}: {val!r}") from exc


def parse_date(val: Any) -> datetime.date:
    """Parse Excel datetime, date, or supported string formats into ``datetime.date``."""
    if isinstance(val, datetime.datetime):
        return val.date()
    if isinstance(val, datetime.date):
        return val
    if val is None:
        raise ValueError("Cannot parse None as a date")
    text = str(val).strip()
    if not text:
        raise ValueError("Cannot parse empty string as a date")
    for fmt in _DATE_FORMATS:
        try:
            return datetime.datetime.strptime(text, fmt).date()
        except ValueError:
            continue
    raise ValueError(f"Unparseable date value: {val!r}")


def standardize_country(name: Any, country_map: Mapping[str, str] | None = None) -> str:
    """Map country synonyms and abbreviations to a canonical country name."""
    cleaned = clean_str(name)
    if not cleaned:
        raise ValueError("Country name cannot be empty")
    mapping = country_map if country_map is not None else DEFAULT_COUNTRY_MAP
    return mapping.get(cleaned, cleaned)


def standardize_member_type(val: Any, member_map: Mapping[str, str] | None = None) -> str:
    """Normalize customer loyalty abbreviations ('G'/'R') to full labels."""
    cleaned = clean_str(val)
    if not cleaned:
        raise ValueError("Member type cannot be empty")
    mapping = member_map if member_map is not None else DEFAULT_MEMBER_MAP
    return mapping.get(cleaned, cleaned)


def safe_extract_zip(zip_path: Path, dest_dir: Path) -> Path:
    """Extract a ZIP archive safely, blocking Zip-Slip path traversal."""
    if not zip_path.is_file():
        raise FileNotFoundError(f"ZIP archive not found: {zip_path}")
    dest_resolved = dest_dir.resolve()
    dest_resolved.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(zip_path, "r") as zf:
        for member in zf.infolist():
            target = (dest_resolved / member.filename).resolve()
            if not str(target).startswith(str(dest_resolved)):
                raise ValueError(f"Unsafe ZIP entry path detected: {member.filename}")
        zf.extractall(dest_resolved)
    return dest_resolved
