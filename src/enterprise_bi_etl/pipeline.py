"""Main ETL pipeline orchestration, conformed dimensions, and integrity validation."""

from __future__ import annotations

import datetime
import logging
from pathlib import Path
from typing import Any

from enterprise_bi_etl.config_loader import PipelineConfig
from enterprise_bi_etl.domains.food_orders import build_food_orders_domain
from enterprise_bi_etl.domains.marketing_sustainability import (
    build_marketing_sustainability_domain,
)
from enterprise_bi_etl.domains.retail_tech_mobile import build_retail_tech_mobile_domain
from enterprise_bi_etl.domains.vehicle_hr import build_vehicle_hr_domain
from enterprise_bi_etl.excel_io import SheetSpec, write_cleaned_workbook

logger = logging.getLogger(__name__)


def build_dim_date(start_date: datetime.date, end_date: datetime.date) -> SheetSpec:
    """Build a continuous conformed calendar dimension between ``start_date`` and ``end_date``."""
    if start_date > end_date:
        raise ValueError(f"start_date ({start_date}) must be <= end_date ({end_date})")

    rows: list[list[Any]] = []
    cur = start_date
    while cur <= end_date:
        quarter = (cur.month - 1) // 3 + 1
        rows.append(
            [
                cur,
                cur.year,
                quarter,
                f"Q{quarter}-{cur.year}",
                cur.month,
                cur.strftime("%B"),
                cur.strftime("%b"),
                cur.strftime("%Y-%m"),
                cur.year * 100 + cur.month,
                cur.day,
                cur.strftime("%A"),
                cur.weekday() + 1,
                cur.weekday() >= 5,
            ]
        )
        cur += datetime.timedelta(days=1)

    return SheetSpec(
        "Dim_Date",
        [
            "Date",
            "Year",
            "Quarter_Num",
            "Quarter_Label",
            "Month_Num",
            "Month_Name",
            "Month_Short",
            "Year_Month",
            "Year_Month_Sort",
            "Day_Num",
            "Day_Name",
            "Day_Of_Week",
            "Is_Weekend",
        ],
        rows,
    )


def validate_referential_integrity(sheets_by_name: dict[str, SheetSpec]) -> None:
    """Verify every foreign key in every fact table resolves to its target dimension key."""
    checks = [
        ("Fact_Food_Orders", 1, "Dim_Date", 0),
        ("Fact_Food_Orders", 2, "Dim_Food_Customer", 0),
        ("Fact_Food_Orders", 3, "Dim_Restaurant", 0),
        ("Fact_Food_Orders", 4, "Dim_Food_Item", 0),
        ("Fact_Tech_Sales", 1, "Dim_Tech_Product", 0),
        ("Fact_Tech_Sales", 5, "Dim_Date", 0),
        ("Fact_Tech_Sales", 8, "Dim_India_State", 0),
        ("Fact_Customer_Reviews", 2, "Dim_Date", 0),
        ("Fact_Customer_Reviews", 5, "Dim_India_State", 0),
        ("Fact_Mobile_Sales", 1, "Dim_Date", 0),
        ("Fact_Mobile_Sales", 4, "Dim_Mobile_Model", 0),
        ("Fact_Vehicle_Sales", 3, "Dim_Date", 0),
        ("Fact_Vehicle_Sales", 5, "Dim_Vehicle_Product", 0),
        ("Fact_Vehicle_Sales", 6, "Dim_Vehicle_Customer", 0),
        ("Fact_Vehicle_Sales", 7, "Dim_Country", 0),
        ("Fact_Team_Monthly_Sales", 0, "Dim_Sales_Team", 0),
        ("Fact_Team_Monthly_Sales", 2, "Dim_Date", 0),
        ("Fact_KPI_Trend_2023", 1, "Dim_Date", 0),
        ("Fact_Biocapacity_Footprint", 0, "Dim_Country", 0),
        ("Fact_CO2_Emissions", 1, "Dim_Country", 0),
        ("Fact_EU_Population_Change", 0, "Dim_Country", 0),
    ]

    for fact_name, fk_idx, dim_name, pk_idx in checks:
        fact_rows = sheets_by_name[fact_name].rows
        dim_keys = {row[pk_idx] for row in sheets_by_name[dim_name].rows}
        missing = {row[fk_idx] for row in fact_rows if row[fk_idx] not in dim_keys}
        if missing:
            sample = sorted(str(x) for x in list(missing)[:5])
            raise ValueError(
                f"Referential integrity failure: {fact_name}[col {fk_idx}] -> "
                f"{dim_name}[col {pk_idx}] has {len(missing)} orphan keys: {sample}"
            )


