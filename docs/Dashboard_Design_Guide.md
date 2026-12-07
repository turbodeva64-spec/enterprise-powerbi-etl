# Power BI Dashboard Design & Layout Guide (7 Interactive Pages)

Every visual below is mapped to a specific business question—no filler charts.

---

## Global Design Standards
- **Canvas Size:** 16:9 (`1280 × 720 px`), light neutral canvas (`#F7F9FC`), white cards (`#FFFFFF`) with subtle `8 px` border radius and `1 px` `#E2E8F0` border.
- **Color Palette:** Primary Navy (`#1F4E78`), Accent Teal (`#0D9488`), Alert Coral (`#DC2626`), Neutral Slate (`#64748B`).
- **Navigation Bar:** Left or top button strip linking Pages 1–7 (`Page navigator` visual in Power BI).

---

## Page 1: Executive Portfolio Overview
*Business Question: What is the high-level scale and health of every business unit in the dataset?*

- **Top Row (5 KPI Cards):**
  1. `[Total Food Orders]` (`2,746`) + `[Cancellation Rate %]` (`5.75%`)
  2. `[Tech Total Revenue (INR)]` (`₹5.12 Cr`)
  3. `[Mobile Total Revenue (INR)]` (`₹76.92 Cr`)
  4. `[Vehicle Total Sales (USD)]` (`$8.29M`)
  5. `[Total Payroll CTC (INR)]` (`₹11.67 Cr` across `100` staff)
- **Middle Row:**
  - **KPI Visual (`Fact_KPI_Trend_2023`):** `Month_Start_Date` vs `[KPI Attainment %]` (`100.81%`, Target `$1.20M` vs Actual `$1.21M`).
  - **Gauge Visuals (3 small gauges or Matrix, `Fact_Salesman_Gauge`):** Quota attainment for `Suraj` (105.0%), `Ajay` (90.0%), `Anil` (55.6%).
- **Bottom Row:**
  - **Clustered Column Chart (`Fact_Team_Monthly_Sales` + `Dim_Sales_Team`):** Sales by Employee (`Jignesh Mhatre` leads at `$137,665`) + **New Slicer** using `Dim_Sales_Team[Image_URL]` (set Data Category = *Image URL*).
  - **Audit Summary Table (`Audit_Data_Quality_Log`):** Transparency panel showing raw vs. clean rows and excluded duplicates/PDFs.

---

## Page 2: Food Delivery Operations (`1 - Practice File 1-To -10-Orders Data`)
*Business Question: Which restaurants, dishes, and membership tiers drive order volume and cancellations?*

- **Slicers:** `Dim_Date[Month_Name]`, `Dim_Restaurant[Cuisine_Type]`, `Dim_Food_Customer[Member_Type]`, `Fact_Food_Orders[Payment_Method]`.
- **KPI Cards:** `[Total Food Orders]` (`2,746`), `[Total Food Units Ordered]` (`15,103`), `[Avg Items per Order]` (`5.50`), `[Cancellation Rate %]` (`5.75%`).
- **Visuals:**
  1. **Line & Stacked Column Chart:** `Dim_Date[Month_Name]` vs `Total Food Orders` (columns) and `Cancellation Rate %` (line) — reveals February volume peak (`792`) & cancellation spike (`6.94%`).
  2. **Clustered Bar Chart:** `Dim_Restaurant[Restaurant_Name]` vs `Total Food Orders` & `Cancelled Orders` — shows Bukhara (`749`) & Saravana Bhavan (`729`) lead volume while Karavalli has the highest cancellation rate (`9.19%`).
  3. **Horizontal Bar Chart (Top/Bottom):** `Dim_Food_Item[Food_Name]` vs `Total Food Units Ordered` — Samosa (`2,427`) & Butter Chicken (`2,044`) vs Paneer Tikka (`96`).
  4. **Donut Chart:** `Dim_Food_Customer[Member_Type]` vs `Total Food Orders` (`Gold 60.67%` vs `Regular 39.33%`).
  5. **Matrix + Drill-Through:** Customer Leaderboard (`Rituraj Desai` with `468` orders on `Regular` tier!) → right-click drill-through to **Customer Order Detail** page.

