# Project Documentation: Multi-Domain Enterprise Power BI Analytics Suite

---

## 1. Project Title
**Multi-Domain Enterprise Business Intelligence & Sustainability Analytics Suite in Power BI**

---

## 2. Project Overview
This beginner-friendly, end-to-end Power BI project consolidates **18 Excel workbooks (21 worksheets)** from an analytics training archive into a clean, unified **Multi-Fact Star Schema (Galaxy Schema)** covering 7 real business domains: Food Delivery Operations, Electronics Retail & Customer Reviews, Mobile Retail, Classic Vehicle B2B Sales, HR Workforce, Marketing/Sales KPIs, and Global Sustainability Benchmarks. Two Power BI reference PDFs, 9 UI image assets, and 1 pre-built `.pbix` file present in the source archive were audited and excluded from the tabular data model, and an exact duplicate 1,000-row sales file was excluded to prevent double-counting.

---

## 3. Business Problem Statement
Raw operational spreadsheets arrive fragmented across monthly workbooks, inconsistent spellings (`Resturant`, `Targe`, `Poplultion`, `desgination`), mixed date formats, abbreviated categorical codes (`G`/`R`, `Sat`/`Saturday`), summary rows embedded inside detail tables (`Population Increase`), negative metric anomalies (`-$423.92` ad spend), and duplicate data exports. Leadership lacks a single, trustworthy BI layer to monitor fulfillment rates, channel/product revenue, customer satisfaction, workforce performance, marketing ROI, and global sustainability metrics without manual Excel cleanup or double-counting errors.

---

## 4. Project Objectives
1. Audit and profile every Excel workbook and worksheet in the uploaded ZIP while preserving original files untouched and excluding non-dataset PDFs/assets.
2. Clean, standardize, append, and normalize all 18 workbooks into a documented, referentially intact Excel data repository ([Cleaned_PowerBI_Dataset.xlsx](../data/processed/Cleaned_PowerBI_Dataset.xlsx)).
3. Design a valid **Conformed-Dimension Galaxy / Star Schema** with verified `1:*` relationships (`Dim_Date`, `Dim_Country`, `Dim_India_State`, plus domain dimensions).
4. Build beginner-friendly DAX measures and calculated columns answering concrete operational and financial questions.
5. Design a 7-page interactive Power BI dashboard suite with KPI cards, drill-through, custom tooltips, and actionable recommendations grounded strictly in observed data.

---

## 5. Dataset Description
After auditing all 21 source worksheets:
- **Food Delivery Orders (Jan–Apr 2023):** 4 monthly sheets (`626 + 792 + 765 + 563 = 2,746` orders) + `Other_Data.xlsx` (`23` food items, `30` customers, `6` restaurants).
- **Tech Store & Reviews:** `27 To 28 - Tech_Products_Sales_Data.xlsx` (`1,000` transactions, Sep 2023–Sep 2024) + `29-DAX - 2 - Customer Reviews.xlsx` (`100` reviews, Jan–Apr 2023). *Note: `29-DAX - Tech_Products_Sales_Data.xlsx` was verified 100% identical to `27 To 28` without `City` and excluded.*
- **Mobile Sales (2021–2024):** `Day - 30 - Mobile Sales Data.xlsx` (`3,835` transactions, `5` brands, `15` models, `19` cities).
- **Classic Vehicle B2B Sales (2003–2005):** `23-24 Parts - Vehicle Product Sales Data - Copy.xlsx` (`2,823` order lines across `307` orders, `109` SKUs, `92` customers, `19` countries).
- **HR & Sales Team:** `26 - Date Formula_s -Employee_Data.xlsx` (`100` employees across `6` departments) + `22 - Data for New Slicer.xlsx` (`5` team members, `20` monthly rows).
- **Marketing, KPI, Gauge & Sustainability:** `15 - Scatter_Chart_Data.xlsx` (`100` days), `17 - KPI_Trend_Data.xlsx` (`12` months 2023), `17 - Gauge_Chart_Data.xlsx` (`3` reps), `16 - Data For Map Chart.xlsx` (`177` countries), `16 -Tree Map - .xlsx` (`193` rows), `14 - Data for WaterFall Chart.xlsx` (`29` raw rows → `28` clean), `14 - Data for Funnel Chart.xlsx` (`5` stages).

Full column-level documentation is in [Data_Dictionary.md](Data_Dictionary.md).

---

