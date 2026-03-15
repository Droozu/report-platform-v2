from __future__ import annotations
from datetime import datetime
from pathlib import Path
from typing import Optional
import pandas as pd
import tempfile

from report_platform.core.models import ReportSpec

def format_filename(pattern: str) -> str:
    now = datetime.now()
    return (
        pattern.replace("{date}", now.strftime("%Y-%m-%d"))
        .replace("{time}", now.strftime("%H-%M-%S"))
    )

def render_artifact(spec: ReportSpec, df: pd.DataFrame, out_dir: Path) -> Optional[Path]:
    out_dir.mkdir(parents=True, exist_ok=True)
    if spec.output.type == "none":
        return None

    filename = format_filename(spec.output.filename)
    final_path = out_dir / filename

    # atomic write: write to temp file in same dir, then replace
    with tempfile.NamedTemporaryFile(dir=out_dir, delete=False, suffix=".tmp") as tmp:
        tmp_path = Path(tmp.name)

    try:
        if spec.output.type == "csv":
            df.to_csv(tmp_path, index=False)
        else:
            from report_platform.infra.excel.renderer import render_xlsx
            template_path = (spec.base_dir / spec.output.template) if spec.output.template else None
            render_xlsx(df=df, out_path=tmp_path, template_path=template_path)
        tmp_path.replace(final_path)
        return final_path
    finally:
        if tmp_path.exists():
            # if replace failed
            try:
                tmp_path.unlink()
            except Exception:
                pass
