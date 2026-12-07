"""ETL domain builder for Classic Vehicle B2B Sales, HR Employees, and Sales Team."""

from __future__ import annotations

import datetime
from typing import Any

from enterprise_bi_etl.cleaners import (
    clean_str,
    parse_date,
    safe_float,
    safe_int,
    standardize_country,
)
from enterprise_bi_etl.config_loader import PipelineConfig
from enterprise_bi_etl.excel_io import SheetSpec, read_excel_sheet

MONTH_ABBR_2023 = {
    "Jan": datetime.date(2023, 1, 1),
    "Feb": datetime.date(2023, 2, 1),
    "Mar": datetime.date(2023, 3, 1),
    "Apr": datetime.date(2023, 4, 1),
}


def build_vehicle_hr_domain(
    config: PipelineConfig,
) -> tuple[list[SheetSpec], list[list[Any]], set[str]]:
    """Build Vehicle B2B Sales, Employee HR, and Sales Team tables."""
    raw_dir = config.raw_data_dir
    audit_rows: list[list[Any]] = []

    # 1. Vehicle B2B Sales
    _, veh_raw = read_excel_sheet(
        raw_dir,
        "23-24 Parts - Vehicle Product Sales Data - Copy.xlsx",
        "Sales_Data1",
    )
    prod_map: dict[str, str] = {}
    cust_map: dict[str, list[Any]] = {}
    fact_vehicle: list[list[Any]] = []
    veh_countries: set[str] = set()

    for row in veh_raw:
        order_num = safe_int(row[0], "ORDERNUMBER")
        qty = safe_int(row[1], "QUANTITYORDERED")
        price_each = safe_float(row[2], "PRICEEACH")
        line_num = safe_int(row[3], "ORDERLINENUMBER")
        order_dt = parse_date(row[4])
        status = clean_str(row[5])
        pline = clean_str(row[9])
        pcode = clean_str(row[10])
        cname = clean_str(row[11])
        addr1 = clean_str(row[12])
        addr2 = clean_str(row[13], default="Not Provided")
        city = clean_str(row[14])
        state = clean_str(row[15], default="Not Applicable")
        postal = clean_str(row[16], default="Not Provided")
        country_std = standardize_country(row[17], config.countries)
        territory = clean_str(row[18])
        contact_full = f"{clean_str(row[20])} {clean_str(row[19])}".strip()
        dealsize = clean_str(row[21])

        prod_map[pcode] = pline
        cust_map[cname] = [cname, addr1, addr2, city, state, postal, territory, contact_full]
        veh_countries.add(country_std)

        fact_vehicle.append(
            [
                f"{order_num}-{line_num}",
                order_num,
                line_num,
                order_dt,
                status,
                pcode,
                cname,
                country_std,
                qty,
                price_each,
                round(qty * price_each, 2),
                dealsize,
            ]
        )

    dim_veh_prod = [[pc, pl] for pc, pl in sorted(prod_map.items())]
    dim_veh_cust = [cust_map[k] for k in sorted(cust_map.keys())]
    audit_rows.append(
        [
            "23-24 Parts - Vehicle Product Sales Data - Copy.xlsx",
            "Fact_Vehicle_Sales + Dim_Vehicle_Product + Dim_Vehicle_Customer",
            len(veh_raw),
            len(fact_vehicle),
            "Cleaned & Modeled",
            (
                "Parsed mixed ORDERDATE; standardized POSTALCODE to text; "
                "filled null address/state; mapped USA/UK"
            ),
        ]
    )

    # 2. Employee HR
    _, emp_raw = read_excel_sheet(
        raw_dir,
        "26 - Date Formula_s -Employee_Data.xlsx",
        "Employee_Data",
    )
    ref_dt = config.hr_reference_date
    dim_employee: list[list[Any]] = []
    for row in emp_raw:
        dob = parse_date(row[2])
        doj = parse_date(row[3])
        age_yrs = round((ref_dt - dob).days / 365.25, 1)
        tenure_yrs = round((ref_dt - doj).days / 365.25, 1)
        rating = safe_int(row[8], "Performance Ratings")
        if rating >= 4:
            perf_band = "High (4-5)"
        elif rating == 3:
            perf_band = "Average (3)"
        else:
            perf_band = "Needs Improvement (1-2)"
        dim_employee.append(
            [
                clean_str(row[0]),
                clean_str(row[1]),
                dob,
                doj,
                age_yrs,
                tenure_yrs,
                clean_str(row[4]),
                clean_str(row[5]),
                clean_str(row[6]),
                safe_int(row[7], "Annual CTC (INR)"),
                rating,
                perf_band,
            ]
        )
    audit_rows.append(
        [
            "26 - Date Formula_s -Employee_Data.xlsx",
            "Dim_Employee",
            len(emp_raw),
            len(dim_employee),
            "Cleaned",
            "Parsed DOB/DOJ text to Date; derived Age_Years, Tenure_Years, Performance_Band",
        ]
    )

    # 3. Sales Team Slicer
    _, st_raw = read_excel_sheet(raw_dir, "22 - Data for New Slicer.xlsx", "sales_team")
    dim_sales_team = [
        [clean_str(r[0]), clean_str(r[2]), clean_str(r[3]), clean_str(r[1])] for r in st_raw
    ]
    _, sd_raw = read_excel_sheet(raw_dir, "22 - Data for New Slicer.xlsx", "sales_data")
    fact_team_sales: list[list[Any]] = []
    for row in sd_raw:
        month_abbr = clean_str(row[1])
        if month_abbr not in MONTH_ABBR_2023:
            raise ValueError(f"Unexpected month abbreviation in sales_data: {month_abbr!r}")
        fact_team_sales.append(
            [
                clean_str(row[0]),
                month_abbr,
                MONTH_ABBR_2023[month_abbr],
                safe_int(row[2], "quantity"),
                safe_int(row[3], "sales"),
            ]
        )
    audit_rows.append(
        [
            "22 - Data for New Slicer.xlsx (sales_team & sales_data)",
            "Dim_Sales_Team + Fact_Team_Monthly_Sales",
            len(st_raw) + len(sd_raw),
            len(dim_sales_team) + len(fact_team_sales),
            "Cleaned",
            "Fixed 'desgination' typo; mapped Jan-Apr to 2023 Month_Start_Date",
        ]
    )

    sheets = [
        SheetSpec("Dim_Vehicle_Product", ["Product_Code", "Product_Line"], dim_veh_prod),
        SheetSpec(
            "Dim_Vehicle_Customer",
            [
                "Customer_Name",
                "Address_Line_1",
                "Address_Line_2",
                "City",
                "State",
                "Postal_Code",
                "Territory",
                "Contact_Full_Name",
            ],
            dim_veh_cust,
        ),
        SheetSpec(
            "Fact_Vehicle_Sales",
            [
                "Order_Line_Key",
                "Order_Number",
                "Order_Line_Number",
                "Order_Date",
                "Status",
                "Product_Code",
                "Customer_Name",
                "Country_Standard",
                "Quantity_Ordered",
                "Price_Each_USD",
                "Total_Sales_USD",
                "Deal_Size",
            ],
            fact_vehicle,
        ),
        SheetSpec(
            "Dim_Employee",
            [
                "Employee_ID",
                "Employee_Name",
                "Date_of_Birth",
                "Date_of_Joining",
                "Age_Years",
                "Tenure_Years",
                "Gender",
                "Designation",
                "Department",
                "Annual_CTC_INR",
                "Performance_Rating",
                "Performance_Band",
            ],
            dim_employee,
        ),
        SheetSpec(
            "Dim_Sales_Team",
            ["Emp_Code", "Employee_Name", "Designation", "Image_URL"],
            dim_sales_team,
        ),
        SheetSpec(
            "Fact_Team_Monthly_Sales",
            ["Emp_Code", "Month_Name", "Month_Start_Date", "Quantity", "Sales_USD"],
            fact_team_sales,
        ),
    ]
    return sheets, audit_rows, veh_countries
