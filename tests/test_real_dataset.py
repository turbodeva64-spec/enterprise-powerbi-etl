"""End-to-end validation against the repository's real 19 Excel workbooks."""

from __future__ import annotations

from pathlib import Path

import openpyxl
import pytest

from enterprise_bi_etl.config_loader import load_config
from enterprise_bi_etl.pipeline import run_etl_pipeline

REPO_ROOT = Path(__file__).resolve().parents[1]
REAL_RAW_DIR = REPO_ROOT / "data" / "raw"


@pytest.mark.skipif(not REAL_RAW_DIR.is_dir(), reason="Real data/raw directory not present")
def test_real_dataset_pipeline_counts_and_integrity(tmp_path: Path) -> None:
    out_xlsx = tmp_path / "Cleaned_Real_Check.xlsx"
    cfg = load_config(project_root=REPO_ROOT, output_override=out_xlsx)
    result = run_etl_pipeline(cfg)
    assert result.is_file()

    wb = openpyxl.load_workbook(result, data_only=True, read_only=True)
    try:
        assert len(wb.sheetnames) == 26
        expected_counts = {
            "Dim_Date": 8036,
            "Dim_Country": 194,
            "Dim_India_State": 29,
            "Dim_Food_Item": 23,
            "Dim_Food_Customer": 30,
            "Dim_Restaurant": 6,
            "Fact_Food_Orders": 2746,
            "Dim_Tech_Product": 10,
            "Fact_Tech_Sales": 1000,
            "Fact_Customer_Reviews": 100,
            "Dim_Mobile_Model": 15,
            "Fact_Mobile_Sales": 3835,
            "Dim_Vehicle_Product": 109,
            "Dim_Vehicle_Customer": 92,
            "Fact_Vehicle_Sales": 2823,
            "Dim_Employee": 100,
            "Dim_Sales_Team": 5,
            "Fact_Team_Monthly_Sales": 20,
            "Fact_Ad_Spend_vs_Sales": 100,
            "Fact_KPI_Trend_2023": 12,
            "Fact_Salesman_Gauge": 3,
            "Fact_Biocapacity_Footprint": 177,
            "Fact_CO2_Emissions": 193,
            "Fact_EU_Population_Change": 28,
            "Fact_Global_Plastic_Funnel": 5,
        }
        for sheet, expected_rows in expected_counts.items():
            ws = wb[sheet]
            actual_rows = sum(1 for _ in ws.iter_rows(min_row=2, values_only=True))
            assert actual_rows == expected_rows, (
                f"{sheet}: expected {expected_rows}, got {actual_rows}"
            )
    finally:
        wb.close()
