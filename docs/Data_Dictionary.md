# Data Dictionary — Multi-Domain Power BI Project

Source Workbook: [Cleaned_PowerBI_Dataset.xlsx](../data/processed/Cleaned_PowerBI_Dataset.xlsx)

---

## 1. Conformed (Shared) Dimension Tables

### `Dim_Date` (8,036 rows | 2003-01-01 to 2024-12-31)
| Column | Data Type | Key Role | Description |
| :--- | :--- | :--- | :--- |
| `Date` | Date | **PK** | Unique calendar date connecting all time-stamped fact tables |
| `Year` | Whole Number | Attribute | Calendar year (2003–2024) |
| `Quarter_Num` | Whole Number | Attribute | Quarter number (1–4) |
| `Quarter_Label` | Text | Attribute | Formatted quarter label (`Q1-2023`, etc.) |
| `Month_Num` | Whole Number | Attribute | Month number (1–12) |
| `Month_Name` | Text | Attribute | Full month name (sort by `Month_Num`) |
| `Month_Short` | Text | Attribute | Abbreviated month name (`Jan`–`Dec`) |
| `Year_Month` | Text | Attribute | `YYYY-MM` label (sort by `Year_Month_Sort`) |
| `Year_Month_Sort` | Whole Number | Sort Key | Numeric `YYYYMM` key for chronological sorting |
| `Day_Num` | Whole Number | Attribute | Day of month (1–31) |
| `Day_Name` | Text | Attribute | Full weekday name (`Monday`–`Sunday`) |
| `Day_Of_Week` | Whole Number | Sort Key | Weekday index (1=Monday .. 7=Sunday) |
| `Is_Weekend` | True/False | Attribute | `TRUE` for Saturday/Sunday |

### `Dim_Country` (194 rows)
| Column | Data Type | Key Role | Description |
| :--- | :--- | :--- | :--- |
| `Country_Standard` | Text | **PK** | Standardized country name unifying Map, TreeMap, Waterfall, and Vehicle Sales |
| `Region` | Text | Attribute | Global region (`AFRICA`, `AMERICAS`, `ASIA`, `EUROPE`, `OCEANIA`) |
| `In_Biocapacity` | True/False | Flag | Country appears in `Fact_Biocapacity_Footprint` |
| `In_CO2_Emissions` | True/False | Flag | Country appears in `Fact_CO2_Emissions` |
| `In_EU_Population` | True/False | Flag | Country appears in `Fact_EU_Population_Change` |
| `In_Vehicle_Sales` | True/False | Flag | Country appears in `Fact_Vehicle_Sales` |

### `Dim_India_State` (29 rows)
| Column | Data Type | Key Role | Description |
| :--- | :--- | :--- | :--- |
| `State` | Text | **PK** | Indian state/UT name uniting `Fact_Tech_Sales` (28 states) and `Fact_Customer_Reviews` (20 states, incl. Delhi) |
| `Country` | Text | Attribute | Always `"India"` |

---

## 2. Food Delivery Orders Domain (`1 - Practice File 1-To -10-Orders Data/`)

### `Fact_Food_Orders` (2,746 rows | Jan–Apr 2023)
| Column | Data Type | Key Role | Description |
| :--- | :--- | :--- | :--- |
| `Order_ID` | Whole Number | **PK** | Unique food order identifier (`254001`–`256763`) |
| `Order_Date` | Date | **FK** | Links to `Dim_Date[Date]` |
| `Customer_ID` | Whole Number | **FK** | Links to `Dim_Food_Customer[Customer_ID]` |
| `Restaurant_ID` | Whole Number | **FK** | Renamed from `Resturant_ID`; links to `Dim_Restaurant[Restaurant_ID]` |
| `Food_Item_Code` | Whole Number | **FK** | Renamed from `Fooditem`; links to `Dim_Food_Item[Food_Item_Code]` |
| `Quantity` | Whole Number | Measure Base | Number of food units ordered (1–10) |
| `Delivery_Status` | Text | Attribute | `"Delivered"` (2,588) or `"Cancelled"` (158) |
| `Payment_Method` | Text | Attribute | `"UPI"` (1,719), `"COD"` (750), or `"Card"` (277) |
| `Source_Month` | Text | Lineage | Original monthly workbook (`2023-01 (January)` .. `2023-04 (April)`) |

