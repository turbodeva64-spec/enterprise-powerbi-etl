# Enterprise Multi-Domain Power BI ETL & Analytics Suite

A modular, tested Python ETL pipeline and beginner-friendly **Power BI Star / Galaxy Schema** analytics repository that transforms **19 raw Excel workbooks (22 worksheets)** across 7 business domains into a clean, referentially intact 26-sheet Excel model with complete Power Query M scripts, DAX measures, and dashboard blueprints.

---

## Project Overview

Operational Excel files frequently arrive with fragmented monthly tabs, header typos (`Resturant`, `Targe`, `Poplultion`, `desgination`), mixed date/string formats, abbreviated codes (`G`/`R`, `Sat`/`Saturday`), embedded summary rows (`Population Increase`), duplicate exports (`29-DAX - Tech_Products_Sales_Data.xlsx`), and negative metric anomalies.

This repository provides:
1. A **production-structured Python ETL package (`enterprise_bi_etl`)** with YAML configuration, ZIP extraction safety (Zip-Slip protection), domain modules, and automated referential-integrity validation.
2. A **complete Power BI BI layer** (`powerbi/power_query/`, `powerbi/dax/`, `docs/`) designed for freshers, data analysts, and portfolio demonstrations.

---

## Features

- **Multi-Domain Star / Galaxy Schema:** Links 13 fact tables through 3 conformed dimensions (`Dim_Date`, `Dim_Country`, `Dim_India_State`) and 9 domain dimensions (`21` verified `1:*` single-direction relationships).
- **Automated Data Quality & Audit Trail:**
  - Appends Jan–Apr 2023 Food Delivery Orders (`2,746` rows) with deduplication.
  - Excludes an exact 1,000-row duplicate Tech Sales workbook to prevent 2× revenue inflation.
  - Removes the embedded `'Population Increase'` summary row from EU Waterfall data.
  - Flags `Day21` negative ad spend (`-$423.92`) and ambiguous duplicate `'Congo'` CO2 rows without fabricating data.
  - Standardizes country synonyms (`USA` → `United States`, `UK` → `United Kingdom`, `Czech Republic` → `Czechia`), loyalty tiers (`G`/`R` → `Gold`/`Regular`), trailing whitespace (`'Khora '`), and abbreviated weekday names.
- **26-Sheet Styled Output Workbook:** Generates `data/processed/Cleaned_PowerBI_Dataset.xlsx` with `Audit_Data_Quality_Log`.
- **Automated Testing & CI:** Unit, synthetic integration, real-dataset integration tests (`pytest`), and `ruff` linting via GitHub Actions.

---

## Technologies Used

- **Python 3.10+** (`openpyxl`, `PyYAML`, `argparse`, `logging`)
- **Power BI Desktop** (Power Query M, DAX, Data Modeling, Interactive Visuals)
- **Testing & Quality:** `pytest`, `ruff`, GitHub Actions CI

---

## Repository Structure

```text
enterprise-powerbi-etl/
├── .github/workflows/ci.yml              # GitHub Actions CI (ruff + pytest)
├── config/pipeline_config.yaml           # Paths, calendar bounds, and standardization maps
├── data/
│   ├── raw/                              # 19 source Excel workbooks (PDFs/images excluded)
│   └── processed/                        # Output Cleaned_PowerBI_Dataset.xlsx
├── docs/
│   ├── Dashboard_Design_Guide.md         # 7-page dashboard visual & drill-through blueprint
│   ├── Data_Dictionary.md                # All 26 tables and columns documented
│   ├── Data_Model_Diagram.md             # Mermaid ER diagram & 21 relationship rules
│   ├── Power_BI_Implementation_Guide.md  # Step-by-step Power BI Desktop build guide
│   └── Project_Documentation.md          # Complete 12-section portfolio report
├── powerbi/
│   ├── dax/DAX_Measures_Collection.dax   # DAX measures & calculated columns with examples
│   └── power_query/Power_Query_M_Scripts.pq # Power Query M cleaning scripts
├── scripts/run_pipeline.py               # Convenience CLI runner
├── src/enterprise_bi_etl/                # Modular Python ETL package
│   ├── cleaners.py                       # Pure parsing, standardization & ZIP safety helpers
│   ├── config_loader.py                  # YAML + env + CLI config resolver
│   ├── excel_io.py                       # Validated Excel reader & styled writer
│   ├── pipeline.py                       # Orchestration, Dim_Date, and FK validation
│   ├── cli.py                            # CLI entrypoint
│   └── domains/                          # Domain-specific ETL modules
├── tests/                                # Unit, synthetic & real-data pytest suite
├── .env.example
├── .gitignore
├── CHANGELOG.md
├── CONTRIBUTING.md
├── LICENSE
├── pyproject.toml
└── requirements.txt
```

