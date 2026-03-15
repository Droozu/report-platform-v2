import typer
from rich import print as rprint



from report_platform.app.log_setup import setup_logging
from report_platform.app.settings import Settings
from report_platform.core.pipeline import run_report
from report_platform.infra.storage.artifacts import ArtifactStore
from report_platform.infra.telegram.client import TelegramClient
from report_platform.infra.db.red_database import RedDatabaseClient
from report_platform.reports.loader import list_reports, load_report_spec
from report_platform.reports.validator import validate_report_spec

app = typer.Typer(add_completion=False)

@app.command()
def list() -> None:
    setup_logging()
    settings = Settings()
    reports = list_reports(settings.reports_dir)
    if not reports:
        rprint("[yellow]No reports found.[/yellow]")
        raise typer.Exit(code=1)
    for name in reports:
        rprint(f"- [cyan]{name}[/cyan]")

@app.command()
def validate(report: str) -> None:
    setup_logging()
    settings = Settings()
    spec = load_report_spec(settings.reports_dir, report)
    validate_report_spec(spec)
    rprint(f"[green]OK[/green] {report}")

@app.command()
def run(
    report: str,
    minutes: int = typer.Option(None, help="Override param: minutes"),
    dry_run: bool = typer.Option(False, help="Build artifact, but do not deliver to Telegram"),
) -> None:
    setup_logging()
    settings = Settings()

    spec = load_report_spec(settings.reports_dir, settings.renderers_dir, report)
    if minutes is not None:
        spec.params_runtime["minutes"] = minutes

    validate_report_spec(spec)

    db = RedDatabaseClient.from_env(profile=spec.db)
    tg = TelegramClient(token=settings.tg_bot_token)
    store = ArtifactStore(artifacts_dir=settings.artifacts_dir)

    result = run_report(spec=spec, db=db, telegram=tg, store=store, dry_run=dry_run)

    rprint(f"[bold]Report:[/bold] {spec.name}")
    rprint(f"[bold]Rows:[/bold] {result.rows}")
    if result.artifact_path:
        rprint(f"[bold]Artifact:[/bold] {result.artifact_path}")
    rprint(f"[bold]Delivered:[/bold] {result.delivered}")

if __name__ == "__main__":
    app()
