"""Integration tests for the ETL pipeline, CLI, and integrity checks."""

from __future__ import annotations

import zipfile
from pathlib import Path

import openpyxl
import pytest

from enterprise_bi_etl.cli import main as cli_main
from enterprise_bi_etl.config_loader import load_config
from enterprise_bi_etl.excel_io import SheetSpec
from enterprise_bi_etl.pipeline import run_etl_pipeline, validate_referential_integrity


def test_pipeline_synthetic_end_to_end(synthetic_raw_dir: Path, tmp_path: Path) -> None:
    out_xlsx = tmp_path / "out" / "Cleaned_Test.xlsx"
    cfg = load_config(
        raw_dir_override=synthetic_raw_dir,
        output_override=out_xlsx,
    )
    result = run_etl_pipeline(cfg)
    assert result.is_file()

    wb = openpyxl.load_workbook(result, data_only=True)
    try:
        assert len(wb.sheetnames) == 26
        assert "Fact_Food_Orders" in wb.sheetnames
        assert "Audit_Data_Quality_Log" in wb.sheetnames

        # Check Food Orders appended 4 months
        food_rows = list(wb["Fact_Food_Orders"].iter_rows(min_row=2, values_only=True))
        assert len(food_rows) == 4

        # Check Member_Type standardized
        cust_rows = list(wb["Dim_Food_Customer"].iter_rows(min_row=2, values_only=True))
        assert {r[2] for r in cust_rows} == {"Gold", "Regular"}

        # Check Tech City trimmed ('Khora ' -> 'Khora')
        tech_rows = list(wb["Fact_Tech_Sales"].iter_rows(min_row=2, values_only=True))
        assert tech_rows[0][7] == "Khora"

        # Check Mobile Day_Name standardized ('Sat' -> 'Saturday')
        mob_rows = list(wb["Fact_Mobile_Sales"].iter_rows(min_row=2, values_only=True))
        assert mob_rows[0][2] == "Saturday"

        # Check Ad Spend negative flagged
        ad_rows = list(wb["Fact_Ad_Spend_vs_Sales"].iter_rows(min_row=2, values_only=True))
        day21 = [r for r in ad_rows if r[1] == 21][0]
        assert day21[4] is False
        assert day21[3] is None

        # Check EU Population summary row removed
        eu_rows = list(wb["Fact_EU_Population_Change"].iter_rows(min_row=2, values_only=True))
        assert len(eu_rows) == 1
        assert eu_rows[0][0] == "Belgium"

        # Check Congo duplicate flagged in CO2
        co2_rows = list(wb["Fact_CO2_Emissions"].iter_rows(min_row=2, values_only=True))
        congo_flags = [r[5] for r in co2_rows if r[1] == "Congo"]
        assert len(congo_flags) == 2
        assert all("Ambiguous duplicate" in f for f in congo_flags)
    finally:
        wb.close()


def test_referential_integrity_detects_orphan_fk() -> None:
    sheets = {
        "Dim_Date": SheetSpec("Dim_Date", ["Date"], [["2023-01-01"]]),
        "Dim_Food_Customer": SheetSpec("Dim_Food_Customer", ["Customer_ID"], [[1]]),
        "Dim_Restaurant": SheetSpec("Dim_Restaurant", ["Restaurant_ID"], [[211]]),
        "Dim_Food_Item": SheetSpec("Dim_Food_Item", ["Food_Item_Code"], [[2141]]),
        "Fact_Food_Orders": SheetSpec(
            "Fact_Food_Orders",
            ["Order_ID", "Order_Date", "Customer_ID", "Restaurant_ID", "Food_Item_Code"],
            [[1, "2023-01-01", 999, 211, 2141]],
        ),
    }
    with pytest.raises(ValueError, match="Referential integrity failure"):
        validate_referential_integrity(sheets)


def test_cli_with_zip_input(synthetic_raw_dir: Path, tmp_path: Path) -> None:
    zip_file = tmp_path / "input_bundle.zip"
    with zipfile.ZipFile(zip_file, "w") as zf:
        for file_path in synthetic_raw_dir.rglob("*.xlsx"):
            zf.write(file_path, arcname=file_path.relative_to(synthetic_raw_dir))

    out_xlsx = tmp_path / "cli_out.xlsx"
    exit_code = cli_main(["--zip", str(zip_file), "--output", str(out_xlsx)])
    assert exit_code == 0
    assert out_xlsx.is_file()
