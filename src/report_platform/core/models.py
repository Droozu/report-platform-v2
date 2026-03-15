from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, Optional, Literal, List

OutputType = Literal["xlsx", "csv", "none"]

@dataclass
class OutputSpec:
    type: OutputType = "xlsx"
    template: Optional[str] = None
    filename: str = "report_{date}_{time}.xlsx"
    renderer: str | None = None
    data_model: Optional[str] = None


@dataclass
class TelegramSpec:
    enabled: bool = True
    chat_id: str | None = None   # <-- добавили
    caption: str = ""

@dataclass
class GuardsSpec:
    allow_only_select: bool = True
    require_select_or_with: bool = True

@dataclass
class SqlParamsSpec:
    order: List[str] = field(default_factory=list)  # order of parameters for '?' placeholders
    weekend_flag: bool = False  # if true, build_runtime_dates will set date params to last weekend
    time_from: str = "09:00:00"  # default time_from for date params
    time_to: str = "09:00:00"    # default time_to for date params

@dataclass
class ReportSpec:
    name: str
    description: str = ""
    db: str = "main"

    base_dir: Path = Path(".")
    query_file: str = "query.sql"
    renderers_dir: Path = Path(".")


    params_schema: Dict[str, Any] = field(default_factory=dict)
    params_runtime: Dict[str, Any] = field(default_factory=dict)



    sql_params: SqlParamsSpec = field(default_factory=SqlParamsSpec)
    guards: GuardsSpec = field(default_factory=GuardsSpec)
    output: OutputSpec = field(default_factory=OutputSpec)
    telegram: TelegramSpec = field(default_factory=TelegramSpec)

@dataclass
class RunResult:
    rows: int
    artifact_path: Optional[str] = None
    delivered: bool = False
