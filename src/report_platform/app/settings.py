from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="allow")

    reports_dir: str = Field(default="/app/reports", alias="REPORTS_DIR")
    artifacts_dir: str = Field(default="/app/artifacts", alias="ARTIFACTS_DIR")
    renderers_dir: str = Field(default="/app/src/report_platform/reports/renderers", alias="RENDERERS_DIR")

    tg_bot_token: str = Field(alias="TG_BOT_TOKEN")