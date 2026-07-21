import streamlit as st
from html import escape

from app_state import get_active_schema_metadata, reset_query_state, set_practice_question
from history_manager import (
    add_history_entry,
    record_execution_result,
    update_history_entry,
)
from llm_service import generate_sql
from schema.schema_uploader import render_schema_input
from sql_tools.sql_executor import execute_query
from sql_tools.sql_explainer import explain_sql
from sql_tools.sql_validator import (
    QueryKind,
    classify_sql,
    format_sql,
    is_read_only_sql,
)
from ui_components import render_badge, render_page_header


def _handle_schema_choice_change() -> None:
    selected_choice = st.session_state.get("schema_choice_selector", "Sample Schema")
    if selected_choice != st.session_state.get("active_schema_choice"):
        st.session_state["active_schema_choice"] = selected_choice
        reset_query_state()


def _render_schema_selector() -> None:
    pending_schema = st.session_state.pop("pending_uploaded_schema", None)
    if pending_schema:
        st.session_state["uploaded_schema"] = pending_schema
        st.session_state["active_schema_choice"] = "Uploaded Schema"
        st.session_state["schema_choice_selector"] = "Uploaded Schema"
        st.session_state["show_schema_input"] = False
        reset_query_state()

    uploaded_schema = st.session_state.get("uploaded_schema")
    options = ["Sample Schema"] + (["Uploaded Schema"] if uploaded_schema else [])
    if st.session_state.get("active_schema_choice") not in options:
        st.session_state["active_schema_choice"] = "Sample Schema"
    if (
        st.session_state.get("schema_choice_selector")
        != st.session_state["active_schema_choice"]
    ):
        st.session_state["schema_choice_selector"] = st.session_state[
            "active_schema_choice"
        ]
    selector_column, upload_column = st.columns([3, 2], vertical_alignment="bottom")
    with selector_column:
        st.segmented_control(
            "Schema source",
            options=options,
            key="schema_choice_selector",
            on_change=_handle_schema_choice_change,
        )
    with upload_column:
        if st.button("Upload Custom Schema", width="stretch"):
            st.session_state["show_schema_input"] = not st.session_state.get(
                "show_schema_input", False
            )

    if st.session_state.get("show_schema_input"):
        with st.container(border=True):
            custom_schema = render_schema_input()
            if custom_schema:
                st.session_state["pending_uploaded_schema"] = custom_schema
                st.rerun()


def _generate_query(question: str, schema_text: str, schema_hash: str) -> None:
    if not question.strip():
        st.warning("Please enter a question.")
        return
    reset_query_state()
    try:
        with st.spinner("Generating SQL..."):
            sql = generate_sql(question, schema_text)
        query_kind = classify_sql(sql)
        st.session_state["sql_query"] = sql
        st.session_state["query_kind"] = query_kind.value
        st.session_state["current_history_id"] = add_history_entry(
            st.session_state["history"],
            question=question,
            sql=sql,
            query_kind=query_kind.value,
            schema_source=st.session_state["schema_source"],
            schema_label=(
                "Uploaded Schema"
                if st.session_state["schema_source"] == "custom"
                else "Sample PostgreSQL Database"
            ),
            schema_hash=schema_hash,
            custom_schema=(
                st.session_state.get("uploaded_schema")
                if st.session_state["schema_source"] == "custom"
                else None
            ),
        )
    except Exception as exc:
        st.error(f"Error generating SQL: {exc}")


def _execute_current_query() -> None:
    sql = st.session_state.get("sql_query")
    if st.session_state.get("schema_source") != "sample":
        st.error("Queries generated from a custom schema cannot be executed.")
        return
    if not sql or not is_read_only_sql(sql):
        st.error("Only read-only SQL queries can be executed.")
        return
    try:
        with st.spinner("Executing query..."):
            result = execute_query(sql)
        st.session_state["result_df"] = result
        record_execution_result(
            st.session_state["history"],
            st.session_state.get("current_history_id"),
            result,
        )
    except Exception as exc:
        update_history_entry(
            st.session_state["history"],
            st.session_state.get("current_history_id"),
            execution_status="error",
            execution_error=str(exc),
        )
        st.error(f"Execution failed: {exc}")


def _render_schema_companion(metadata) -> None:
    source_label = (
        "Custom Schema Loaded"
        if metadata.source == "custom"
        else "Connected to Cloud DB"
    )
    st.markdown(
        f'<div class="schema-status">{escape(source_label)}</div>',
        unsafe_allow_html=True,
    )
    if not metadata.tables:
        st.info("No tables are available in the active schema.")
        return

    heading, search = st.columns([3, 2], vertical_alignment="center")
    heading.markdown(
        '<div class="schema-tree-heading">'
        f'{"UPLOADED" if metadata.source == "custom" else "PUBLIC"} SCHEMA TABLES'
        '</div>',
        unsafe_allow_html=True,
    )
    with search:
        table_filter = st.text_input(
            "Filter tables",
            key=f"workspace_schema_filter_{metadata.fingerprint[:8]}",
            placeholder="Filter tables...",
            label_visibility="collapsed",
        )

    visible_tables = [
        table
        for table in metadata.tables
        if table_filter.casefold() in table.qualified_name.casefold()
    ]
    if not visible_tables:
        st.markdown(
            '<div class="schema-tree-empty">No matching tables.</div>',
            unsafe_allow_html=True,
        )
        return

    table_rows = []
    for index, table in enumerate(visible_tables):
        column_rows = []
        for column in table.columns:
            key_labels = [
                constraint
                for constraint in column.constraints
                if constraint in {"PRIMARY KEY", "FOREIGN KEY", "UNIQUE"}
            ]
            key_class = " schema-column-key" if key_labels else ""
            type_label = " ".join([column.data_type, *key_labels])
            column_rows.append(
                '<div class="schema-column-row">'
                f'<span class="schema-column-name{key_class}">{escape(column.name)}</span>'
                f'<span class="schema-column-type">{escape(type_label)}</span>'
                '</div>'
            )
        table_rows.append(
            f'<details class="schema-table-row"{" open" if index < 2 else ""}>'
            '<summary>'
            f'<span class="schema-table-name">{escape(table.name)}</span>'
            f'<span class="schema-column-count">{len(table.columns)} columns</span>'
            '</summary>'
            f'<div class="schema-column-list">{"".join(column_rows)}</div>'
            '</details>'
        )
    st.markdown(
        f'<div class="schema-tree">{"".join(table_rows)}</div>',
        unsafe_allow_html=True,
    )


