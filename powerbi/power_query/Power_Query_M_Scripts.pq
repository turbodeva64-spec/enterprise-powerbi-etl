// ============================================================================
// POWER QUERY (M) SCRIPTS - COMPLETE BEGINNER POWER BI PROJECT
// Note: Replace <BASE_PATH> with your extracted folder path, e.g.:
// "<PATH_TO_REPO>\\data\\raw\\"
// Tip for beginners: For the fastest setup, load Cleaned_PowerBI_Dataset.xlsx directly.
// Use the M scripts below to see (or recreate) every cleaning step from raw Excel files.
// ============================================================================

// ----------------------------------------------------------------------------
// 1. FACT_FOOD_ORDERS (Append Jan-Apr 2023 monthly workbooks)
// ----------------------------------------------------------------------------
let
    BasePath = "<BASE_PATH>\1 - Practice File 1-To -10-Orders Data\",
    LoadMonth = (FileName as text, SheetName as text, MonthLabel as text) =>
        let
            Source = Excel.Workbook(File.Contents(BasePath & FileName), null, true),
            Sheet = Source{[Item=SheetName, Kind="Sheet"]}[Data],
            PromotedHeaders = Table.PromoteHeaders(Sheet, [PromoteAllScalars=true]),
            WithMonth = Table.AddColumn(PromotedHeaders, "Source_Month", each MonthLabel, type text)
        in
            WithMonth,
    Jan = LoadMonth("January_23.xlsx", "January_Sales_2023", "2023-01 (January)"),
    Feb = LoadMonth("February_23.xlsx", "February_Sales_2023", "2023-02 (February)"),
    Mar = LoadMonth("March_2023.xlsx", "March_Sales_2023", "2023-03 (March)"),
    Apr = LoadMonth("April_23.xlsx", "April_Sales_2023", "2023-04 (April)"),
    AppendedOrders = Table.Combine({Jan, Feb, Mar, Apr}),
    RenamedCols = Table.RenameColumns(AppendedOrders, {
        {"order_id", "Order_ID"},
        {"orderDate", "Order_Date"},
        {"customer_id", "Customer_ID"},
        {"Resturant_ID", "Restaurant_ID"},
        {"Fooditem", "Food_Item_Code"},
        {"quantity", "Quantity"},
        {"deliver_status", "Delivery_Status"},
        {"payment_method", "Payment_Method"}
    }),
    ChangedTypes = Table.TransformColumnTypes(RenamedCols, {
        {"Order_ID", Int64.Type},
        {"Order_Date", type date},
        {"Customer_ID", Int64.Type},
        {"Restaurant_ID", Int64.Type},
        {"Food_Item_Code", Int64.Type},
        {"Quantity", Int64.Type},
        {"Delivery_Status", type text},
        {"Payment_Method", type text},
        {"Source_Month", type text}
    }),
    RemovedDuplicates = Table.Distinct(ChangedTypes, {"Order_ID"})
in
    RemovedDuplicates

// ----------------------------------------------------------------------------
// 2. DIM_FOOD_CUSTOMER (Standardize 'G'/'R' -> 'Gold'/'Regular')
// ----------------------------------------------------------------------------
let
    Source = Excel.Workbook(File.Contents("<BASE_PATH>\1 - Practice File 1-To -10-Orders Data\Other_Data.xlsx"), null, true),
    Sheet = Source{[Item="Customer Details", Kind="Sheet"]}[Data],
    PromotedHeaders = Table.PromoteHeaders(Sheet, [PromoteAllScalars=true]),
    Renamed = Table.RenameColumns(PromotedHeaders, {
        {"customer_id", "Customer_ID"},
        {"customer_name", "Customer_Name"},
        {"member_Type", "Member_Type"}
    }),
    CleanedTypes = Table.TransformColumnTypes(Renamed, {
        {"Customer_ID", Int64.Type},
        {"Customer_Name", type text},
        {"Member_Type", type text}
    }),
    Trimmed = Table.TransformColumns(CleanedTypes, {{"Customer_Name", Text.Trim, type text}, {"Member_Type", Text.Trim, type text}}),
    StandardizedMember = Table.ReplaceValue(
        Table.ReplaceValue(Trimmed, "G", "Gold", Replacer.ReplaceValue, {"Member_Type"}),
        "R", "Regular", Replacer.ReplaceValue, {"Member_Type"}
    )
in
    StandardizedMember

// ----------------------------------------------------------------------------
// 3. DIM_RESTAURANT (Fix 'Resturant' spelling)
// ----------------------------------------------------------------------------
let
    Source = Excel.Workbook(File.Contents("<BASE_PATH>\1 - Practice File 1-To -10-Orders Data\Other_Data.xlsx"), null, true),
    Sheet = Source{[Item="Resturant_Details", Kind="Sheet"]}[Data],
    PromotedHeaders = Table.PromoteHeaders(Sheet, [PromoteAllScalars=true]),
    Renamed = Table.RenameColumns(PromotedHeaders, {
        {"Resturant_Code", "Restaurant_ID"},
        {"Resturant_Name", "Restaurant_Name"},
        {"Resturant_type", "Cuisine_Type"}
    }),
    Typed = Table.TransformColumnTypes(Renamed, {
        {"Restaurant_ID", Int64.Type},
        {"Restaurant_Name", type text},
        {"Cuisine_Type", type text}
    })