## 6. Data Cleaning Process (Power Query Concepts)
Key transformations documented in [Power_Query_M_Scripts.pq](../powerbi/power_query/Power_Query_M_Scripts.pq) and `Audit_Data_Quality_Log`:
1. **Appending Tables (`Table.Combine`):** Combined `January_Sales_2023`, `February_Sales_2023`, `March_2023`, and `April_Sales_2023` into `Fact_Food_Orders` (`2,746` rows, `0` duplicate `Order_ID`s).
2. **Deduplication & Double-Count Prevention:** Excluded `29-DAX - Tech_Products_Sales_Data.xlsx` (exact duplicate of `27 To 28`); removed the summary total row `'Population Increase'` (`+1,074.5k`) from `Fact_EU_Population_Change`; flagged the two ambiguous `'Congo'` rows in `Fact_CO2_Emissions` (`4.82M` and `3.31M` tonnes) rather than guessing.
3. **Standardizing Inconsistent Categories & Text:** Mapped `Member_Type` `"G"` → `"Gold"` and `"R"` → `"Regular"`; normalized `23` abbreviated `Day Name` values (`Sat` → `Saturday`) in Mobile Sales; trimmed `9` trailing-space `'Khora '` entries in Tech Sales; standardized country synonyms (`USA` → `United States`, `UK` → `United Kingdom`, `Czech Republic` → `Czechia`, etc.).
4. **Fixing Data Types & Mixed Columns:** Parsed mixed text + Excel-datetime `ORDERDATE` (`1,518` strings + `1,305` datetimes) in Vehicle Sales; converted `POSTALCODE` to Text; constructed `Sale_Date` from `Year`/`Month`/`Day` in Mobile Sales; parsed text dates in Tech Sales and Employee HR.
5. **Handling Missing Values & Anomalies:** Preserved `8` null `Review_Points` as true blanks (with `Has_Rating = FALSE`) so `AVERAGE` stays accurate (`5.34 / 10`); filled `2,521` null `ADDRESSLINE2` and `1,486` null `STATE` values with `"Not Provided"` / `"Not Applicable"`; flagged Day 21's negative ad spend (`-$423.92`) with `Is_Valid_Ad_Cost = FALSE`.
6. **Fixing Header Typos & Sort Keys:** Corrected `Resturant` → `Restaurant`, `desgination` → `Designation`, `Targe Achieved` → `Target_Achieved_USD`, `Poplultion` → `Population_Change_Thousands`; added numeric `Day_Number` (`1–100`) and `Stage_Order` (`1–5`).

---

## 7. Data Modelling
- **Conformed Dimensions:** `Dim_Date` (`8,036` days, 2003–2024), `Dim_Country` (`194` countries), `Dim_India_State` (`29` states/UTs).
- **Domain Dimensions:** `Dim_Food_Item`, `Dim_Food_Customer`, `Dim_Restaurant`, `Dim_Tech_Product`, `Dim_Mobile_Model`, `Dim_Vehicle_Product`, `Dim_Vehicle_Customer`, `Dim_Employee`, `Dim_Sales_Team`.
- **Verification Principle:** Checked key uniqueness before splitting dimensions (e.g., `Mobile_Model → Brand` and `Product_Code → Product_Line` are 100% `1:1`, whereas `Tech_Sales[City] → State` had `253` cities appearing in multiple states, so `Dim_India_State` was modeled at the verified `State` grain instead of `City`).
- All **21 relationships** are `1:*` with **Single** cross-filter direction (see [Data_Model_Diagram.md](Data_Model_Diagram.md)).

---

## 8. DAX Calculations
Over 20 production-ready DAX measures and calculated columns across all domains are documented with formulas, explanations, business purpose, and verified example results in [DAX_Measures_Collection.dax](../powerbi/dax/DAX_Measures_Collection.dax).

---

## 9. Dashboard Design
A 7-page interactive dashboard blueprint (Executive Overview, Food Delivery, Tech Store & Reviews, Mobile Sales, Classic Vehicles, HR Workforce, and Marketing & Sustainability) with custom tooltips and drill-through is specified in [Dashboard_Design_Guide.md](Dashboard_Design_Guide.md).

---

