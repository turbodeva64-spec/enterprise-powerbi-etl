# Contributing to Enterprise Multi-Domain Power BI ETL

Thank you for contributing! Please follow these guidelines to keep the codebase clean and reliable.

## Development Setup
1. Fork and clone the repository.
2. Create a virtual environment and install dependencies:
   ```bash
   pip install -r requirements.txt
   pip install -e .
   ```
3. Make sure existing tests and linting pass before making changes:
   ```bash
   pytest
   ruff check src tests scripts
   ```

## Coding Standards
- Follow PEP 8 formatting (line length `100`, managed via `ruff`).
- Add type annotations and docstrings to new public functions and modules.
- Never hardcode local machine paths (`C:\Users\...`), credentials, or API keys.
- Add unit or integration tests under `tests/` for every new transformation rule or bug fix.

## Pull Request Checklist
- [ ] `pytest` passes with zero failures or skipped unit assertions.
- [ ] `ruff check src tests scripts` reports zero errors.
- [ ] Documentation (`README.md`, `docs/Data_Dictionary.md`, `CHANGELOG.md`) is updated if schemas or CLI options changed.
