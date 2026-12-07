"""Unit tests for cleaning, parsing, standardization, and archive security."""

from __future__ import annotations

import datetime
import zipfile
from pathlib import Path

import pytest

from enterprise_bi_etl.cleaners import (
    clean_str,
    parse_date,
    safe_extract_zip,
    safe_float,
    safe_int,
    standardize_country,
    standardize_member_type,
)


def test_parse_date_supported_formats() -> None:
    assert parse_date(datetime.datetime(2023, 4, 1, 12, 30)) == datetime.date(2023, 4, 1)
    assert parse_date(datetime.date(2024, 1, 15)) == datetime.date(2024, 1, 15)
    assert parse_date("2024-04-12") == datetime.date(2024, 4, 12)
    assert parse_date("2/24/2003 0:00") == datetime.date(2003, 2, 24)
    assert parse_date("January 2023") == datetime.date(2023, 1, 1)


@pytest.mark.parametrize("bad_val", [None, "", "   ", "not-a-date", 12345])
def test_parse_date_invalid_raises(bad_val: object) -> None:
    with pytest.raises(ValueError):
        parse_date(bad_val)


def test_standardize_country_and_member() -> None:
    assert standardize_country("USA") == "United States"
    assert standardize_country("UK") == "United Kingdom"
    assert standardize_country("Czech Republic") == "Czechia"
    assert standardize_country("  India ") == "India"
    assert standardize_member_type("G") == "Gold"
    assert standardize_member_type("R") == "Regular"
    assert standardize_member_type("Gold") == "Gold"


def test_numeric_and_string_helpers() -> None:
    assert clean_str("  Khora  ") == "Khora"
    assert clean_str(None, default="N/A") == "N/A"
    assert safe_int("42") == 42
    assert safe_float("10.126") == 10.13
    with pytest.raises(ValueError):
        safe_int(True, "flag")
    with pytest.raises(ValueError):
        safe_float(None, "price")


def test_safe_extract_zip_blocks_path_traversal(tmp_path: Path) -> None:
    evil_zip = tmp_path / "evil.zip"
    with zipfile.ZipFile(evil_zip, "w") as zf:
        zf.writestr("../../outside.txt", "malicious")

    with pytest.raises(ValueError, match="Unsafe ZIP entry"):
        safe_extract_zip(evil_zip, tmp_path / "dest")
