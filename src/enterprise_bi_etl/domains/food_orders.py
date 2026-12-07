"""ETL domain builder for Food Delivery Orders (Jan-Apr 2023)."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from enterprise_bi_etl.cleaners import (
    clean_str,
    parse_date,
    safe_int,
    standardize_member_type,
)
from enterprise_bi_etl.config_loader import PipelineConfig
from enterprise_bi_etl.excel_io import SheetSpec, read_excel_sheet

ORDERS_SUBDIR = Path("1 - Practice File 1-To -10-Orders Data")

MONTHLY_ORDER_FILES = (
    ("January_23.xlsx", "January_Sales_2023", "2023-01 (January)"),
    ("February_23.xlsx", "February_Sales_2023", "2023-02 (February)"),
    ("March_2023.xlsx", "March_Sales_2023", "2023-03 (March)"),
    ("April_23.xlsx", "April_Sales_2023", "2023-04 (April)"),
)


def build_food_orders_domain(
    config: PipelineConfig,
) -> tuple[list[SheetSpec], list[list[Any]]]:
    """Append monthly order sheets and clean Food, Customer, and Restaurant dimensions."""
    raw_dir = config.raw_data_dir
    fact_orders: list[list[Any]] = []
    seen_order_ids: set[int] = set()
    audit_rows: list[list[Any]] = []

    for filename, sheet_name, month_label in MONTHLY_ORDER_FILES:
        _, rows = read_excel_sheet(raw_dir, ORDERS_SUBDIR / filename, sheet_name)
        loaded_count = 0
        for row in rows:
            order_id = safe_int(row[0], "order_id")
            if order_id in seen_order_ids:
                continue
            seen_order_ids.add(order_id)
            fact_orders.append(
                [
                    order_id,
                    parse_date(row[1]),
                    safe_int(row[2], "customer_id"),
                    safe_int(row[3], "Resturant_ID"),
                    safe_int(row[4], "Fooditem"),
                    safe_int(row[5], "quantity"),
                    clean_str(row[6]),
                    clean_str(row[7]),
                    month_label,
                ]
            )
            loaded_count += 1

        audit_rows.append(
            [
                f"{filename} ({sheet_name})",
                "Fact_Food_Orders",
                len(rows),
                loaded_count,
                "Appended",
                "Appended into unified Fact_Food_Orders; standardized column names and types",
            ]
        )

    _, food_raw = read_excel_sheet(raw_dir, ORDERS_SUBDIR / "Other_Data.xlsx", "Food_Details")
    dim_food = [[safe_int(r[0], "ItemCode"), clean_str(r[1]), clean_str(r[2])] for r in food_raw]
    audit_rows.append(
        [
            "Other_Data.xlsx (Food_Details)",
            "Dim_Food_Item",
            len(food_raw),
            len(dim_food),
            "Loaded",
            "Renamed columns to Food_Item_Code, Food_Name, Food_Category",
        ]
    )

    _, cust_raw = read_excel_sheet(raw_dir, ORDERS_SUBDIR / "Other_Data.xlsx", "Customer Details")
    dim_customer = [
        [
            safe_int(r[0], "customer_id"),
            clean_str(r[1]),
            standardize_member_type(r[2], config.member_types),
        ]
        for r in cust_raw
    ]
    audit_rows.append(
        [
            "Other_Data.xlsx (Customer Details)",
            "Dim_Food_Customer",
            len(cust_raw),
            len(dim_customer),
            "Cleaned",
            "Standardized Member_Type abbreviations ('G'->'Gold', 'R'->'Regular')",
        ]
    )

    _, rest_raw = read_excel_sheet(raw_dir, ORDERS_SUBDIR / "Other_Data.xlsx", "Resturant_Details")
    dim_restaurant = [
        [safe_int(r[0], "Resturant_Code"), clean_str(r[1]), clean_str(r[2])] for r in rest_raw
    ]
    audit_rows.append(
        [
            "Other_Data.xlsx (Resturant_Details)",
            "Dim_Restaurant",
            len(rest_raw),
            len(dim_restaurant),
            "Cleaned",
            "Fixed typo 'Resturant' -> 'Restaurant'; standardized column names",
        ]
    )

    sheets = [
        SheetSpec("Dim_Food_Item", ["Food_Item_Code", "Food_Name", "Food_Category"], dim_food),
        SheetSpec(
            "Dim_Food_Customer", ["Customer_ID", "Customer_Name", "Member_Type"], dim_customer
        ),
        SheetSpec(
            "Dim_Restaurant", ["Restaurant_ID", "Restaurant_Name", "Cuisine_Type"], dim_restaurant
        ),
        SheetSpec(
            "Fact_Food_Orders",
            [
                "Order_ID",
                "Order_Date",
                "Customer_ID",
                "Restaurant_ID",
                "Food_Item_Code",
                "Quantity",
                "Delivery_Status",
                "Payment_Method",
                "Source_Month",
            ],
            fact_orders,
        ),
    ]
    return sheets, audit_rows