def run_etl_pipeline(config: PipelineConfig) -> Path:
    """Execute the full multi-domain ETL pipeline and write the cleaned Excel workbook."""
    if not config.raw_data_dir.is_dir():
        raise FileNotFoundError(f"Raw data directory does not exist: {config.raw_data_dir}")

    logger.info("Reading raw workbooks from %s", config.raw_data_dir)
    food_sheets, food_audit = build_food_orders_domain(config)
    retail_sheets, retail_audit, india_states = build_retail_tech_mobile_domain(config)
    veh_hr_sheets, veh_hr_audit, veh_countries = build_vehicle_hr_domain(config)
    mkt_sheets, mkt_audit, country_regions, country_sets = build_marketing_sustainability_domain(
        config
    )

    for c_std, region in config.vehicle_country_regions.items():
        country_regions.setdefault(c_std, region)

    dim_date = build_dim_date(config.start_date, config.end_date)
    dim_country = SheetSpec(
        "Dim_Country",
        [
            "Country_Standard",
            "Region",
            "In_Biocapacity",
            "In_CO2_Emissions",
            "In_EU_Population",
            "In_Vehicle_Sales",
        ],
        [
            [
                c_std,
                country_regions[c_std],
                c_std in country_sets["bio"],
                c_std in country_sets["co2"],
                c_std in country_sets["eu"],
                c_std in veh_countries,
            ]
            for c_std in sorted(country_regions.keys())
        ],
    )
    dim_india_state = SheetSpec(
        "Dim_India_State",
        ["State", "Country"],
        [[st, "India"] for st in india_states],
    )

    exclusion_audit = [
        [
            "1 - Introduction of Power BI.pdf",
            "(Excluded PDF)",
            0,
            0,
            "Excluded",
            "Reference Power BI PDF excluded from dataset",
        ],
        [
            "Shortucts - Power BI Frequently use keyboard shortcuts.pdf",
            "(Excluded PDF)",
            0,
            0,
            "Excluded",
            "Reference Power BI shortcuts PDF excluded from dataset",
        ],
        [
            "30 - Project - All Practice files/MS_Dashboard -.pbix & 9 images",
            "(Excluded Assets)",
            0,
            0,
            "Excluded",
            "Pre-built PBIX and UI icons excluded from tabular dataset",
        ],
    ]
    audit_sheet = SheetSpec(
        "Audit_Data_Quality_Log",
        ["Source_Workbook_Sheet", "Target_Table", "Raw_Rows", "Clean_Rows", "Action", "Details"],
        food_audit + retail_audit + veh_hr_audit + mkt_audit + exclusion_audit,
    )

    all_sheets = [
        dim_date,
        dim_country,
        dim_india_state,
        *food_sheets,
        *retail_sheets,
        *veh_hr_sheets,
        *mkt_sheets,
        audit_sheet,
    ]
    sheets_by_name = {s.name: s for s in all_sheets}
    validate_referential_integrity(sheets_by_name)
    logger.info("Validated all 21 Star/Galaxy Schema foreign key relationships")

    out_path = write_cleaned_workbook(config.output_workbook, all_sheets)
    logger.info("Wrote %d sheets to %s", len(all_sheets), out_path)
    return out_path
