# Data Model Diagram & Relationship Guide

## 1. Architecture Overview: Multi-Fact Star Schema (Galaxy Schema)

Instead of forcing unrelated tables together with fake keys, this model uses **Conformed (Shared) Dimensions** (`Dim_Date`, `Dim_Country`, `Dim_India_State`) alongside domain-specific **Star Schemas**. Every relationship is **One-to-Many (`1:*`)** with **Single** cross-filter direction (from Dimension → Fact), ensuring zero circular paths and beginner-safe DAX behavior.

```mermaid
erDiagram
    Dim_Date ||--o{ Fact_Food_Orders : "Date -> Order_Date"
    Dim_Food_Item ||--o{ Fact_Food_Orders : "Food_Item_Code"
    Dim_Food_Customer ||--o{ Fact_Food_Orders : "Customer_ID"
    Dim_Restaurant ||--o{ Fact_Food_Orders : "Restaurant_ID"

    Dim_Date ||--o{ Fact_Tech_Sales : "Date -> Sales_Date"
    Dim_Tech_Product ||--o{ Fact_Tech_Sales : "Product_ID"
    Dim_India_State ||--o{ Fact_Tech_Sales : "State"

    Dim_Date ||--o{ Fact_Customer_Reviews : "Date -> Review_Date"
    Dim_India_State ||--o{ Fact_Customer_Reviews : "State"

    Dim_Date ||--o{ Fact_Mobile_Sales : "Date -> Sale_Date"
    Dim_Mobile_Model ||--o{ Fact_Mobile_Sales : "Mobile_Model"

    Dim_Date ||--o{ Fact_Vehicle_Sales : "Date -> Order_Date"
    Dim_Vehicle_Product ||--o{ Fact_Vehicle_Sales : "Product_Code"
    Dim_Vehicle_Customer ||--o{ Fact_Vehicle_Sales : "Customer_Name"
    Dim_Country ||--o{ Fact_Vehicle_Sales : "Country_Standard"

    Dim_Date ||--o{ Fact_KPI_Trend_2023 : "Date -> Month_Start_Date"
    Dim_Date ||--o{ Fact_Team_Monthly_Sales : "Date -> Month_Start_Date"
    Dim_Sales_Team ||--o{ Fact_Team_Monthly_Sales : "Emp_Code"

    Dim_Country ||--o{ Fact_Biocapacity_Footprint : "Country_Standard"
    Dim_Country ||--o{ Fact_CO2_Emissions : "Country_Standard"
    Dim_Country ||--o{ Fact_EU_Population_Change : "Country_Standard"
```

---

## 2. Standalone Domain Tables (No Artificial Joins)
- **`Dim_Employee`** (100 rows): Standalone HR table (no shared key with customer sales facts; analyzed on its own HR tab).
- **`Fact_Ad_Spend_vs_Sales`** (100 rows): Indexed by sequential `Day_Number` (`1`–`100`), not calendar dates.
- **`Fact_Salesman_Gauge`** (3 rows): Standalone sales rep quota benchmark (`Ajay`, `Anil`, `Suraj`).
- **`Fact_Global_Plastic_Funnel`** (5 rows): Global aggregate funnel stages (`Stage_Order` 1–5).

---

## 3. Relationship Matrix & Why Each Relationship Is Required