def _render_query_status() -> None:
    kind = QueryKind(st.session_state["query_kind"])
    if kind is QueryKind.READ:
        if st.session_state["schema_source"] == "sample":
            render_badge("VALIDATED · READ ONLY", "success")
        else:
            render_badge("READ ONLY · EXECUTION DISABLED FOR CUSTOM SCHEMAS", "warning")
    elif kind is QueryKind.WRITE:
        render_badge("WRITE QUERY · REVIEW ONLY", "warning")
    else:
        render_badge("INVALID SQL", "error")


def render() -> None:
    practice_question = st.query_params.get("practice")
    if practice_question:
        set_practice_question(str(practice_question))
        del st.query_params["practice"]

    render_page_header(
        "Query Workspace",
        "Transform natural language into safe, validated PostgreSQL queries"
        " using AI-powered schema analysis.",
    )
    left, right = st.columns([7, 5], gap="large")
    with left:
        _render_schema_selector()
    try:
        metadata = get_active_schema_metadata()
    except Exception as exc:
        st.error(f"Unable to load schema metadata: {exc}")
        st.stop()

    schema_text = metadata.to_llm_text()
    previous_hash = st.session_state.get("active_schema_hash")
    if previous_hash and previous_hash != metadata.fingerprint:
        reset_query_state()
    st.session_state["active_schema_hash"] = metadata.fingerprint

    with left:
        st.text_area(
            "DESCRIBE YOUR QUERY",
            key="question_input",
            height=125,
            placeholder="e.g., Show monthly order totals for the last year...",
        )
        generate_spacer, generate_action = st.columns([3, 1], vertical_alignment="bottom")
        with generate_action:
            if st.button("Generate SQL", type="primary", width="stretch"):
                _generate_query(
                    st.session_state["question_input"],
                    schema_text,
                    metadata.fingerprint,
                )

        sql = st.session_state.get("sql_query")
        if sql:
            heading, status = st.columns([4, 5], vertical_alignment="center")
            heading.markdown("### Generated SQL")
            with status:
                _render_query_status()
            st.markdown('<div class="generated-sql-marker"></div>', unsafe_allow_html=True)
            st.code(format_sql(sql), language="sql", line_numbers=True)

            execute_column, download_column, action_spacer = st.columns([2, 2, 3])
            with execute_column:
                if (
                    st.session_state["query_kind"] == QueryKind.READ.value
                    and st.session_state["schema_source"] == "sample"
                    and st.button("Execute Query", type="primary", width="stretch")
                ):
                    _execute_current_query()
            result = st.session_state.get("result_df")
            if result is not None and not result.empty:
                with download_column:
                    st.download_button(
                        "Download CSV",
                        result.to_csv(index=False).encode("utf-8"),
                        "query_results.csv",
                        "text/csv",
                        width="stretch",
                    )

        result = st.session_state.get("result_df")
        if result is not None:
            with st.container(border=True):
                result_heading, result_count = st.columns([4, 2], vertical_alignment="center")
                result_heading.markdown("### Query Results")
                result_count.caption(f"{len(result)} row(s) returned")
                if result.empty:
                    st.info("Query executed successfully, but returned no rows.")
                else:
                    st.dataframe(result, width="stretch", hide_index=True)

    with right:
        st.markdown('<div class="workspace-companion"></div>', unsafe_allow_html=True)
        sql = st.session_state.get("sql_query")
        default_tab = "AI Explanation" if sql else "Schema Explorer"
        tab_key = f"workspace_tabs_{metadata.fingerprint[:8]}_{hash(sql) if sql else 'empty'}"
        schema_tab, explanation_tab = st.tabs(
            ["Schema Explorer", "AI Explanation"],
            default=default_tab,
            key=tab_key,
        )
        with schema_tab:
            _render_schema_companion(metadata)
        with explanation_tab:
            if not sql:
                st.markdown(
                    '<div class="empty-state">Generate a SQL query to see an explanation.</div>',
                    unsafe_allow_html=True,
                )
            else:
                if st.session_state.get("explanation") is None:
                    try:
                        with st.spinner("Generating explanation..."):
                            st.session_state["explanation"] = explain_sql(sql, schema_text)
                        update_history_entry(
                            st.session_state["history"],
                            st.session_state.get("current_history_id"),
                            explanation=st.session_state["explanation"],
                        )
                    except Exception as exc:
                        st.error(f"Error generating explanation: {exc}")
                if st.session_state.get("explanation"):
                    st.markdown(st.session_state["explanation"])


render()
