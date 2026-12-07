# Step-by-Step Power BI Desktop Implementation Guide

> **Note on `.pbix` File Generation:** Direct binary `.pbix` file creation is not supported outside Microsoft Power BI Desktop because `.pbix` embeds a proprietary compressed Analysis Services Tabular (VertiPaq) database. Instead, you have the complete prepared Excel dataset ([Cleaned_PowerBI_Dataset.xlsx](../data/processed/Cleaned_PowerBI_Dataset.xlsx)), Power Query M code ([Power_Query_M_Scripts.pq](../powerbi/power_query/Power_Query_M_Scripts.pq)), and DAX collection ([DAX_Measures_Collection.dax](../powerbi/dax/DAX_Measures_Collection.dax)) to build your `.pbix` in ~20 minutes.

---

## Step 1: Load the Cleaned Dataset into Power BI Desktop
1. Open **Power BI Desktop**.
2. Click **Get Data** → **Excel workbook**.
3. Browse to `Cleaned_PowerBI_Dataset.xlsx` and click **Open**.
4. In the **Navigator** window, select all **25 data sheets** (`Dim_Date` through `Fact_Global_Plastic_Funnel`, plus `Audit_Data_Quality_Log` if desired) and click **Transform Data** (not Load yet, so you can verify data types).

> **Optional Learning Path (Raw Files):** If you want to practice cleaning the raw files yourself, open **Home → New Source → Blank Query → Advanced Editor** and paste the queries from [Power_Query_M_Scripts.pq](../powerbi/power_query/Power_Query_M_Scripts.pq), updating `<BASE_PATH>` to your `raw_extracted\All Practice_Notes Files` folder.

---

## Step 2: Verify Data Types & Sort Keys in Power Query
1. Check every date column (`Dim_Date[Date]`, `Fact_Food_Orders[Order_Date]`, `Fact_Tech_Sales[Sales_Date]`, `Fact_Customer_Reviews[Review_Date]`, `Fact_Mobile_Sales[Sale_Date]`, `Fact_Vehicle_Sales[Order_Date]`, `Fact_KPI_Trend_2023[Month_Start_Date]`, `Fact_Team_Monthly_Sales[Month_Start_Date]`) is set to **Date**.
2. Ensure `Dim_Vehicle_Customer[Postal_Code]` is **Text** (not Whole Number).
3. Click **Home → Close & Apply**.

---

## Step 3: Build Relationships in Model View
1. Click the **Model view** icon on the left sidebar.
2. First, click **Manage Relationships** → delete any incorrect auto-detected relationships if Power BI guessed wrong.
3. Create the **21 `1:*` Single-direction relationships** listed in [Data_Model_Diagram.md](Data_Model_Diagram.md) by dragging the Dimension primary key onto the Fact foreign key:
   - `Dim_Date[Date]` → all 7 dated fact date columns.
   - `Dim_Country[Country_Standard]` → `Fact_Vehicle_Sales`, `Fact_Biocapacity_Footprint`, `Fact_CO2_Emissions`, `Fact_EU_Population_Change`.
   - `Dim_India_State[State]` → `Fact_Tech_Sales`, `Fact_Customer_Reviews`.
   - Domain dimensions (`Dim_Food_Item`, `Dim_Food_Customer`, `Dim_Restaurant`, `Dim_Tech_Product`, `Dim_Mobile_Model`, `Dim_Vehicle_Product`, `Dim_Vehicle_Customer`, `Dim_Sales_Team`) → their respective Fact tables.
4. Select `Dim_Date` → right-click → **Mark as date table** → choose `Date`.

---

## Step 4: Configure Column Sorting & Data Categories (Table View)
1. In **Table view**, select `Dim_Date[Month_Name]` → **Column tools → Sort by column → `Month_Num`**.
2. Select `Dim_Date[Year_Month]` → **Sort by column → `Year_Month_Sort`**.
3. Select `Fact_Global_Plastic_Funnel[Step]` → **Sort by column → `Stage_Order`**.
4. Select `Fact_Ad_Spend_vs_Sales[Day_Label]` → **Sort by column → `Day_Number`**.
5. Select `Dim_Sales_Team[Image_URL]` → **Data category → Image URL**.
6. Select `Dim_Country[Country_Standard]` → **Data category → Country**; `Dim_India_State[State]` → **State or Province**.

---

## Step 5: Add DAX Measures & Calculated Columns
1. Create a dedicated measures table (optional best practice): **Home → Enter Data** → name it `_Measures` → **Load**.
2. For each formula in [DAX_Measures_Collection.dax](../powerbi/dax/DAX_Measures_Collection.dax):
   - Select `_Measures` → **New measure** → paste the DAX formula → press **Enter**.
   - For the calculated column `Customer Age Group`, select `Fact_Mobile_Sales` → **New column** → paste the `SWITCH(TRUE(), ...)` formula.
3. Format currency measures (`₹ #,##0` or `$#,##0.00`), percentage measures (`0.00%`), and integer counts (`#,##0`).

---

## Step 6: Build the 7 Dashboard Pages
Follow the visual specs in [Dashboard_Design_Guide.md](Dashboard_Design_Guide.md):
- Create Pages 1–7, add a **Page navigator** (`Insert → Buttons → Navigator → Page navigator`) for 1-click switching.
- Set Page `TT_State_Summary` (**Page information → Allow use as tooltip = On**) and `DT_Food_Customer` (**Drill-through → add `Dim_Food_Customer[Customer_Name]`**).
- Save as `Enterprise_MultiDomain_BI_Project.pbix`.
