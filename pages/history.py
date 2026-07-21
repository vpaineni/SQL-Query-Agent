from datetime import datetime, timezone
from math import ceil

import pandas as pd
import streamlit as st

from app_state import reuse_history_entry
from history_manager import delete_history_entry, filter_history
from sql_tools.sql_validator import format_sql
from ui_components import render_badge, render_page_header


PAGE_SIZE = 5


@st.dialog("Clear session history?")
def _confirm_clear() -> None:
    st.warning("This removes all generated queries stored in the current session.")
    cancel, confirm = st.columns(2)
    if cancel.button("Cancel", width="stretch"):
        st.rerun()
    if confirm.button("Clear History", type="primary", width="stretch"):
        st.session_state["history"].clear()
        st.session_state["current_history_id"] = None
        st.session_state["history_page"] = 1
        st.rerun()


def _reset_page() -> None:
    st.session_state["history_page"] = 1


def _relative_timestamp(value: datetime) -> str:
    now = datetime.now(timezone.utc)
    timestamp = value if value.tzinfo else value.replace(tzinfo=timezone.utc)
    seconds = max(0, int((now - timestamp).total_seconds()))
    if seconds < 60:
        return "just now"
    minutes = seconds // 60
    if minutes < 60:
        return f"{minutes} min{'s' if minutes != 1 else ''} ago"
    hours = minutes // 60
    if hours < 24:
        return f"{hours} hour{'s' if hours != 1 else ''} ago"
    days = hours // 24
    if days < 7:
        return f"{days} day{'s' if days != 1 else ''} ago"
    return timestamp.astimezone().strftime("%b %d, %Y")


def _delete_entry(entry_id: str) -> None:
    delete_history_entry(st.session_state["history"], entry_id)
    _reset_page()


def _render_entry_status(entry: dict) -> None:
    if entry["validation_status"] != "valid":
        render_badge("INVALID SQL", "error")
    elif entry["query_kind"] == "read":
        render_badge("VALIDATED READ", "success")
    else:
        render_badge("REVIEW ONLY", "warning")


def _render_execution_details(entry: dict) -> None:
    status = entry["execution_status"]
    if status == "success":
        count = entry.get("result_row_count") or 0
        st.markdown(
            '<div class="history-result"><strong>EXECUTION RESULT</strong><br>'
            f'{count} row(s) returned</div>',
            unsafe_allow_html=True,
        )
        if entry.get("result_rows"):
            with st.expander("View stored result preview"):
                st.dataframe(
                    pd.DataFrame(
                        entry["result_rows"], columns=entry["result_columns"]
                    ),
                    width="stretch",
                    hide_index=True,
                )
                if count > len(entry["result_rows"]):
                    st.caption(
                        f"Showing the first {len(entry['result_rows'])} stored rows."
                    )
    elif status == "error":
        st.error(entry.get("execution_error") or "Execution failed.")
    else:
        st.caption("This query has not been executed during the current session.")


def _render_entry(entry: dict) -> None:
    entry_id = entry["id"]
    question = " ".join((entry["question"] or "Untitled query").split())
    if len(question) > 105:
        question = question[:102] + "..."
    schema_label = (
        "Uploaded Schema" if entry["schema_source"] == "custom" else "Sample Schema"
    )
    status_label = (
        "Invalid SQL"
        if entry["validation_status"] != "valid"
        else "Validated Read"
        if entry["query_kind"] == "read"
        else "Review Only"
    )
    label = (
        f"{question}  ·  {schema_label}  ·  {status_label}  ·  "
        f"{_relative_timestamp(entry['timestamp'])}"
    )
    with st.expander(label, expanded=False):
        display_sql = format_sql(entry["sql"])
        metadata, schema_badge, validation_badge, delete = st.columns(
            [5, 1.5, 1.5, 1], vertical_alignment="center"
        )
        metadata.caption(
            f"{entry['query_kind'].replace('_', ' ').title()} query · PostgreSQL · "
            f"{entry['execution_status'].replace('_', ' ').title()}"
        )
        with schema_badge:
            render_badge(schema_label)
        with validation_badge:
            _render_entry_status(entry)
        if delete.button("Delete", key=f"delete_{entry_id}", width="stretch"):
            _delete_entry(entry_id)
            st.rerun()
        st.divider()
        sql_column, detail_column = st.columns([6, 6], gap="large")
        with sql_column:
            st.markdown("#### Generated SQL")
            st.code(display_sql, language="sql", line_numbers=True)
            st.download_button(
                "Download .sql",
                display_sql.encode("utf-8"),
                file_name=f"query_{entry_id[:8]}.sql",
                mime="text/sql",
                key=f"download_{entry_id}",
            )
        with detail_column:
            st.markdown("#### AI Explanation")
            if entry.get("explanation"):
                st.markdown(entry["explanation"])
            else:
                st.caption("No AI explanation was stored for this query.")
            _render_execution_details(entry)
            if st.button(
                "Reuse Query",
                type="primary",
                key=f"reuse_{entry_id}",
                width="stretch",
            ):
                reuse_history_entry(entry)
                st.switch_page("pages/query_workspace.py")