in
    Typed

// ----------------------------------------------------------------------------
// 4. FACT_TECH_SALES (Trim 'Khora ' whitespace; parse Sales Date; exclude duplicate 29-DAX file)
// ----------------------------------------------------------------------------
let
    Source = Excel.Workbook(File.Contents("<BASE_PATH>\27 To 28 - Tech_Products_Sales_Data.xlsx"), null, true),
    Sheet = Source{[Item="TechyStore Sales_Data", Kind="Sheet"]}[Data],
    Promoted = Table.PromoteHeaders(Sheet, [PromoteAllScalars=true]),
    Renamed = Table.RenameColumns(Promoted, {
        {"Transaction ID", "Transaction_ID"},
        {"Product", "Product_Name"},
        {"Unit Price (INR)", "Unit_Price_INR"},
        {"Sales Date", "Sales_Date"},
        {"Customer Name", "Customer_Name"},
        {"Sales Channel", "Sales_Channel"},
        {"Payment Type", "Payment_Type"},
        {"Total Sale (INR)", "Total_Sale_INR"}
    }),
    TrimmedCity = Table.TransformColumns(Renamed, {{"City", Text.Trim, type text}}),
    Typed = Table.TransformColumnTypes(TrimmedCity, {
        {"Transaction_ID", type text},
        {"Product_Name", type text},
        {"Quantity", Int64.Type},
        {"Unit_Price_INR", Int64.Type},
        {"Sales_Date", type date},
        {"Customer_Name", type text},
        {"City", type text},
        {"State", type text},
        {"Country", type text},
        {"Sales_Channel", type text},
        {"Payment_Type", type text},
        {"Total_Sale_INR", Int64.Type}
    })
in
    Typed

// ----------------------------------------------------------------------------
// 5. FACT_CUSTOMER_REVIEWS (Preserve 8 nulls cleanly + add Has_Rating flag)
// ----------------------------------------------------------------------------
let
    Source = Excel.Workbook(File.Contents("<BASE_PATH>\29-DAX - 2 - Customer Reviews.xlsx"), null, true),
    Sheet = Source{[Item="Sheet1", Kind="Sheet"]}[Data],
    Promoted = Table.PromoteHeaders(Sheet, [PromoteAllScalars=true]),
    Renamed = Table.RenameColumns(Promoted, {
        {"Customer ID", "Customer_ID"},
        {"Customer Name", "Customer_Name"},
        {"Review Date", "Review_Date"},
        {"Review Points", "Review_Points"},
        {"Review Status", "Review_Status"}
    }),
    Typed = Table.TransformColumnTypes(Renamed, {
        {"Customer_ID", Int64.Type},
        {"Customer_Name", type text},
        {"Review_Date", type date},
        {"Review_Points", Int64.Type},
        {"State", type text},
        {"Review_Status", type logical}
    }),
    AddedFlag = Table.AddColumn(Typed, "Has_Rating", each [Review_Points] <> null, type logical)
in
    AddedFlag