| # | Dimension Table (1 Side) | Fact Table (Many Side) | Cardinality | Cross-Filter | Why This Relationship Is Required |
| :-: | :--- | :--- | :--- | :--- | :--- |
| 1 | `Dim_Date[Date]` | `Fact_Food_Orders[Order_Date]` | `1:*` | Single | Enables Jan–Apr 2023 trend analysis and weekday vs. weekend food order comparisons. |
| 2 | `Dim_Food_Item[Food_Item_Code]` | `Fact_Food_Orders[Food_Item_Code]` | `1:*` | Single | Maps numeric item codes (`2141`–`2167`) to dish names and food categories (`Main Course`, `Snack`, etc.). |
| 3 | `Dim_Food_Customer[Customer_ID]` | `Fact_Food_Orders[Customer_ID]` | `1:*` | Single | Slices orders by customer name and `Member_Type` (`Gold` vs. `Regular`). |
| 4 | `Dim_Restaurant[Restaurant_ID]` | `Fact_Food_Orders[Restaurant_ID]` | `1:*` | Single | Slices order volume and cancellation rates by restaurant and cuisine type. |
| 5 | `Dim_Date[Date]` | `Fact_Tech_Sales[Sales_Date]` | `1:*` | Single | Supports monthly/quarterly Tech Store revenue tracking across Sep 2023 – Sep 2024. |
| 6 | `Dim_Tech_Product[Product_ID]` | `Fact_Tech_Sales[Product_ID]` | `1:*` | Single | Normalizes the 10 electronics products into a clean lookup table for slicers and product rankings. |
| 7 | `Dim_India_State[State]` | `Fact_Tech_Sales[State]` | `1:*` | Single | Enables state-level Tech revenue filtering shared with `Fact_Customer_Reviews`. |
| 8 | `Dim_Date[Date]` | `Fact_Customer_Reviews[Review_Date]` | `1:*` | Single | Aligns Q1–Q2 2023 customer reviews on the master calendar alongside Food Orders. |
| 9 | `Dim_India_State[State]` | `Fact_Customer_Reviews[State]` | `1:*` | Single | Allows comparing Tech Store revenue and Customer Review scores within the same Indian state slicer. |
| 10 | `Dim_Date[Date]` | `Fact_Mobile_Sales[Sale_Date]` | `1:*` | Single | Enables multi-year (`2021`–`2024`) YoY mobile revenue and seasonality analysis. |
| 11 | `Dim_Mobile_Model[Mobile_Model]` | `Fact_Mobile_Sales[Mobile_Model]` | `1:*` | Single | Links the 15 phone models cleanly to their 5 parent brands (`Apple`, `Samsung`, `OnePlus`, `Vivo`, `Xiaomi`). |
| 12 | `Dim_Date[Date]` | `Fact_Vehicle_Sales[Order_Date]` | `1:*` | Single | Enables 2003–2005 quarterly and yearly B2B vehicle sales analysis (e.g., Q4 peak). |
| 13 | `Dim_Vehicle_Product[Product_Code]` | `Fact_Vehicle_Sales[Product_Code]` | `1:*` | Single | Groups 109 SKU codes into 7 vehicle `Product_Line` categories (`Classic Cars`, `Vintage Cars`, etc.). |
| 14 | `Dim_Vehicle_Customer[Customer_Name]` | `Fact_Vehicle_Sales[Customer_Name]` | `1:*` | Single | Groups 2,823 order lines by 92 unique B2B accounts, sales territories, and contacts. |
| 15 | `Dim_Country[Country_Standard]` | `Fact_Vehicle_Sales[Country_Standard]` | `1:*` | Single | Connects B2B vehicle sales countries (`United States`, `United Kingdom`, etc.) to global country/region filters. |
| 16 | `Dim_Date[Date]` | `Fact_KPI_Trend_2023[Month_Start_Date]` | `1:*` | Single | Plots 2023 actual vs. target sales chronologically using standard `Dim_Date` month sorting. |
| 17 | `Dim_Date[Date]` | `Fact_Team_Monthly_Sales[Month_Start_Date]` | `1:*` | Single | Orders Jan–Apr team sales chronologically on the shared 2023 calendar. |
| 18 | `Dim_Sales_Team[Emp_Code]` | `Fact_Team_Monthly_Sales[Emp_Code]` | `1:*` | Single | Connects 20 monthly team sales rows to employee names, designations, and profile image URLs. |
| 19 | `Dim_Country[Country_Standard]` | `Fact_Biocapacity_Footprint[Country_Standard]` | `1:*` | Single | Connects 177 countries' biocapacity & eco-footprint to the shared `Region`/`Country` filter. |
| 20 | `Dim_Country[Country_Standard]` | `Fact_CO2_Emissions[Country_Standard]` | `1:*` | Single | Connects 193 CO2 records to `Dim_Country` (safely handling the 2 `'Congo'` source rows via `1:*`). |
| 21 | `Dim_Country[Country_Standard]` | `Fact_EU_Population_Change[Country_Standard]` | `1:*` | Single | Links the 28 European countries' population changes to `Dim_Country` for European benchmarking. |

---

## 4. Beginner Tip: Understanding `1:*` vs `*:1`
- **One-to-Many (`1:*`)** means each ID appears **once** in the Dimension table (e.g., `Dim_Restaurant` has 6 unique `Restaurant_ID`s) and **many times** in the Fact table (e.g., `Fact_Food_Orders` has 749 orders for Bukhara).
- **Many-to-One (`*:1`)** is the exact same relationship viewed from the Fact table side (`Fact_Food_Orders` → `Dim_Restaurant`).
- Always set **Cross-filter direction = Single** so Dimension slicers filter Fact tables cleanly without ambiguity.
