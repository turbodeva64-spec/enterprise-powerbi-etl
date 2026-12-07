"""ETL domain builder for Marketing ROI, KPIs, Gauge, and Global Sustainability."""

from __future__ import annotations

from collections import Counter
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


def build_marketing_sustainability_domain(
    config: PipelineConfig,
) -> tuple[list[SheetSpec], list[list[Any]], dict[str, str], dict[str, set[str]]]:
    """Build Marketing, KPI, Gauge, Sustainability, EU Population, and Plastic Funnel tables."""
    raw_dir = config.raw_data_dir
    audit_rows: list[list[Any]] = []
    country_regions: dict[str, str] = {}

    # 1. Ad Spend vs Sales (Scatter)
    _, scat_raw = read_excel_sheet(raw_dir, "15 - Scatter_Chart_Data.xlsx", "Sheet1")
    fact_ad: list[list[Any]] = []
    for row in scat_raw:
        day_lbl = clean_str(row[0])
        day_num = safe_int(day_lbl.replace("Day", ""), "Day_Number")
        ad_raw = safe_float(row[1], "Advertising Costs ($)")
        sales_val = safe_float(row[2], "Sales Figures ($)")
        is_valid = ad_raw >= 0
        ad_clean = ad_raw if is_valid else None
        roas = round(sales_val / ad_clean, 2) if (ad_clean is not None and ad_clean > 0) else None
        fact_ad.append([day_lbl, day_num, ad_raw, ad_clean, is_valid, sales_val, roas])
    fact_ad.sort(key=lambda r: r[1])
    audit_rows.append(
        [
            "15 - Scatter_Chart_Data.xlsx",
            "Fact_Ad_Spend_vs_Sales",
            len(scat_raw),
            len(fact_ad),
            "Cleaned",
            (
                "Extracted numeric Day_Number for sorting; "
                "flagged negative Ad Cost (-423.92) as Is_Valid_Ad_Cost=FALSE"
            ),
        ]
    )

    # 2. KPI Trend 2023
    _, kpi_raw = read_excel_sheet(raw_dir, "17 - KPI_Trend_Data.xlsx", "Sheet1")
    fact_kpi: list[list[Any]] = []
    for row in kpi_raw:
        m_lbl = clean_str(row[0])
        m_dt = parse_date(m_lbl)
        actual = safe_int(row[1], "Actual Sales ($)")
        target = safe_int(row[2], "Target Sales ($)")
        fact_kpi.append([m_lbl, m_dt, actual, target, round(actual / target, 4), actual >= target])
    audit_rows.append(
        [
            "17 - KPI_Trend_Data.xlsx",
            "Fact_KPI_Trend_2023",
            len(kpi_raw),
            len(fact_kpi),
            "Cleaned",
            "Parsed Month text to Month_Start_Date for Dim_Date linking",
        ]
    )

    # 3. Salesman Gauge
    _, gauge_raw = read_excel_sheet(raw_dir, "17 - Gauge_Chart_Data.xlsx", "Sheet1")
    fact_gauge: list[list[Any]] = []
    for row in gauge_raw:
        ach = safe_int(row[1], "Targe Achieved")
        tgt = safe_int(row[2], "Target Value")
        fact_gauge.append(
            [
                clean_str(row[0]),
                ach,
                tgt,
                safe_int(row[3], "Maximum Value"),
                safe_int(row[4], "Min Value"),
                round(ach / tgt, 4),
                ach >= tgt,
            ]
        )
    audit_rows.append(
        [
            "17 - Gauge_Chart_Data.xlsx",
            "Fact_Salesman_Gauge",
            len(gauge_raw),
            len(fact_gauge),
            "Cleaned",
            "Fixed 'Targe Achieved' typo -> Target_Achieved_USD; added Achievement_Pct",
        ]
    )

    # 4. Biocapacity & Eco-Footprint (Map)
    _, map_raw = read_excel_sheet(raw_dir, "16 - Data For Map Chart.xlsx", "Sheet1")
    fact_bio: list[list[Any]] = []
    bio_countries: set[str] = set()
    for row in map_raw:
        region = clean_str(row[0])
        c_raw = clean_str(row[1])
        c_std = standardize_country(c_raw, config.countries)
        country_regions[c_std] = region
        bio_countries.add(c_std)
        fact_bio.append(
            [
                c_std,
                c_raw,
                region,
                safe_int(row[2], "Biocapacity"),
                safe_float(row[3], "Eco-Footprint PP"),
            ]
        )
    audit_rows.append(
        [
            "16 - Data For Map Chart.xlsx",
            "Fact_Biocapacity_Footprint",
            len(map_raw),
            len(fact_bio),
            "Standardized",
            "Standardized country synonyms for Dim_Country",
        ]
    )

    # 5. CO2 Emissions (TreeMap)
    _, tree_raw = read_excel_sheet(raw_dir, "16 -Tree Map - .xlsx", "Sheet1")
    tree_counts = Counter(standardize_country(r[1], config.countries) for r in tree_raw)
    fact_co2: list[list[Any]] = []
    co2_countries: set[str] = set()
    for idx, row in enumerate(tree_raw, start=1):
        region = clean_str(row[0])
        c_raw = clean_str(row[1])
        c_std = standardize_country(c_raw, config.countries)
        country_regions.setdefault(c_std, region)
        co2_countries.add(c_std)
        flag = (
            "Ambiguous duplicate 'Congo' in source (likely Congo vs DR Congo)"
            if tree_counts[c_std] > 1
            else "OK"
        )
        fact_co2.append(
            [
                idx,
                c_std,
                c_raw,
                region,
                safe_float(row[2], "CO2 in Tonnes"),
                flag,
            ]
        )
    audit_rows.append(
        [
            "16 -Tree Map - .xlsx",
            "Fact_CO2_Emissions",
            len(tree_raw),
            len(fact_co2),
            "Flagged",
            "Standardized country names; flagged ambiguous duplicate 'Congo' rows",
        ]
    )

    # 6. EU Population Change (Waterfall)
    _, wf_raw = read_excel_sheet(raw_dir, "14 - Data for WaterFall Chart.xlsx", "Sheet1")
    fact_eu: list[list[Any]] = []
    eu_countries: set[str] = set()
    for row in wf_raw:
        c_raw = clean_str(row[0])
        if c_raw.lower() == "population increase":
            continue
        c_std = standardize_country(c_raw, config.countries)
        country_regions.setdefault(c_std, "EUROPE")
        eu_countries.add(c_std)
        val = safe_float(row[1], "Poplultion(Thousands)")
        fact_eu.append([c_std, c_raw, val, "Growth" if val >= 0 else "Decline"])
    audit_rows.append(
        [
            "14 - Data for WaterFall Chart.xlsx",
            "Fact_EU_Population_Change",
            len(wf_raw),
            len(fact_eu),
            "Filtered & Fixed",
            (
                "Fixed 'Poplultion' typo; removed summary row "
                "('Population Increase') to prevent double-counting"
            ),
        ]
    )

    # 7. Global Plastic Funnel
    _, fun_raw = read_excel_sheet(raw_dir, "14 - Data for Funnel Chart.xlsx", "Sheet1")
    top_qty = safe_float(fun_raw[0][1], "Quantity (million tons)")
    fact_funnel: list[list[Any]] = []
    for idx, row in enumerate(fun_raw, start=1):
        qty = safe_float(row[1], "Quantity (million tons)")
        fact_funnel.append([idx, clean_str(row[0]), qty, round(qty / top_qty, 4)])
    audit_rows.append(
        [
            "14 - Data for Funnel Chart.xlsx",
            "Fact_Global_Plastic_Funnel",
            len(fun_raw),
            len(fact_funnel),
            "Enhanced",
            "Added Stage_Order (1-5) for correct top-down Funnel sorting and Pct_of_Production",
        ]
    )

    sheets = [
        SheetSpec(
            "Fact_Ad_Spend_vs_Sales",
            [
                "Day_Label",
                "Day_Number",
                "Advertising_Cost_Raw_USD",
                "Advertising_Cost_Clean_USD",
                "Is_Valid_Ad_Cost",
                "Sales_Figures_USD",
                "ROAS",
            ],
            fact_ad,
        ),
        SheetSpec(
            "Fact_KPI_Trend_2023",
            [
                "Month_Label",
                "Month_Start_Date",
                "Actual_Sales_USD",
                "Target_Sales_USD",
                "Status_Pct",
                "Target_Met",
            ],
            fact_kpi,
        ),
        SheetSpec(
            "Fact_Salesman_Gauge",
            [
                "Salesman",
                "Target_Achieved_USD",
                "Target_Value_USD",
                "Maximum_Value_USD",
                "Min_Value_USD",
                "Achievement_Pct",
                "Target_Met",
            ],
            fact_gauge,
        ),
        SheetSpec(
            "Fact_Biocapacity_Footprint",
            [
                "Country_Standard",
                "Country_Source",
                "Region",
                "Biocapacity_gha",
                "Eco_Footprint_Per_Person",
            ],
            fact_bio,
        ),
        SheetSpec(
            "Fact_CO2_Emissions",
            [
                "Record_ID",
                "Country_Standard",
                "Country_Source",
                "Region",
                "CO2_Tonnes",
                "Data_Quality_Flag",
            ],
            fact_co2,
        ),
        SheetSpec(
            "Fact_EU_Population_Change",
            [
                "Country_Standard",
                "Country_Source",
                "Population_Change_Thousands",
                "Change_Direction",
            ],
            fact_eu,
        ),
        SheetSpec(
            "Fact_Global_Plastic_Funnel",
            ["Stage_Order", "Step", "Quantity_Million_Tons", "Pct_of_Production"],
            fact_funnel,
        ),
    ]
    country_sets = {
        "bio": bio_countries,
        "co2": co2_countries,
        "eu": eu_countries,
    }
    return sheets, audit_rows, country_regions, country_sets
