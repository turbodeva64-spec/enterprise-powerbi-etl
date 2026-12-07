"""ETL domain builder for Tech Store Sales, Customer Reviews, and Mobile Sales."""

from __future__ import annotations

import datetime
from pathlib import Path
from typing import Any

from enterprise_bi_etl.cleaners import clean_str, parse_date, safe_float, safe_int
from enterprise_bi_etl.config_loader import PipelineConfig
from enterprise_bi_etl.excel_io import SheetSpec, read_excel_sheet


def build_retail_tech_mobile_domain(
    config: PipelineConfig,
) -> tuple[list[SheetSpec], list[list[Any]], list[str]]:
    """Build Tech Store, Customer Reviews, Mobile Sales tables and shared Indian states."""
    raw_dir = config.raw_data_dir
    audit_rows: list[list[Any]] = []

    # 1. Tech Store Sales (27 To 28 is authoritative; 29-DAX is an identical subset without City)
    _, tech_raw = read_excel_sheet(
        raw_dir,
        "27 To 28 - Tech_Products_Sales_Data.xlsx",
        "TechyStore Sales_Data",
    )
    dup_tech_path = raw_dir / "29-DAX - Tech_Products_Sales_Data.xlsx"
    dup_tech_rows = 0
    if dup_tech_path.is_file():
        _, dup_raw = read_excel_sheet(
            raw_dir,
            "29-DAX - Tech_Products_Sales_Data.xlsx",
            "SalesData",
        )
        dup_tech_rows = len(dup_raw)

    product_names = sorted({clean_str(r[1]) for r in tech_raw})
    prod_id_map = {name: f"TP{idx:02d}" for idx, name in enumerate(product_names, start=1)}
    dim_tech_product = [[pid, pname] for pname, pid in prod_id_map.items()]

    fact_tech_sales: list[list[Any]] = []
    for row in tech_raw:
        pname = clean_str(row[1])
        fact_tech_sales.append(
            [
                clean_str(row[0]),
                prod_id_map[pname],
                pname,
                safe_int(row[2], "Quantity"),
                safe_int(row[3], "Unit Price (INR)"),
                parse_date(row[4]),
                clean_str(row[5]),
                clean_str(row[6]),
                clean_str(row[7]),
                clean_str(row[8]),
                clean_str(row[9]),
                clean_str(row[10]),
                safe_int(row[11], "Total Sale (INR)"),
            ]
        )

    audit_rows.append(
        [
            "27 To 28 - Tech_Products_Sales_Data.xlsx",
            "Fact_Tech_Sales + Dim_Tech_Product",
            len(tech_raw),
            len(fact_tech_sales),
            "Cleaned & Modeled",
            "Trimmed trailing spaces on City ('Khora '); parsed Sales_Date; split Dim_Tech_Product",
        ]
    )
    if dup_tech_rows:
        audit_rows.append(
            [
                "29-DAX - Tech_Products_Sales_Data.xlsx",
                "(Excluded Duplicate)",
                dup_tech_rows,
                0,
                "Excluded",
                (
                    "Identical to 27 To 28 (minus City); "
                    "excluded to prevent 2x revenue double-counting"
                ),
            ]
        )

    # 2. Customer Reviews
    _, rev_raw = read_excel_sheet(raw_dir, "29-DAX - 2 - Customer Reviews.xlsx", "Sheet1")
    fact_reviews: list[list[Any]] = []
    for row in rev_raw:
        pts = safe_int(row[3], "Review Points") if row[3] is not None else None
        fact_reviews.append(
            [
                safe_int(row[0], "Customer ID"),
                clean_str(row[1]),
                parse_date(row[2]),
                pts,
                pts is not None,
                clean_str(row[4]),
                bool(row[5]),
            ]
        )
    audit_rows.append(
        [
            "29-DAX - 2 - Customer Reviews.xlsx",
            "Fact_Customer_Reviews",
            len(rev_raw),
            len(fact_reviews),
            "Cleaned",
            (
                "Preserved null Review_Points cleanly; added Has_Rating flag; "
                "linked to Dim_Date & Dim_India_State"
            ),
        ]
    )

    # 3. Mobile Sales
    _, mob_raw = read_excel_sheet(
        raw_dir,
        Path("30 - Project - All Practice files") / "Day - 30 - Mobile Sales Data.xlsx",
        "Sheet1",
    )
    model_brand_map: dict[str, str] = {}
    fact_mobile: list[list[Any]] = []
    for row in mob_raw:
        sale_dt = datetime.date(
            safe_int(row[3], "Year"),
            safe_int(row[2], "Month"),
            safe_int(row[1], "Day"),
        )
        brand = clean_str(row[5])
        model = clean_str(row[13])
        if model in model_brand_map and model_brand_map[model] != brand:
            raise ValueError(
                f"Model {model!r} maps to multiple brands: {model_brand_map[model]!r} vs {brand!r}"
            )
        model_brand_map[model] = brand
        units = safe_int(row[6], "Units Sold")
        ppu = safe_float(row[7], "Price Per Unit")
        fact_mobile.append(
            [
                safe_int(row[0], "Transaction ID"),
                sale_dt,
                sale_dt.strftime("%A"),
                brand,
                model,
                units,
                ppu,
                round(units * ppu, 2),
                clean_str(row[8]),
                safe_int(row[9], "Customer Age"),
                clean_str(row[10]),
                clean_str(row[11]),
                safe_int(row[12], "Customer Ratings"),
            ]
        )

    dim_mobile_model = [[model, brand] for model, brand in sorted(model_brand_map.items())]
    audit_rows.append(
        [
            "Day - 30 - Mobile Sales Data.xlsx",
            "Fact_Mobile_Sales + Dim_Mobile_Model",
            len(mob_raw),
            len(fact_mobile),
            "Cleaned & Modeled",
            (
                "Built Sale_Date from Year/Month/Day; standardized abbreviated Day_Name; "
                "split Dim_Mobile_Model"
            ),
        ]
    )

    india_states = sorted({r[8] for r in fact_tech_sales} | {r[5] for r in fact_reviews})
    sheets = [
        SheetSpec("Dim_Tech_Product", ["Product_ID", "Product_Name"], dim_tech_product),
        SheetSpec(
            "Fact_Tech_Sales",
            [
                "Transaction_ID",
                "Product_ID",
                "Product_Name",
                "Quantity",
                "Unit_Price_INR",
                "Sales_Date",
                "Customer_Name",
                "City",
                "State",
                "Country",
                "Sales_Channel",
                "Payment_Type",
                "Total_Sale_INR",
            ],
            fact_tech_sales,
        ),
        SheetSpec(
            "Fact_Customer_Reviews",
            [
                "Customer_ID",
                "Customer_Name",
                "Review_Date",
                "Review_Points",
                "Has_Rating",
                "State",
                "Review_Status",
            ],
            fact_reviews,
        ),
        SheetSpec("Dim_Mobile_Model", ["Mobile_Model", "Brand"], dim_mobile_model),
        SheetSpec(
            "Fact_Mobile_Sales",
            [
                "Transaction_ID",
                "Sale_Date",
                "Day_Name",
                "Brand",
                "Mobile_Model",
                "Units_Sold",
                "Price_Per_Unit_INR",
                "Total_Revenue_INR",
                "Customer_Name",
                "Customer_Age",
                "City",
                "Payment_Method",
                "Customer_Ratings",
            ],
            fact_mobile,
        ),
    ]
    return sheets, audit_rows, india_states