---

## Page 3: Tech Store & Customer Reviews (`27-28 Tech` & `29-DAX Reviews`)
*Business Question: Which tech products, Indian states, and sales channels perform best, and how do review scores trend?*

- **Slicers:** `Dim_Date[Year_Month]`, `Fact_Tech_Sales[Sales_Channel]`, `Dim_India_State[State]`.
- **KPI Cards:** `[Tech Total Revenue (INR)]` (`₹5.12 Cr`), `[Tech Order Count]` (`1,000`), `[Tech Avg Order Value (INR)]` (`₹51,202`), `[Avg Review Score]` (`5.34 / 10` across `92` rated reviews).
- **Visuals:**
  1. **Clustered Bar Chart:** `Dim_Tech_Product[Product_Name]` vs `Tech Total Revenue (INR)` — External Hard Drive (`₹57.59 L`) leads; Headphones (`₹40.07 L`) trails.
  2. **Line Chart:** `Dim_Date[Year_Month]` vs `Tech Total Revenue (INR)` — peaks in Dec 2023 (`₹49.68 L`).
  3. **Donut Chart:** `Fact_Tech_Sales[Sales_Channel]` (`Store 35.95%`, `Online 33.95%`, `Direct 30.10%`).
  4. **Filled Map / Bar Chart (by `Dim_India_State[State]`):** Top states (`Telangana ₹24.85 L`) vs bottom (`Madhya Pradesh ₹11.43 L`), with custom tooltip showing `[Avg Review Score]` from `Fact_Customer_Reviews`.
  5. **Table:** Payment Type breakdown + Review Status (`True` vs `False`) & missing rating count (`8` unrated).

---

## Page 4: Mobile Sales Analytics (`Day - 30 - Mobile Sales Data`)
*Business Question: Which smartphone brands, models, cities, and age groups drive retail mobile revenue?*