### `Dim_Food_Item` (23 rows)
| Column | Data Type | Key Role | Description |
| :--- | :--- | :--- | :--- |
| `Food_Item_Code` | Whole Number | **PK** | Renamed from `ItemCode` (`2141`–`2167`) |
| `Food_Name` | Text | Attribute | Dish name (e.g., `Samosa`, `Butter Chicken`, `Masala Dosa`) |
| `Food_Category` | Text | Attribute | Renamed from `Food_Type` (`Main Course`, `Snack`, `Dessert`, `Breakfast`, `Appetizer`, `Beverage`) |

### `Dim_Food_Customer` (30 rows)
| Column | Data Type | Key Role | Description |
| :--- | :--- | :--- | :--- |
| `Customer_ID` | Whole Number | **PK** | Unique customer ID (`1`–`30`) |
| `Customer_Name` | Text | Attribute | Customer full name |
| `Member_Type` | Text | Attribute | Standardized tier: `"Gold"` (20) or `"Regular"` (10) after mapping `"G"`/`"R"` |

### `Dim_Restaurant` (6 rows)
| Column | Data Type | Key Role | Description |
| :--- | :--- | :--- | :--- |
| `Restaurant_ID` | Whole Number | **PK** | Renamed from `Resturant_Code` (`211`–`217`) |
| `Restaurant_Name` | Text | Attribute | Partner restaurant name (`Bukhara`, `Saravana Bhavan`, etc.) |
| `Cuisine_Type` | Text | Attribute | `North Indian`, `South Indian`, or `Mughlai` |

---

## 3. Tech Store & Customer Reviews Domain

### `Dim_Tech_Product` (10 rows)
| Column | Data Type | Key Role | Description |
| :--- | :--- | :--- | :--- |
| `Product_ID` | Text | **PK** | Generated surrogate key (`TP01`–`TP10`) |
| `Product_Name` | Text | Attribute | Unique electronics product (`Camera` .. `Tablet`) |

### `Fact_Tech_Sales` (1,000 rows | Sep 2023 – Sep 2024)
| Column | Data Type | Key Role | Description |
| :--- | :--- | :--- | :--- |
| `Transaction_ID` | Text | **PK** | Unique transaction ID (`TX0001`–`TX1000`) |
| `Product_ID` | Text | **FK** | Links to `Dim_Tech_Product[Product_ID]` |
| `Product_Name` | Text | Attribute | Product name |
| `Quantity` | Whole Number | Measure Base | Units purchased (1–9) |
| `Unit_Price_INR` | Whole Number | Attribute | Unit price in INR (₹2,040–₹19,994) |
| `Sales_Date` | Date | **FK** | Parsed from text; links to `Dim_Date[Date]` |
| `Customer_Name` | Text | Attribute | Buyer name |
| `City` | Text | Attribute | Trimmed city name (fixed 9 trailing-space `'Khora '` rows) |
| `State` | Text | **FK** | Links to `Dim_India_State[State]` |
| `Country` | Text | Attribute | `"India"` |
| `Sales_Channel` | Text | Attribute | `"Store"`, `"Online"`, or `"Direct"` |
| `Payment_Type` | Text | Attribute | `"Cash"`, `"Net Banking"`, `"UPI"`, `"Credit Card"`, `"Debit Card"` |
| `Total_Sale_INR` | Whole Number | Measure Base | Verified `Quantity * Unit_Price_INR` |

### `Fact_Customer_Reviews` (100 rows | Jan–Apr 2023)
| Column | Data Type | Key Role | Description |
| :--- | :--- | :--- | :--- |
| `Customer_ID` | Whole Number | **PK** | Reviewer ID (`1001`–`1100`) |
| `Customer_Name` | Text | Attribute | Reviewer name |
| `Review_Date` | Date | **FK** | Links to `Dim_Date[Date]` |
| `Review_Points` | Whole Number (Nullable) | Measure Base | Rating 1–10 (8 nulls preserved cleanly as blank) |
| `Has_Rating` | True/False | Flag | `TRUE` if `Review_Points` is present, `FALSE` if missing |
| `State` | Text | **FK** | Links to `Dim_India_State[State]` |
| `Review_Status` | True/False | Attribute | `TRUE` (42) or `FALSE` (58) |

---

## 4. Mobile Sales Domain (`Day - 30 - Mobile Sales Data.xlsx`)

### `Dim_Mobile_Model` (15 rows)
| Column | Data Type | Key Role | Description |
| :--- | :--- | :--- | :--- |
| `Mobile_Model` | Text | **PK** | Unique smartphone model (`Galaxy A51` .. `iPhone SE`) |
| `Brand` | Text | Attribute | Manufacturer (`Apple`, `OnePlus`, `Samsung`, `Vivo`, `Xiaomi`) |

