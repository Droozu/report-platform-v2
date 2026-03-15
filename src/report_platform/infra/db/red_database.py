from __future__ import annotations
import os
import pandas as pd
from dataclasses import dataclass
import logging
from typing import Sequence

log = logging.getLogger("report_platform.db.red_database")

def debug_sql(sql: str, params: Sequence) -> str:
    parts = sql.split("?")
    result = []
    for i, part in enumerate(parts[:-1]):
        result.append(part)
        value = params[i]
        if isinstance(value, str):
            result.append(f"'{value}'")
        else:
            result.append(str(value))
    result.append(parts[-1])
    return "".join(result)

@dataclass
class RedDatabaseClient:
    host: str
    port: int
    database: str
    user: str
    password: str
    charset: str = "UTF8"

    @classmethod
    def from_env(cls, profile: str) -> RedDatabaseClient:

        prefix = f"DB_{profile.upper()}"
        def need(key: str) -> str:
            v = os.getenv(key)
            if not v:
                raise ValueError(f"Missing env var: {key}")
            return v
        
        host = need(f"{prefix}_HOST")
        port = int(os.getenv(f"{prefix}_PORT", "3050"))
        database = need(f"{prefix}_ALIAS")
        user = need(f"{prefix}_USER")
        password = need(f"{prefix}_PASSWORD")
        charset = os.getenv(f"{prefix}_CHARSET", "UTF8")

        return cls(
            host=host,
            port=port,
            database=database,
            user=user,
            password=password,
            charset=charset,
        )

    def query_df(self, sql: str, params: Sequence) -> pd.DataFrame:
        """Execute SQL with `?` parameter markers (Firebird-driver parameterized statements)."""
        from firebird.driver import connect  # type: ignore
        log.info(params)

        dsn = f"{self.host}/{self.port}:{self.database}"

        log.debug("Connecting to RedDB", extra={"dsn": dsn})

        with connect(dsn, user=self.user, password=self.password, charset=self.charset) as con:
            cur = con.cursor() 
            if params:
                log.debug("FINAL SQL: %s", debug_sql(sql, params))
                cur.execute(sql, tuple(params))
            else:
                cur.execute(sql)
            cols = [c[0] for c in cur.description] if cur.description else []
            rows = cur.fetchall()
            return pd.DataFrame(rows, columns=cols)
