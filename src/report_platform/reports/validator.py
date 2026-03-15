from __future__ import annotations

from report_platform.core.errors import ValidationError
from report_platform.core.guards import ensure_safe_sql
from report_platform.core.models import ReportSpec

def validate_report_spec(spec: ReportSpec) -> None:
    sql_path = spec.base_dir / spec.query_file
    if not sql_path.exists():
        raise ValidationError(f"SQL file not found: {sql_path}")

    if spec.output.type == "xlsx":
        if not spec.output.template:
            raise ValidationError("output.template is required for xlsx output (or set output.type=csv/none).")
        tpl = spec.base_dir / spec.output.template
        if not tpl.exists():
            raise ValidationError(f"Excel template not found: {tpl}")

    sql = sql_path.read_text(encoding="utf-8")
    if spec.guards.allow_only_select:
        ensure_safe_sql(sql, require_select_or_with=spec.guards.require_select_or_with)

    if spec.telegram.enabled and not spec.telegram.chat_id:
        raise ValidationError("telegram.chat_id is required when telegram.enabled=true")

    # validate sql_params.order matches params defined / runtime defaults
    for p in spec.sql_params.order:
        if p not in spec.params_schema and p not in spec.params_runtime:
            raise ValidationError(f"sql_params.order refers to unknown param '{p}'")

    for k, schema in (spec.params_schema or {}).items():
        if isinstance(schema, dict) and k in spec.params_runtime:
            v = spec.params_runtime[k]
            if schema.get("type") == "int" and not isinstance(v, int):
                raise ValidationError(f"Param {k} must be int, got {type(v)}")
            if "min" in schema and isinstance(v, int) and v < int(schema["min"]):
                raise ValidationError(f"Param {k} must be >= {schema['min']}")
            if "max" in schema and isinstance(v, int) and v > int(schema["max"]):
                raise ValidationError(f"Param {k} must be <= {schema['max']}")
