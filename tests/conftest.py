"""Synthetic multi-workbook fixture mimicking all 19 source Excel workbooks."""

from __future__ import annotations

import datetime
from pathlib import Path

import openpyxl
import pytest


def _write_xlsx(path: Path, sheets: dict[str, list[list[object]]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    wb = openpyxl.Workbook()
    wb.remove(wb.active)
    for name, rows in sheets.items():
        ws = wb.create_sheet(title=name)
        for row in rows:
            ws.append(row)
    wb.save(path)


@pytest.fixture()
def synthetic_raw_dir(tmp_path: Path) -> Path:
    """Create a minimal but complete synthetic raw Excel directory with realistic dirty cases."""
    raw = tmp_path / "raw"
    orders_dir = raw / "1 - Practice File 1-To -10-Orders Data"

    _write_xlsx(
        orders_dir / "January_23.xlsx",
        {
            "January_Sales_2023": [
                [
                    "order_id",
                    "orderDate",
                    "customer_id",
                    "Resturant_ID",
                    "Fooditem",
                    "quantity",
                    "deliver_status",
                    "payment_method",
                ],
                [254001, datetime.datetime(2023, 1, 1), 1, 211, 2141, 4, "Delivered", "UPI"],
            ]
        },
    )
    _write_xlsx(
        orders_dir / "February_23.xlsx",
        {
            "February_Sales_2023": [
                [
                    "order_id",
                    "orderDate",
                    "customer_id",
                    "Resturant_ID",
                    "Fooditem",
                    "quantity",
                    "deliver_status",
                    "payment_method",
                ],
                [254627, datetime.datetime(2023, 2, 1), 2, 212, 2142, 5, "Cancelled", "COD"],
            ]
        },
    )
    _write_xlsx(
        orders_dir / "March_2023.xlsx",
        {
            "March_Sales_2023": [
                [
                    "order_id",
                    "orderDate",
                    "customer_id",
                    "Resturant_ID",
                    "Fooditem",
                    "quantity",
                    "deliver_status",
                    "payment_method",
                ],
                [255419, datetime.datetime(2023, 3, 1), 1, 211, 2141, 2, "Delivered", "Card"],
            ]
        },
    )
    _write_xlsx(
        orders_dir / "April_23.xlsx",
        {
            "April_Sales_2023": [
                [
                    "order_id",
                    "orderDate",
                    "customer_id",
                    "Resturant_ID",
                    "Fooditem",
                    "quantity",
                    "deliver_status",
                    "payment_method",
                ],
                [256184, datetime.datetime(2023, 4, 1), 2, 212, 2142, 3, "Delivered", "UPI"],
            ]
        },
    )
    _write_xlsx(
        orders_dir / "Other_Data.xlsx",
        {
            "Food_Details": [
                ["ItemCode", "Food Name", "Food_Type"],
                [2141, "Masala Dosa", "Breakfast"],
                [2142, "Butter Chicken", "Main Course"],
            ],
            "Customer Details": [
                ["customer_id", "customer_name", "member_Type"],
                [1, "Sai Naidu", "G"],
                [2, "Rituraj Desai", "R"],
            ],
            "Resturant_Details": [
                ["Resturant_Code", "Resturant_Name", "Resturant_type"],
                [211, "Saravana Bhavan", "North Indian"],
                [212, "Bukhara", "North Indian"],
            ],
        },
    )

    _write_xlsx(
        raw / "27 To 28 - Tech_Products_Sales_Data.xlsx",
        {
            "TechyStore Sales_Data": [
                [
                    "Transaction ID",
                    "Product",
                    "Quantity",
                    "Unit Price (INR)",
                    "Sales Date",
                    "Customer Name",
                    "City",
                    "State",
                    "Country",
                    "Sales Channel",
                    "Payment Type",
                    "Total Sale (INR)",
                ],
                [
                    "TX0001",
                    "Smartwatch",
                    2,
                    5000,
                    "2024-04-12",
                    "Vivaan Sastry",
                    "Khora ",
                    "Telangana",
                    "India",
                    "Store",
                    "UPI",
                    10000,
                ],
            ]
        },
    )
    _write_xlsx(
        raw / "29-DAX - Tech_Products_Sales_Data.xlsx",
        {
            "SalesData": [
                [
                    "Transaction ID",
                    "Product",
                    "Quantity",
                    "Unit Price (INR)",
                    "Date",
                    "Customer Name",
                    "State",
                    "Country",
                    "Sales Channel",
                    "Payment Type",
                    "Sales",
                ],
                [
                    "TX0001",
                    "Smartwatch",
                    2,
                    5000,
                    "2024-04-12",
                    "Vivaan Sastry",
                    "Telangana",
                    "India",
                    "Store",
                    "UPI",
                    10000,
                ],
            ]
        },
    )
    _write_xlsx(
        raw / "29-DAX - 2 - Customer Reviews.xlsx",
        {
            "Sheet1": [
                [
                    "Customer ID",
                    "Customer Name",
                    "Review Date",
                    "Review Points",
                    "State",
                    "Review Status",
                ],
                [1001, "Aarav Kumar", datetime.datetime(2023, 1, 1), None, "Delhi", False],
                [1002, "Vihaan Singh", datetime.datetime(2023, 1, 2), 8, "Telangana", True],
            ]
        },
    )
    _write_xlsx(
        raw / "30 - Project - All Practice files" / "Day - 30 - Mobile Sales Data.xlsx",
        {
            "Sheet1": [
                [
                    "Transaction ID",
                    "Day",
                    "Month",
                    "Year",
                    "Day Name",
                    "Brand",
                    "Units Sold",
                    "Price Per Unit",
                    "Customer Name",
                    "Customer Age",
                    "City",
                    "Payment Method",
                    "Customer Ratings",
                    "Mobile Model",
                ],
                [
                    1,
                    9,
                    10,
                    2021,
                    "Sat",
                    "Xiaomi",
                    2,
                    10000.5,
                    "Lalita Ahuja",
                    38,
                    "Delhi",
                    "UPI",
                    5,
                    "Redmi Note 10",
                ],
            ]
        },
    )
    _write_xlsx(
        raw / "23-24 Parts - Vehicle Product Sales Data - Copy.xlsx",
        {
            "Sales_Data1": [
                [
                    "ORDERNUMBER",
                    "QUANTITYORDERED",
                    "PRICEEACH",
                    "ORDERLINENUMBER",
                    "ORDERDATE",
                    "STATUS",
                    "QTR_ID",
                    "MONTH_ID",
                    "YEAR_ID",
                    "PRODUCTLINE",
                    "PRODUCTCODE",
                    "CUSTOMERNAME",
                    "ADDRESSLINE1",
                    "ADDRESSLINE2",
                    "CITY",
                    "STATE",
                    "POSTALCODE",
                    "COUNTRY",
                    "TERRITORY",
                    "CONTACTLASTNAME",
                    "CONTACTFIRSTNAME",
                    "DEALSIZE",
                ],
                [
                    10107,
                    10,
                    95.5,
                    1,
                    "2/24/2003 0:00",
                    "Shipped",
                    1,
                    2,
                    2003,
                    "Motorcycles",
                    "S10_1678",
                    "Land of Toys Inc.",
                    "897 Long Ave",
                    None,
                    "NYC",
                    None,
                    10022,
                    "USA",
                    "NA",
                    "Yu",
                    "Kwai",
                    "Small",
                ],
                [
                    10108,
                    5,
                    100,
                    2,
                    datetime.datetime(2004, 11, 5),
                    "Shipped",
                    4,
                    11,
                    2004,
                    "Classic Cars",
                    "S10_1949",
                    "UK Motors",
                    "10 Bond St",
                    "Suite 2",
                    "London",
                    None,
                    "WX3 6FW",
                    "UK",
                    "EMEA",
                    "Smith",
                    "Jane",
                    "Medium",
                ],
            ]
        },
    )
    _write_xlsx(
        raw / "26 - Date Formula_s -Employee_Data.xlsx",
        {
            "Employee_Data": [
                [
                    "Employee Id",
                    "Employee Name",
                    "Date of Birth",
                    "Date of Joining",
                    "Gender",
                    "Designation",
                    "Department",
                    "Annual CTC (INR)",
                    "Performance Ratings",
                ],
                [
                    "EMP0001",
                    "Amani Toor",
                    "1997-10-22",
                    "2021-11-07",
                    "Other",
                    "Analyst",
                    "Finance",
                    600000,
                    4,
                ],
            ]
        },
    )
    _write_xlsx(
        raw / "22 - Data for New Slicer.xlsx",
        {
            "sales_team": [
                ["emp_code", "image_location", "employee_name", "desgination"],
                ["er1001", "https://example.com/img1.png", "Bhushan Bhere", "Manager"],
            ],
            "sales_data": [
                ["emp_code", "month", "quantity", "sales"],
                ["er1001", "Jan", 100, 5000],
            ],
        },
    )
    _write_xlsx(
        raw / "15 - Scatter_Chart_Data.xlsx",
        {
            "Sheet1": [
                ["Days", "Advertising Costs ($)", "Sales Figures ($)"],
                ["Day1", 1000.0, 2500.0],
                ["Day21", -423.92, 55646.38],
            ]
        },
    )
    _write_xlsx(
        raw / "17 - KPI_Trend_Data.xlsx",
        {
            "Sheet1": [
                ["Date", "Actual Sales ($)", "Target Sales ($)", "Status Value (%)"],
                ["January 2023", 86076, 100000, 86.08],
            ]
        },
    )
    _write_xlsx(
        raw / "17 - Gauge_Chart_Data.xlsx",
        {
            "Sheet1": [
                ["Salesman", "Targe Achieved", "Target Value", "Maximum Value", "Min Value"],
                ["Suraj", 42000, 40000, 60000, 10000],
            ]
        },
    )
    _write_xlsx(
        raw / "16 - Data For Map Chart.xlsx",
        {
            "Sheet1": [
                ["Region", "Country", "Biocapacity", "Eco-Footprint PP"],
                ["EUROPE", "Czech Republic", 3000000, 5.1],
            ]
        },
    )
    _write_xlsx(
        raw / "16 -Tree Map - .xlsx",
        {
            "Sheet1": [
                ["Region", "Country", "CO2 in Tonnes"],
                ["AFRICA", "Congo", 4817162.21],
                ["AFRICA", "Congo", 3312665.39],
                ["EUROPE", "Czechia", 95000000.0],
            ]
        },
    )
    _write_xlsx(
        raw / "14 - Data for WaterFall Chart.xlsx",
        {
            "Sheet1": [
                ["Member States", "Poplultion(Thousands)"],
                ["Belgium", 61.4],
                ["Population Increase", 61.4],
            ]
        },
    )
    _write_xlsx(
        raw / "14 - Data for Funnel Chart.xlsx",
        {
            "Sheet1": [
                ["Step", "Quantity (million tons)"],
                ["Global plastic production per year", 290],
                ["Plastic inputs to oceans per year", 8],
            ]
        },
    )
    return raw
