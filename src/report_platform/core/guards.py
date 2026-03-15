import re
from report_platform.core.errors import ValidationError

_FORBIDDEN = re.compile(r"\b(UPDATE|DELETE|INSERT|MERGE|ALTER|DROP|TRUNCATE|GRANT|REVOKE)\b", re.IGNORECASE)

def ensure_safe_sql(sql: str, require_select_or_with: bool = True) -> None:
    # forbid DML/DDL
    if _FORBIDDEN.search(sql):
        raise ValidationError("SQL guard failed: forbidden statement detected (DML/DDL).")
    if require_select_or_with:
        s = sql.lstrip().upper()
        if not (s.startswith("SELECT") or s.startswith("WITH")):
            raise ValidationError("SQL guard failed: query must start with SELECT or WITH.")