## 10. Key Findings (Strictly Verified from Source Data)
1. **Food Delivery Concentration & Cancellations:** `2,746` orders (`15,103` units; `5.50` avg/order) achieved a `94.25%` delivery rate (`158` cancelled = `5.75%`). **Bukhara** (`749` orders) and **Saravana Bhavan** (`729` orders) account for `53.8%` of volume. **Karavalli** suffers the highest cancellation rate (`34 / 370 = 9.19%`) vs **Dakshin** (`8 / 245 = 3.27%`). Two customers—**Rituraj Desai** (`468` orders, Regular) and **Kartik Patel** (`422` orders, Gold)—drive `32.4%` of all orders. **UPI** accounts for `62.60%` of payments; **Samosa** (`2,427` units) is #1 while **Paneer Tikka** (`96` units) is lowest.
2. **Tech Store & Reviews:** `1,000` transactions generated **₹5,12,02,117** (`₹51,202.12` AOV). **External Hard Drive** (`₹57.59 L`) leads; **Headphones** (`₹40.07 L`) trails. **Store** leads channels (`35.95%`), ahead of **Online** (`33.95%`) and **Direct** (`30.10%`). **Telangana** (`₹24.85 L`) is the top state; **Madhya Pradesh** (`₹11.43 L`) is lowest. Customer reviews average **5.34 / 10** (`92` rated, `8` blank).
3. **Mobile Retail:** `3,835` transactions (`19,150` units) generated **₹76,92,04,987.97** (`3.69 / 5` avg rating). **Apple** leads revenue (`₹16.16 Cr`) and **iPhone SE** is the #1 model (`₹5.96 Cr`), while **Xiaomi** has the lowest revenue (`₹14.38 Cr`) yet highest rating (`3.72`). **Delhi** (`₹20.39 Cr`) and **Mumbai** (`₹12.72 Cr`) together contribute `43.0%` of total revenue; ages **30–44** spend the most (`₹27.71 Cr`).
4. **Classic Vehicles B2B:** `2,823` lines (`307` orders) total **$8,290,886.79** (`92.70%` shipped). **Classic Cars** leads (`$2.97M`, `35.8%`) while **Trains** trails (`$203.8K`, `2.5%`). **United States** (`$2.99M`) and **Spain** (`$1.02M`) are top markets, peaking in **Q4** (`$2.65M` across Q4s) and **2004** (`$3.91M`). Top 2 accounts (**Euro Shopping Channel** `$766K`, **Mini Gifts Distributors Ltd.** `$531K`) drive `15.6%` of sales.
5. **HR & Sales Team:** Across `100` staff (avg CTC **₹11.67 L**, avg rating **2.75 / 5**), **Sales** posts the highest avg rating (`3.25`) while **Marketing** has the largest headcount (`22`) but lowest avg rating (`2.36`). Among the `5` sales team members (`$523,156` Jan–Apr), CSR **Jignesh Mhatre** leads (`$137,665`). In the 3-rep gauge table, only **Suraj** exceeded target (`105.0%`), while **Anil** hit `55.6%`.
6. **Marketing ROI & Sustainability:** Across `99` valid days, Ad Cost (`$2.05M`) vs Sales (`$5.07M`) yields **2.47× ROAS** but a weak linear correlation (`r = 0.1235`). 2023 KPI Trend hit **100.81%** overall (`$1,209,757 / $1,200,000`, `7` of `12` months met target). Plastic Funnel drops from `290M` tons produced to `8M` tons entering oceans (`2.76%`). EU net population change (`+1,074.5k`) is led by UK (`+377.8k`) and Germany (`+328.3k`) offsetting Romania (`-120.8k`) and Italy (`-105.4k`). Global CO2 totals `34.82B` tonnes (China `9.92B`, US `5.28B`, India `2.47B`), while **Qatar** (`14.4`) has the highest per-person ecological footprint.

---

## 11. Business Recommendations
1. **Upgrade High-Frequency Regular Food Customers & Audit Karavalli:** Offer **Rituraj Desai** (`468` orders, Regular) and top Regular buyers an instant Gold upgrade to lock in retention, and investigate **Karavalli's** `9.19%` cancellation rate (kitchen prep/packaging bottlenecks). Promote low-volume dishes like **Paneer Tikka** (`96` units) via Gold-member combo deals.
2. **Grow Underpenetrated Tech States & Fix Review Capture:** Run targeted digital campaigns in lower-revenue states (**Madhya Pradesh** `₹11.43 L`, **Bihar** `₹12.72 L`) and add mandatory/incentivized post-purchase rating prompts to reduce the `8%` missing review rate and lift the `5.34 / 10` average score.
3. **Replicate Delhi/Mumbai Mobile Playbook in Tier-2 Cities & Focus on 30–44 Segment:** Expand UPI-cashback promotions in under-indexed cities (`Vadodara`, `Kolkata`, `Kanpur`) and leverage **Xiaomi's** high satisfaction (`3.72`) for volume bundles while highlighting **iPhone SE**/**OnePlus Nord** for flagship margins.
4. **Protect Key Vehicle Accounts & Pre-Position Q4 Inventory:** Assign dedicated account management to **Euro Shopping Channel** and **Mini Gifts Distributors Ltd.** (`15.6%` of revenue), resolve the `74` Cancelled/Disputed lines, and stage Classic/Vintage Car stock ahead of Q4 demand spikes.
5. **Address Marketing Performance Gap & Sales Coaching:** Investigate why **Marketing** (`22` staff, `2.36` avg rating) underperforms on HR ratings, pair **Anil** (`55.6%` quota) with top performers **Suraj** (`105.0%`) / **Jignesh Mhatre** (`$137.7K`), and shift ad-spend evaluation from raw budget volume (`r = 0.1235`) to channel/creative ROAS attribution.

---

## 12. Conclusion
This project demonstrates end-to-end BI engineering: auditing heterogeneous raw workbooks, documenting exclusions and data anomalies transparently, applying Power Query cleaning, designing a valid Conformed-Dimension Star Schema without fabricated joins, writing clear DAX measures, and translating verified numbers into executive insights.