---

## Installation Instructions

1. **Clone the repository:**
   ```bash
   git clone <YOUR_GITHUB_REPOSITORY_URL>
   cd enterprise-powerbi-etl
   ```

2. **Create and activate a virtual environment:**
   ```bash
   # Windows (PowerShell)
   python -m venv .venv
   .venv\Scripts\Activate.ps1

   # macOS / Linux
   python3 -m venv .venv
   source .venv/bin/activate
   ```

3. **Install dependencies and package in editable mode:**
   ```bash
   pip install -r requirements.txt
   pip install -e .
   ```

---

## Configuration

Pipeline settings live in [`config/pipeline_config.yaml`](config/pipeline_config.yaml):
- `paths.raw_data_dir`: Directory containing raw `.xlsx` workbooks (`data/raw`).
- `paths.output_workbook`: Output Excel workbook path (`data/processed/Cleaned_PowerBI_Dataset.xlsx`).
- `calendar`: `start_date`, `end_date`, and `hr_reference_date`.
- `standardization`: Country synonyms, loyalty tier mappings, and region mappings.

You can also override paths via environment variables (see [`.env.example`](.env.example)):
- `BI_RAW_DIR`
- `BI_OUTPUT_XLSX`
- `BI_CONFIG_PATH`

---

## How to Run the Project

### 1. Run the Python ETL Pipeline
Using the default `data/raw` directory:
```bash
python scripts/run_pipeline.py --verbose
```
Or using the installed console script:
```bash
enterprise-bi-etl --verbose
```

### 2. Run with a Custom Directory or ZIP Archive
```bash
# Process a custom directory
python scripts/run_pipeline.py --input-dir path/to/raw_excel --output path/to/output.xlsx --verbose

# Or extract and process directly from a ZIP archive
python scripts/run_pipeline.py --zip path/to/Notes_Files.zip --output data/processed/Cleaned_PowerBI_Dataset.xlsx --verbose
```

### 3. Build the Interactive Dashboard in Power BI Desktop
Follow [`docs/Power_BI_Implementation_Guide.md`](docs/Power_BI_Implementation_Guide.md) to load `data/processed/Cleaned_PowerBI_Dataset.xlsx`, apply the 21 relationships in [`docs/Data_Model_Diagram.md`](docs/Data_Model_Diagram.md), paste the DAX from [`powerbi/dax/DAX_Measures_Collection.dax`](powerbi/dax/DAX_Measures_Collection.dax), and build the 7 dashboard pages from [`docs/Dashboard_Design_Guide.md`](docs/Dashboard_Design_Guide.md).

---

## Testing & Linting

Run the full test suite and linter:
```bash
pytest
ruff check src tests scripts
```

- **Unit tests (`tests/test_cleaners.py`)**: Date parsing, country/member standardization, type coercion, and Zip-Slip traversal protection.
- **Integration tests (`tests/test_pipeline_unit.py`)**: End-to-end synthetic multi-workbook cleaning, orphan-FK detection, and CLI `--zip` execution.
- **Real-data validation (`tests/test_real_dataset.py`)**: Verifies exact row counts and 100% referential integrity across all 26 output sheets from `data/raw/`.

---

## Dashboard Pages & Visuals

The dashboard blueprint ([`docs/Dashboard_Design_Guide.md`](docs/Dashboard_Design_Guide.md)) covers 7 pages:
1. **Executive Portfolio Overview** (KPI cards, 2023 Target Attainment, Sales Rep Gauges, Audit Log)
2. **Food Delivery Operations** (Monthly order/cancellation trends, Restaurant performance, Gold vs. Regular split, Customer drill-through)
3. **Tech Store & Customer Reviews** (Product/channel revenue, State map with review score tooltip)
4. **Mobile Sales Analytics** (Brand/model rankings, City concentration, Age bracket breakdown)
5. **Classic Vehicle B2B Sales** (Product lines, Q4 seasonality, Global country sales, Top B2B accounts)
6. **HR Workforce & Compensation** (Department CTC vs. Performance Rating, Tenure scatter)
7. **Marketing ROI & Global Sustainability** (Ad Spend ROAS scatter, EU Population waterfall, Plastic funnel, Biocapacity map, CO2 treemap)

---

## Contribution Guidelines

See [`CONTRIBUTING.md`](CONTRIBUTING.md) for branch conventions, testing requirements, and pull request guidelines.

## License

This project is licensed under the MIT License — see [`LICENSE`](LICENSE) for details.