- **Slicers:** `Dim_Date[Year]`, `Dim_Mobile_Model[Brand]`, `Fact_Mobile_Sales[Payment_Method]`, `Fact_Mobile_Sales[Customer Age Group]`.
- **KPI Cards:** `[Mobile Total Revenue (INR)]` (`₹76.92 Cr`), `[Mobile Units Sold]` (`19,150`), `[Mobile Avg Customer Rating]` (`3.69 / 5`), `[Mobile Revenue YoY %]`.
- **Visuals:**
  1. **Clustered Column Chart:** `Dim_Mobile_Model[Brand]` vs `Mobile Total Revenue (INR)` + tooltip `Mobile Avg Customer Rating` (`Apple ₹16.16 Cr` leads revenue; `Xiaomi 3.72` leads rating).
  2. **Line Chart:** `Dim_Date[Year_Month]` vs `Mobile Total Revenue (INR)`.
  3. **Bar Chart (Top 10 Cities):** `Delhi (₹20.39 Cr)` and `Mumbai (₹12.72 Cr)` drive `43.0%` of revenue.
  4. **Clustered Bar Chart:** `Dim_Mobile_Model[Mobile_Model]` vs `Mobile Total Revenue (INR)` (`iPhone SE ₹5.96 Cr` #1; `Redmi 9 ₹4.47 Cr` #15).
  5. **Donut Chart:** `Fact_Mobile_Sales[Customer Age Group]` (`30-44: ₹27.71 Cr`, `45-59: ₹26.87 Cr`, `18-29: ₹22.34 Cr`).

---

## Page 5: Classic Vehicle B2B Sales (`23-24 Vehicle Sales`)
*Business Question: Which product lines, countries, and B2B accounts generate the highest sales and order statuses?*

- **Slicers:** `Dim_Date[Year]`, `Dim_Vehicle_Product[Product_Line]`, `Fact_Vehicle_Sales[Deal_Size]`, `Fact_Vehicle_Sales[Status]`.
- **KPI Cards:** `[Vehicle Total Sales (USD)]` (`$8.29M`), `[Vehicle Order Count]` (`307`), `[Vehicle Shipped Rate %]` (`92.70%`).
- **Visuals:**
  1. **Clustered Bar Chart:** `Dim_Vehicle_Product[Product_Line]` vs `Vehicle Total Sales (USD)` (`Classic Cars $2.97M` vs `Trains $0.20M`).
  2. **Clustered Column Chart:** `Dim_Date[Quarter_Label]` vs `Vehicle Total Sales (USD)` — highlights Q4 seasonality (`$2.65M` across Q4s).
  3. **Map / Bar Chart:** `Dim_Country[Country_Standard]` vs `Vehicle Total Sales (USD)` (`United States $2.99M`, `Spain $1.02M`, `France $0.92M`).
  4. **Table (Top B2B Customers):** `Dim_Vehicle_Customer[Customer_Name]` (`Euro Shopping Channel $766K`, `Mini Gifts Distributors Ltd. $531K`).

---

## Page 6: HR Workforce & Compensation (`26 - Employee_Data`)
*Business Question: How are headcount, payroll CTC, tenure, and performance ratings distributed across departments?*

- **Slicers:** `Dim_Employee[Department]`, `Dim_Employee[Gender]`, `Dim_Employee[Performance_Band]`.
- **KPI Cards:** `[Employee Headcount]` (`100`), `[Total Payroll CTC (INR)]` (`₹11.67 Cr`), `[Avg Employee CTC (INR)]` (`₹11.67 L`), `[Avg Performance Rating]` (`2.75 / 5`).
- **Visuals:**
  1. **Combo Chart:** `Dim_Employee[Department]` vs `Total Payroll CTC (INR)` (bars) and `Avg Performance Rating` (line) — reveals `Sales` has highest avg rating (`3.25`) while `Marketing` has lowest (`2.36`) despite largest headcount (`22`).
  2. **Donut Chart:** `Dim_Employee[Gender]` (`Other 34`, `Male 34`, `Female 32`).
  3. **Scatter Chart:** `Tenure_Years` (X) vs `Annual_CTC_INR` (Y), colored by `Performance_Band`.

---

## Page 7: Marketing ROI & Global Sustainability (`14-Funnel`, `14-Waterfall`, `15-Scatter`, `16-Map`, `16-TreeMap`)
*Business Question: Does ad spend predict daily sales, and what do global sustainability & EU demographic benchmarks show?*

- **Visuals:**
  1. **Scatter Chart (`Fact_Ad_Spend_vs_Sales`, filtered `Is_Valid_Ad_Cost = TRUE`):** `Advertising_Cost_Clean_USD` (X) vs `Sales_Figures_USD` (Y) + Trend line — shows `$2.05M` spend → `$5.07M` sales (`2.47x ROAS`, weak correlation `r = 0.1235`).
  2. **Waterfall Chart (`Fact_EU_Population_Change`):** `Country_Standard` vs `Net EU Population Change (Thousands)` (`+1,074.5k` net; UK `+377.8k` & Germany `+328.3k` vs Romania `-120.8k`).
  3. **Funnel Chart (`Fact_Global_Plastic_Funnel`):** `Step` (sorted by `Stage_Order`) vs `Quantity_Million_Tons` (`290M` produced → `8M` ocean inputs).
  4. **Map Chart (`Fact_Biocapacity_Footprint`):** `Country_Standard` sized by `Biocapacity_gha` (`Brazil 1.81B`) & colored by `Eco_Footprint_Per_Person` (`Qatar 14.4`).
  5. **Treemap (`Fact_CO2_Emissions`):** `Region` → `Country_Standard` sized by `Total Global CO2 (Billion Tonnes)` (`34.82B` total; China `9.92B`, US `5.28B`, India `2.47B`).

---

## Drill-Through & Tooltip Pages (Beginner Setup)
- **Tooltip Page (`TT_State_Summary`):** On Page 3, hovering over any state on the Tech Sales map/bar displays `[Tech Total Revenue (INR)]`, `[Tech Order Count]`, and `[Avg Review Score]` from `Fact_Customer_Reviews`.
- **Drill-Through Page (`DT_Food_Customer`):** Right-clicking any customer on Page 2 (`Rituraj Desai`, `Kartik Patel`, etc.) drills through to their monthly order trend, favorite dishes, and cancellation count.
