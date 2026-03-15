from __future__ import annotations

from pathlib import Path
from typing import Optional
import pandas as pd
from openpyxl import Workbook, load_workbook

def render(df: pd.DataFrame, out_path: Path, template_path: Optional[Path], spec) -> None:
    """Default XLSX renderer.

    Writes the dataframe into a sheet named 'DATA' (clears it if exists).
    Uses template workbook if provided, otherwise creates a new workbook.
    """
    if template_path and template_path.exists():
        wb = load_workbook(template_path)
    else:
        wb = Workbook()

    if "DATA" in wb.sheetnames:
        ws = wb["DATA"]
        ws.delete_rows(1, ws.max_row)
    else:
        ws = wb.create_sheet("DATA")

    ws.append(list(df.columns))
    for row in df.itertuples(index=False, name=None):
        ws.append(list(row))

    wb.save(out_path)
