"""Excel workbook reading and styled multi-sheet output writing."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any, Sequence

import openpyxl
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter


@dataclass(frozen=True)
class SheetSpec:
    """Definition of a single cleaned worksheet to write."""

    name: str
    columns: list[str]
    rows: list[list[Any]]


def read_excel_sheet(
    base_dir: Path,
    relative_path: str | Path,
    sheet_name: str,
) -> tuple[tuple[Any, ...], list[tuple[Any, ...]]]:
    """Read non-empty data rows from an Excel worksheet with explicit validation."""
    workbook_path = base_dir / relative_path
    if not workbook_path.is_file():
        raise FileNotFoundError(f"Source workbook not found: {workbook_path}")

    wb = openpyxl.load_workbook(workbook_path, data_only=True, read_only=True)
    try:
        if sheet_name not in wb.sheetnames:
            raise ValueError(
                f"Sheet {sheet_name!r} not found in {workbook_path.name}. "
                f"Available sheets: {wb.sheetnames}"
            )
        ws = wb[sheet_name]
        all_rows = list(ws.iter_rows(values_only=True))
    finally:
        wb.close()

    if not all_rows:
        raise ValueError(f"Worksheet {sheet_name!r} in {workbook_path.name} is empty")

    headers = all_rows[0]
    data_rows = [
        row
        for row in all_rows[1:]
        if any(cell is not None and str(cell).strip() != "" for cell in row)
    ]
    return headers, data_rows


def write_cleaned_workbook(output_path: Path, sheets: Sequence[SheetSpec]) -> Path:
    """Write formatted Dimension and Fact worksheets to ``output_path``."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    wb = openpyxl.Workbook()
    wb.remove(wb.active)

    header_fill = PatternFill(start_color="1F4E78", end_color="1F4E78", fill_type="solid")
    header_font = Font(color="FFFFFF", bold=True, size=10)
    header_align = Alignment(horizontal="center", vertical="center")

    for spec in sheets:
        ws = wb.create_sheet(title=spec.name[:31])
        ws.append(spec.columns)
        for cell in ws[1]:
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = header_align
        for row in spec.rows:
            ws.append(row)
        ws.freeze_panes = "A2"

        for col_idx, col_name in enumerate(spec.columns, start=1):
            max_len = len(str(col_name))
            for row in spec.rows[:50]:
                if col_idx - 1 < len(row) and row[col_idx - 1] is not None:
                    max_len = max(max_len, len(str(row[col_idx - 1])))
            ws.column_dimensions[get_column_letter(col_idx)].width = min(max_len + 4, 42)

    wb.save(output_path)
    return output_path
