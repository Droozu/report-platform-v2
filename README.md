# Report Platform v2 (Red Database / Firebird 3+)

Единая платформа отчётов: **Red DB -> (xlsx/csv) -> Telegram**.

## Почему `firebird-driver`
- Под Firebird **3.0+** (то, что тебе нужно).
- Поддерживает параметризованные запросы через `?` плейсхолдеры.

## Быстрый старт (локально)

```bash
pip install -e ".[dev]"
cp .env.example .env
report-platform list
report-platform validate epgu_alert
report-platform run epgu_alert --minutes 60
```

## Docker

```bash
docker compose run --rm report-platform run epgu_alert --minutes 60
```

## Как писать параметризованные SQL

Используй **`?`** плейсхолдеры и **явный порядок параметров** в `report.yaml`:

```sql
select * from my_table where change_date >= dateadd(-?, minute to current_timestamp)
```

```yaml
sql_params:
  order: ["minutes"]
```

Платформа сформирует tuple `(minutes,)` и передаст в `cursor.execute(sql, tuple)`.
