from __future__ import annotations

import logging
import importlib
from pathlib import Path
from typing import Protocol, Sequence
import pandas as pd

from report_platform.core.models import ReportSpec, RunResult, SqlParamsSpec
from report_platform.core.errors import QueryError, DeliveryError
from report_platform.core.guards import ensure_safe_sql
from report_platform.core.rendering import render_artifact
from report_platform.core.utils import load_module_from_path


log = logging.getLogger("report_platform.pipeline")

class DBClient(Protocol):
    def query_df(self, sql: str, params: Sequence) -> pd.DataFrame: ...

class Telegram(Protocol):
    def send_message(self, text: str, chat_id: str | None = None) -> None: ...
    def send_file(self, path: str, caption: str = "", chat_id: str | None = None) -> None: ...

class Store(Protocol):
    def out_dir(self) -> Path: ...

def _build_param_tuple(spec: ReportSpec) -> tuple:
    if not spec.sql_params.order:
        return tuple()
    missing = [p for p in spec.sql_params.order if p not in spec.params_runtime]
    if missing:
        raise QueryError(f"Missing runtime params for sql_params.order: {missing}")
    return tuple(spec.params_runtime[p] for p in spec.sql_params.order)


def run_report(spec: ReportSpec, db: DBClient, telegram: Telegram, store: Store, dry_run: bool = False) -> RunResult:
    sql_path = spec.base_dir / spec.query_file
    sql = sql_path.read_text(encoding="utf-8")
    
    if spec.params_runtime is None:
        spec.params_runtime = {}

    sql_params = _build_param_tuple(spec)

    if spec.guards.allow_only_select:
        ensure_safe_sql(sql, require_select_or_with=spec.guards.require_select_or_with)
    log.info(sql, extra={"report": spec.name, "params": spec.params_runtime})


    log.info("Executing report", extra={"report": spec.name, "params": spec.params_runtime})
    
    try:
        df = db.query_df(sql=sql, params=sql_params)
    except Exception as e:
        raise QueryError(f"DB query failed: {e}") from e

    rows = int(len(df.index))

    artifact_path = None


    try:
        if spec.output.renderer:
            # динамически загружаем модуль
            renderer_module = importlib.import_module(f"report_platform.reports.renderers.{spec.output.renderer}")

            if not hasattr(renderer_module, "render"):
                raise QueryError(f"Renderer '{spec.output.renderer}' не содержит функцию render()")

            artifact = renderer_module.render(df, store.out_dir(), spec)
        else:
            artifact = render_artifact(spec, df, store.out_dir())

        artifact_path = str(artifact) if artifact else None

    except Exception as e:
        raise QueryError(f"Artifact rendering failed: {e}") from e

    delivered = False

    if spec.telegram.enabled and (not dry_run):
        try:
            caption = spec.telegram.caption.format(**spec.params_runtime)
            chat_id = spec.telegram.chat_id
            if artifact_path:
                telegram.send_file(artifact_path, caption=caption, chat_id=chat_id)
            else:
                telegram.send_message(caption or f"Report {spec.name} done. Rows={rows}", chat_id=chat_id)
            delivered = True
        except Exception as e:
            raise DeliveryError(f"Telegram delivery failed: {e}") from e

    return RunResult(rows=rows, artifact_path=artifact_path, delivered=delivered)