### `Fact_Mobile_Sales` (3,835 rows | 2021–2024)
| Column | Data Type | Key Role | Description |
| :--- | :--- | :--- | :--- |
| `Transaction_ID` | Whole Number | **PK** | Unique transaction ID (`1`–`3835`) |
| `Sale_Date` | Date | **FK** | Constructed from Year/Month/Day; links to `Dim_Date[Date]` |
| `Day_Name` | Text | Attribute | Standardized full weekday name (fixed 23 abbreviated rows) |
| `Brand` | Text | Attribute | Brand name |
| `Mobile_Model` | Text | **FK** | Links to `Dim_Mobile_Model[Mobile_Model]` |
| `Units_Sold` | Whole Number | Measure Base | Units sold (1–9) |
| `Price_Per_Unit_INR` | Decimal Number | Attribute | Unit price in INR |
| `Total_Revenue_INR` | Decimal Number | Measure Base | Calculated `Units_Sold * Price_Per_Unit_INR` |
| `Customer_Name` | Text | Attribute | Customer name (988 unique) |
| `Customer_Age` | Whole Number | Attribute | Age (18–59) |
| `City` | Text | Attribute | 19 Indian cities |
| `Payment_Method` | Text | Attribute | `"UPI"`, `"Debit Card"`, `"Credit Card"`, `"Cash"` |
| `Customer_Ratings` | Whole Number | Measure Base | Rating (1–5) |

---

## 5. Classic Vehicle B2B Sales Domain (`23-24 Parts - Vehicle Product Sales Data - Copy.xlsx`)

### `Dim_Vehicle_Product` (109 rows)
| Column | Data Type | Key Role | Description |
| :--- | :--- | :--- | :--- |
| `Product_Code` | Text | **PK** | Unique SKU (`S10_1678`–`S72_3212`) |
| `Product_Line` | Text | Attribute | 7 categories (`Classic Cars`, `Vintage Cars`, `Motorcycles`, `Planes`, `Trucks and Buses`, `Ships`, `Trains`) |

### `Dim_Vehicle_Customer` (92 rows)
| Column | Data Type | Key Role | Description |
| :--- | :--- | :--- | :--- |
| `Customer_Name` | Text | **PK** | Unique B2B buyer name |
| `Address_Line_1` | Text | Attribute | Primary street address |
| `Address_Line_2` | Text | Attribute | Suite/floor (`"Not Provided"` for 2,521 null lines) |
| `City` | Text | Attribute | Customer city |
| `State` | Text | Attribute | State/province (`"Not Applicable"` when absent outside US/AU/CA) |
| `Postal_Code` | Text | Attribute | Standardized to Text so alphanumeric UK/CA codes don't break |
| `Territory` | Text | Attribute | Sales territory (`NA`, `EMEA`, `APAC`, `Japan`) |
| `Contact_Full_Name` | Text | Attribute | Combined `First + Last` contact name |

### `Fact_Vehicle_Sales` (2,823 rows | 2003–2005)
| Column | Data Type | Key Role | Description |
| :--- | :--- | :--- | :--- |
| `Order_Line_Key` | Text | **PK** | Composite key `Order_Number-Order_Line_Number` |
| `Order_Number` | Whole Number | Attribute | Order header ID (307 distinct orders) |
| `Order_Line_Number` | Whole Number | Attribute | Line item sequence (1–18) |
| `Order_Date` | Date | **FK** | Parsed mixed text/datetime; links to `Dim_Date[Date]` |
| `Status` | Text | Attribute | `Shipped`, `Cancelled`, `Resolved`, `On Hold`, `In Process`, `Disputed` |
| `Product_Code` | Text | **FK** | Links to `Dim_Vehicle_Product[Product_Code]` |
| `Customer_Name` | Text | **FK** | Links to `Dim_Vehicle_Customer[Customer_Name]` |
| `Country_Standard` | Text | **FK** | Standardized `USA`/`UK`; links to `Dim_Country[Country_Standard]` |
| `Quantity_Ordered` | Whole Number | Measure Base | Units ordered |
| `Price_Each_USD` | Decimal Number | Attribute | Unit price in USD ($26.88–$100.00) |
| `Total_Sales_USD` | Decimal Number | Measure Base | Calculated `Quantity_Ordered * Price_Each_USD` |
| `Deal_Size` | Text | Attribute | `Small`, `Medium`, `Large` |

---

## 6. HR Workforce & Sales Team Domain