// ----------------------------------------------------------------------------
// 6. FACT_MOBILE_SALES (Build Sale_Date from Y/M/D, standardize Day_Name, compute Total_Revenue_INR)
// ----------------------------------------------------------------------------
let
    Source = Excel.Workbook(File.Contents("<BASE_PATH>\30 - Project - All Practice files\Day - 30 - Mobile Sales Data.xlsx"), null, true),
    Sheet = Source{[Item="Sheet1", Kind="Sheet"]}[Data],
    Promoted = Table.PromoteHeaders(Sheet, [PromoteAllScalars=true]),
    TypedBase = Table.TransformColumnTypes(Promoted, {
        {"Transaction ID", Int64.Type}, {"Day", Int64.Type}, {"Month", Int64.Type}, {"Year", Int64.Type},
        {"Units Sold", Int64.Type}, {"Price Per Unit", type number}, {"Customer Age", Int64.Type}, {"Customer Ratings", Int64.Type}
    }),
    AddedDate = Table.AddColumn(TypedBase, "Sale_Date", each #date([Year], [Month], [Day]), type date),
    AddedFullDayName = Table.AddColumn(AddedDate, "Day_Name_Clean", each Date.DayOfWeekName([Sale_Date]), type text),
    AddedRevenue = Table.AddColumn(AddedFullDayName, "Total_Revenue_INR", each Number.Round([Units Sold] * [Price Per Unit], 2), type number),
    RemovedOldCols = Table.RemoveColumns(AddedRevenue, {"Day", "Month", "Year", "Day Name"}),
    Renamed = Table.RenameColumns(RemovedOldCols, {
        {"Transaction ID", "Transaction_ID"},
        {"Day_Name_Clean", "Day_Name"},
        {"Mobile Model", "Mobile_Model"},
        {"Units Sold", "Units_Sold"},
        {"Price Per Unit", "Price_Per_Unit_INR"},
        {"Customer Name", "Customer_Name"},
        {"Customer Age", "Customer_Age"},
        {"Payment Method", "Payment_Method"},
        {"Customer Ratings", "Customer_Ratings"}
    })
in
    Renamed

// ----------------------------------------------------------------------------
// 7. FACT_VEHICLE_SALES (Parse mixed ORDERDATE, PostalCode to text, handle nulls, Total_Sales_USD)
// ----------------------------------------------------------------------------
let
    Source = Excel.Workbook(File.Contents("<BASE_PATH>\23-24 Parts - Vehicle Product Sales Data - Copy.xlsx"), null, true),
    Sheet = Source{[Item="Sales_Data1", Kind="Sheet"]}[Data],
    Promoted = Table.PromoteHeaders(Sheet, [PromoteAllScalars=true]),
    ParsedDate = Table.TransformColumns(Promoted, {{"ORDERDATE", each Date.From(DateTimeZone.From(_)), type date}}),
    PostalText = Table.TransformColumnTypes(ParsedDate, {{"POSTALCODE", type text}, {"QUANTITYORDERED", Int64.Type}, {"PRICEEACH", type number}}),
    FillNulls = Table.ReplaceValue(
        Table.ReplaceValue(PostalText, null, "Not Provided", Replacer.ReplaceValue, {"ADDRESSLINE2", "POSTALCODE"}),
        null, "Not Applicable", Replacer.ReplaceValue, {"STATE"}
    ),
    StdCountry = Table.ReplaceValue(
        Table.ReplaceValue(FillNulls, "USA", "United States", Replacer.ReplaceValue, {"COUNTRY"}),
        "UK", "United Kingdom", Replacer.ReplaceValue, {"COUNTRY"}
    ),
    AddedTotal = Table.AddColumn(StdCountry, "Total_Sales_USD", each Number.Round([QUANTITYORDERED] * [PRICEEACH], 2), type number)
in
    AddedTotal

// ----------------------------------------------------------------------------
// 8. FACT_AD_SPEND_VS_SALES (Numeric Day_Number + flag negative Day21 Ad Cost)
// ----------------------------------------------------------------------------
let
    Source = Excel.Workbook(File.Contents("<BASE_PATH>\15 - Scatter_Chart_Data.xlsx"), null, true),
    Sheet = Source{[Item="Sheet1", Kind="Sheet"]}[Data],
    Promoted = Table.PromoteHeaders(Sheet, [PromoteAllScalars=true]),
    Renamed = Table.RenameColumns(Promoted, {
        {"Days", "Day_Label"},
        {"Advertising Costs ($)", "Advertising_Cost_Raw_USD"},
        {"Sales Figures ($)", "Sales_Figures_USD"}
    }),
    Typed = Table.TransformColumnTypes(Renamed, {{"Day_Label", type text}, {"Advertising_Cost_Raw_USD", type number}, {"Sales_Figures_USD", type number}}),
    AddedDayNum = Table.AddColumn(Typed, "Day_Number", each Int64.From(Text.Replace([Day_Label], "Day", "")), Int64.Type),
    AddedValidFlag = Table.AddColumn(AddedDayNum, "Is_Valid_Ad_Cost", each [Advertising_Cost_Raw_USD] >= 0, type logical),
    AddedCleanAd = Table.AddColumn(AddedValidFlag, "Advertising_Cost_Clean_USD", each if [Advertising_Cost_Raw_USD] >= 0 then [Advertising_Cost_Raw_USD] else null, type number)
in
    AddedCleanAd

// ----------------------------------------------------------------------------
// 9. FACT_EU_POPULATION_CHANGE (Fix typo + remove summary row 'Population Increase')
// ----------------------------------------------------------------------------
let
    Source = Excel.Workbook(File.Contents("<BASE_PATH>\14 - Data for WaterFall Chart.xlsx"), null, true),
    Sheet = Source{[Item="Sheet1", Kind="Sheet"]}[Data],
    Promoted = Table.PromoteHeaders(Sheet, [PromoteAllScalars=true]),
    Renamed = Table.RenameColumns(Promoted, {
        {"Member States", "Country_Source"},
        {"Poplultion(Thousands)", "Population_Change_Thousands"}
    }),
    FilteredOutTotalRow = Table.SelectRows(Renamed, each [Country_Source] <> "Population Increase"),
    Typed = Table.TransformColumnTypes(FilteredOutTotalRow, {{"Country_Source", type text}, {"Population_Change_Thousands", type number}})
in
    Typed
