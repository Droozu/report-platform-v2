from __future__ import annotations

import logging
from pathlib import Path
from typing import Optional
import pandas as pd
from openpyxl import load_workbook

from report_platform.core.utils import load_module_from_path

log = logging.getLogger("summery")

_COLUMN_MAPPING = {
    "QUERY": "F",
    "RESPONSE": "G",
    "RESPASDATE": "H",
    "RESPNODATE": "I",
    "AVGALL": "J",
    "AVGOVER3MIN": "K",
    "AVGLESS3MIN": "L",
}

def render(df: pd.DataFrame, out_path: Path, spec) -> Path:
    filename = spec.output.filename.replace("{current_day}", spec.params_runtime.get("current_day", ""))
    filepath = out_path / filename


    data_dict_temp = None

    data_model_path = Path(spec.base_dir) / f"{spec.output.data_model}.py"
    log.info(data_model_path)
    module = load_module_from_path(
        module_name=f"{spec.output.data_model}",
        file_path=data_model_path
    )

    data_dict = getattr(module, "data_model_list", {})
        
    if not isinstance(data_dict, dict):
        log.warning(f"data_dict in {data_model_path} is not a dict, using empty dict")
        data_dict = {}

    for _, row in df.iterrows():
        data_dict[row['METAOBJECT_CAPTION']] = {
            'QUERY': row['QUERY'],
            'RESPONSE': row['RESPONSE'],
            'RESPASDATE': row['RESPASDATE'],
            'RESPNODATE': row['RESPNODATE'],
            'AVGALL': row['AVGALL'],
            'AVGOVER3MIN': row['AVGOVER3MIN'],
            'AVGLESS3MIN': row['AVGLESS3MIN']
        }

    template_path = spec.base_dir / spec.output.template
    if not template_path.exists():
        raise FileNotFoundError(
            f"summery_report renderer requires output.template (Excel template file): {template_path}"
        )

    required_cols = {"METAOBJECT_CAPTION"} | set(_COLUMN_MAPPING.keys())
    missing = [c for c in required_cols if c not in df.columns]
    if missing:
        raise ValueError(f"Missing required columns for summery_report renderer: {missing}")

    wb = load_workbook(template_path)
    main_sheet = wb.active
    main_sheet['B3'] = f"{spec.params_runtime.get('yesterday_day', '')}-{spec.params_runtime.get('current_day', '')}"
    # Проходим по строкам Excel (начиная с 3 строки, так как заголовки в 1-2)
    for row in range(3, 15):  # Строки с 3 по 14
        # Получаем значение из столбца D (наименование запроса)
        query_name = main_sheet[f'D{row}'].value

        if query_name and query_name in data_dict:
            # Если найден соответствующий запрос, заполняем данные
            data = data_dict[query_name]
            for field, column in _COLUMN_MAPPING.items():
                if field in data:
                    if str(data[field]).find("."):
                        main_sheet[f'{column}{row}'] = float(data[field])
                    else:
                        main_sheet[f'{column}{row}'] = int(data[field])

    wb.save(filepath)
    return filepath