### `Dim_Employee` (100 rows | `26 - Date Formula_s -Employee_Data.xlsx`)
| Column | Data Type | Key Role | Description |
| :--- | :--- | :--- | :--- |
| `Employee_ID` | Text | **PK** | `EMP0001`–`EMP0100` |
| `Employee_Name` | Text | Attribute | Full name |
| `Date_of_Birth` | Date | Attribute | Parsed from text |
| `Date_of_Joining` | Date | Attribute | Parsed from text |
| `Age_Years` | Decimal Number | Attribute | Age as of `2024-12-31` |
| `Tenure_Years` | Decimal Number | Attribute | Tenure as of `2024-12-31` |
| `Gender` | Text | Attribute | `Female` (32), `Male` (34), `Other` (34) |
| `Designation` | Text | Attribute | Job title (96 unique) |
| `Department` | Text | Attribute | 6 departments (`Marketing`, `Finance`, `Operations`, `HR`, `Sales`, `IT`) |
| `Annual_CTC_INR` | Whole Number | Measure Base | Annual compensation in INR |
| `Performance_Rating` | Whole Number | Measure Base | Rating (1–5) |
| `Performance_Band` | Text | Attribute | `High (4-5)`, `Average (3)`, `Needs Improvement (1-2)` |

### `Dim_Sales_Team` (5 rows | `22 - Data for New Slicer.xlsx`)
| Column | Data Type | Key Role | Description |
| :--- | :--- | :--- | :--- |
| `Emp_Code` | Text | **PK** | `er1001`–`er1005` |
| `Employee_Name` | Text | Attribute | Team member name |
| `Designation` | Text | Attribute | Fixed spelling from `desgination` |
| `Image_URL` | Text | Web URL | OneDrive image link for Power BI Image/New Slicer visuals |

### `Fact_Team_Monthly_Sales` (20 rows | `22 - Data for New Slicer.xlsx`)
| Column | Data Type | Key Role | Description |
| :--- | :--- | :--- | :--- |
| `Emp_Code` | Text | **FK** | Links to `Dim_Sales_Team[Emp_Code]` |
| `Month_Name` | Text | Attribute | `Jan`–`Apr` |
| `Month_Start_Date` | Date | **FK** | Mapped to 1st of month (2023) to link `Dim_Date[Date]` |
| `Quantity` | Whole Number | Measure Base | Units sold |
| `Sales_USD` | Whole Number | Measure Base | Sales amount |

---

## 7. Marketing, KPI, Gauge & Global Sustainability Domain

| Table | Rows | Key Columns | Purpose & Cleaning Applied |
| :--- | ---: | :--- | :--- |
| `Fact_Ad_Spend_vs_Sales` | 100 | `Day_Number` (PK), `Is_Valid_Ad_Cost`, `Advertising_Cost_Clean_USD`, `Sales_Figures_USD`, `ROAS` | Numeric `Day_Number` for sorting; flagged Day21 negative cost (`-423.92`) |
| `Fact_KPI_Trend_2023` | 12 | `Month_Start_Date` (**FK** -> `Dim_Date`), `Actual_Sales_USD`, `Target_Sales_USD`, `Status_Pct`, `Target_Met` | Parsed month text into proper Date |
| `Fact_Salesman_Gauge` | 3 | `Salesman` (PK), `Target_Achieved_USD`, `Target_Value_USD`, `Maximum_Value_USD`, `Min_Value_USD`, `Achievement_Pct` | Fixed `Targe Achieved` typo |
| `Fact_Biocapacity_Footprint` | 177 | `Country_Standard` (**FK** -> `Dim_Country`), `Biocapacity_gha`, `Eco_Footprint_Per_Person` | Standardized country names for global map |
| `Fact_CO2_Emissions` | 193 | `Record_ID` (PK), `Country_Standard` (**FK** -> `Dim_Country`), `CO2_Tonnes`, `Data_Quality_Flag` | Flagged 2 ambiguous `'Congo'` rows without guessing |
| `Fact_EU_Population_Change` | 28 | `Country_Standard` (**FK** -> `Dim_Country`), `Population_Change_Thousands`, `Change_Direction` | Fixed `Poplultion` typo; removed duplicate summary row `'Population Increase'` |
| `Fact_Global_Plastic_Funnel` | 5 | `Stage_Order` (PK), `Step`, `Quantity_Million_Tons`, `Pct_of_Production` | Added `Stage_Order` (1–5) to sort Funnel top-to-bottom |
| `Audit_Data_Quality_Log` | 24 | `Source_Workbook_Sheet`, `Target_Table`, `Raw_Rows`, `Clean_Rows`, `Action`, `Details` | Full data lineage and exclusion audit trail |
