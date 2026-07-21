from __future__ import annotations

from datetime import datetime, timezone
from uuid import uuid4

import pandas as pd
from sqlglot import exp, parse


MAX_HISTORY_ENTRIES = 50
MAX_RESULT_ROWS = 100


def extract_table_names(sql: str) -> list[str]:
    try:
        statements = parse(sql, read="postgres")
    except Exception:
        return []
    names = []
    for statement in statements:
        for table in statement.find_all(exp.Table):
            name = table.sql(dialect="postgres")
            if name not in names:
                names.append(name)
    return names


def add_history_entry(
    history: list[dict],
    *,
    question: str,
    sql: str,
    query_kind: str,
    schema_source: str,
    schema_label: str,
    schema_hash: str,
    custom_schema: str | None,
) -> str:
    entry_id = str(uuid4())
    history.insert(
        0,
        {
            "id": entry_id,
            "timestamp": datetime.now(timezone.utc),
            "question": question,
            "sql": sql,
            "query_kind": query_kind,
            "schema_source": schema_source,
            "schema_label": schema_label,
            "schema_hash": schema_hash,
            "custom_schema": custom_schema,
            "validation_status": "invalid" if query_kind == "invalid" else "valid",
            "explanation": None,
            "execution_status": "not_run",
            "execution_error": None,
            "result_row_count": None,
            "result_columns": [],
            "result_rows": [],
            "tables": extract_table_names(sql),
        },
    )
    del history[MAX_HISTORY_ENTRIES:]
    return entry_id


def update_history_entry(history: list[dict], entry_id: str | None, **updates) -> None:
    if not entry_id:
        return
    entry = next((item for item in history if item["id"] == entry_id), None)
    if entry:
        entry.update(updates)


def record_execution_result(
    history: list[dict], entry_id: str | None, result_df: pd.DataFrame
) -> None:
    preview = result_df.head(MAX_RESULT_ROWS)
    update_history_entry(
        history,
        entry_id,
        execution_status="success",
        execution_error=None,
        result_row_count=len(result_df),
        result_columns=list(result_df.columns),
        result_rows=preview.to_dict(orient="records"),
    )


def delete_history_entry(history: list[dict], entry_id: str) -> None:
    history[:] = [entry for entry in history if entry["id"] != entry_id]


def filter_history(
    history: list[dict],
    *,
    search: str = "",
    schema_source: str = "All",
    query_kind: str = "All",
    execution_status: str = "All",
    validation_status: str = "All",
) -> list[dict]:
    needle = search.strip().lower()
    filtered = []
    for entry in history:
        searchable = " ".join(
            [entry["question"], entry["sql"], *entry.get("tables", [])]
        ).lower()
        if needle and needle not in searchable:
            continue
        if schema_source != "All" and entry["schema_source"] != schema_source:
            continue
        if query_kind != "All" and entry["query_kind"] != query_kind:
            continue
        if execution_status != "All" and entry["execution_status"] != execution_status:
            continue
        if validation_status != "All" and entry["validation_status"] != validation_status:
            continue
        filtered.append(entry)
    return filtered
