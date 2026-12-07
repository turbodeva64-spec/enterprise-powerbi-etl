# Changelog

All notable changes to this project are documented in this file.

## [1.0.0] - 2026-12-07
### Added
- Modular `enterprise_bi_etl` Python package (`cleaners`, `config_loader`, `excel_io`, `pipeline`, `cli`, and 4 domain modules).
- YAML configuration (`config/pipeline_config.yaml`) and `.env.example` overrides.
- CLI runner (`scripts/run_pipeline.py` and `enterprise-bi-etl`) supporting `--input-dir`, `--zip`, `--output`, `--config`, and `--verbose`.
- Zip-Slip path traversal protection in `safe_extract_zip`.
- Referential integrity validator covering 21 Star/Galaxy Schema foreign-key links.
- Comprehensive `pytest` suite (`test_cleaners.py`, `test_pipeline_unit.py`, `test_real_dataset.py`) and GitHub Actions CI workflow.
- Complete Power BI documentation (`docs/`), Power Query M scripts (`powerbi/power_query/`), and DAX measures (`powerbi/dax/`).