def _render_pagination(total_entries: int) -> None:
    total_pages = max(1, ceil(total_entries / PAGE_SIZE))
    current = min(max(1, st.session_state.get("history_page", 1)), total_pages)
    st.session_state["history_page"] = current
    st.divider()
    label, controls = st.columns([7, 5], vertical_alignment="center")
    start = (current - 1) * PAGE_SIZE + 1
    end = min(current * PAGE_SIZE, total_entries)
    label.markdown(
        f'<span class="history-page-count">Showing {start}–{end} of {total_entries} queries</span>',
        unsafe_allow_html=True,
    )
    with controls:
        first_visible = max(1, min(current - 2, total_pages - 4))
        last_visible = min(total_pages, first_visible + 4)
        visible_pages = list(range(first_visible, last_visible + 1))
        columns = st.columns(len(visible_pages) + 2)
        if columns[0].button("Previous", disabled=current == 1, width="stretch"):
            st.session_state["history_page"] = current - 1
            st.rerun()
        for column, page_number in zip(columns[1:-1], visible_pages):
            if column.button(
                str(page_number),
                type="primary" if page_number == current else "secondary",
                key=f"history_page_{page_number}",
                width="stretch",
            ):
                st.session_state["history_page"] = page_number
                st.rerun()
        if columns[-1].button("Next", disabled=current == total_pages, width="stretch"):
            st.session_state["history_page"] = current + 1
            st.rerun()


def render() -> None:
    title_column, action_column = st.columns([7, 5], vertical_alignment="bottom")
    with title_column:
        render_page_header(
            "Query History",
            "Manage and reuse SQL generated during this session.",
        )
    history = st.session_state["history"]
    with action_column:
        search_column, clear_column = st.columns([3, 2], vertical_alignment="bottom")
        search = search_column.text_input(
            "Search history",
            placeholder="Search prompts or SQL...",
            key="history_search",
            on_change=_reset_page,
        )
        if clear_column.button(
            "Clear Session", width="stretch", disabled=not history
        ):
            _confirm_clear()

    with st.container(border=True):
        st.markdown("#### Filters")
        schema_column, type_column, validation_column, execution_column = st.columns(4)
        schema_source = schema_column.selectbox(
            "Schema",
            ("All", "sample", "custom"),
            format_func=str.title,
            key="history_schema_filter",
            on_change=_reset_page,
        )
        query_kind = type_column.selectbox(
            "Query type",
            ("All", "read", "write", "invalid"),
            format_func=str.title,
            key="history_type_filter",
            on_change=_reset_page,
        )
        validation_status = validation_column.selectbox(
            "Validation",
            ("All", "valid", "invalid"),
            format_func=str.title,
            key="history_validation_filter",
            on_change=_reset_page,
        )
        execution_status = execution_column.selectbox(
            "Execution",
            ("All", "not_run", "success", "error"),
            format_func=lambda value: value.replace("_", " ").title(),
            key="history_execution_filter",
            on_change=_reset_page,
        )

    filtered = filter_history(
        history,
        search=search,
        schema_source=schema_source,
        query_kind=query_kind,
        execution_status=execution_status,
        validation_status=validation_status,
    )
    if not history:
        st.markdown(
            '<div class="empty-state">Generate a query to begin session history.</div>',
            unsafe_allow_html=True,
        )
        return
    if not filtered:
        st.info("No history entries match the selected filters.")
        return

    total_pages = max(1, ceil(len(filtered) / PAGE_SIZE))
    current = min(st.session_state.get("history_page", 1), total_pages)
    st.session_state["history_page"] = current
    start = (current - 1) * PAGE_SIZE
    visible = filtered[start : start + PAGE_SIZE]
    for entry in visible:
        _render_entry(entry)
    _render_pagination(len(filtered))


render()
