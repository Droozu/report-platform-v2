from __future__ import annotations
from pathlib import Path
from typing import List
import yaml
from datetime import datetime, timedelta

from report_platform.core.models import ReportSpec, OutputSpec, TelegramSpec, GuardsSpec, SqlParamsSpec

def list_reports(reports_dir: str) -> List[str]:
    p = Path(reports_dir)
    if not p.exists():
        return []
    return sorted([d.name for d in p.iterdir() if d.is_dir() and (d / "report.yaml").exists()])

def build_runtime_dates(spec_params: SqlParamsSpec) -> dict:
    time_from = spec_params.time_from or "09:00:00"
    time_to   = spec_params.time_to or "09:00:00"
    weekend_flag = bool(spec_params.weekend_flag)

    now = datetime.now()

    # today date
    current_day = now.date()
    if weekend_flag and now.weekday() == 0:
        yesterday_day = (now + timedelta(days=-3, hours=0))
    else:
        yesterday_day = (now + timedelta(days=-1, hours=0))

    # строками в твоём формате
    current_date_str = current_day.strftime("%d.%m.%Y")
    yesterday_date_str = yesterday_day.strftime("%d.%m.%Y")

    start_dt = f"{yesterday_date_str} {time_from}"
    end_dt   = f"{current_date_str} {time_to}"

    return {
        "current_day": current_day.strftime("%d.%m.%Y"),
        "yesterday_day": yesterday_day.strftime("%d.%m.%Y"),
        "current_date": current_date_str,
        "yesterday_date": yesterday_date_str,
        "start_dt": start_dt,
        "end_dt": end_dt,
    }

def load_report_spec(reports_dir: str, renderers_dir: str, name: str) -> ReportSpec:
    
    base_dir = Path(reports_dir) / name
    renderers_dir = Path(renderers_dir)
    cfg_path = base_dir / "report.yaml"
    data = yaml.safe_load(cfg_path.read_text(encoding="utf-8"))

    output = OutputSpec(**(data.get("output") or {}))
    telegram = TelegramSpec(**(data.get("telegram") or {}))
    guards = GuardsSpec(**(data.get("guards") or {}))
    sql_params = SqlParamsSpec(**(data.get("sql_params") or {}))

    spec = ReportSpec(
        name=data["name"],
        description=data.get("description", ""),
        db=data.get("db", "main"),
        base_dir=base_dir,
        query_file=data.get("sql_query", "query.sql"),
        params_schema=data.get("params") or {},
        params_runtime={},
        sql_params=sql_params,
        guards=guards,
        output=output,
        renderers_dir=renderers_dir,
        telegram=telegram,
    )
    for k, v in spec.params_schema.items():
        if isinstance(v, dict) and "default" in v:
            spec.params_runtime[k] = v["default"]
    
    spec.params_runtime.update(build_runtime_dates(spec.sql_params))

    return spec
