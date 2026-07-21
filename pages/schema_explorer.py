import pandas as pd
import streamlit as st

from app_state import get_active_schema_metadata, reset_query_state
from llm_service import generate_schema_summary, generate_suggested_questions
from ui_components import render_page_header


def _dot_escape(value: str) -> str:
    return value.replace("\\", "\\\\").replace('"', '\\"')


def _relationship_graph(metadata) -> None:
    if not metadata.tables:
        st.info("No tables are available for relationship visualization.")
        return

    node_fill, node_border, node_text, edge_color = (
        "#1e293b",
        "#bdc2ff",
        "#dae2fd",
        "#bdc2ff",
    )
    lines = [
        "digraph schema {",
        '  graph [rankdir="LR", bgcolor="transparent", pad="0.25", nodesep="0.55", ranksep="0.9"];',
        (
            '  node [shape="box", style="rounded,filled", margin="0.16,0.10", '
            f'fillcolor="{node_fill}", color="{node_border}", fontcolor="{node_text}", '
            'penwidth="1.8", fontname="Arial", fontsize="11"];'
        ),
        (
            f'  edge [color="{edge_color}", fontcolor="{edge_color}", penwidth="1.8", '
            'fontname="Arial", fontsize="10", arrowsize="0.8"];'
        ),
    ]
    for table in metadata.tables:
        key_columns = [
            column.name
            for column in table.columns
            if "PRIMARY KEY" in column.constraints
        ]
        subtitle = f"PK: {', '.join(key_columns)}" if key_columns else f"{len(table.columns)} columns"
        table_name = _dot_escape(table.qualified_name)
        label = _dot_escape(f"{table.qualified_name}\n{subtitle}")
        lines.append(f'  "{table_name}" [label="{label}"];')

    dependency_rows = []
    for relationship in metadata.relationships:
        if not (
            metadata.get_table(relationship.source_table)
            and metadata.get_table(relationship.target_table)
        ):
            continue
        source = _dot_escape(relationship.source_table)
        target = _dot_escape(relationship.target_table)
        columns = ", ".join(relationship.source_columns)
        target_columns = ", ".join(relationship.target_columns)
        edge_label = _dot_escape(f"{columns} → {target_columns}")
        lines.append(f'  "{source}" -> "{target}" [label="{edge_label}"];')
        dependency_rows.append(
            {
                "From table": relationship.source_table,
                "Foreign key": columns,
                "References": f"{relationship.target_table} ({target_columns})",
            }
        )
    lines.append("}")
    st.graphviz_chart("\n".join(lines), width="stretch")
    if dependency_rows:
        st.caption("Relationship dependencies")
        st.dataframe(pd.DataFrame(dependency_rows), width="stretch", hide_index=True)
    else:
        st.caption("No foreign-key relationships were detected.")


def _render_table_details(table, metadata) -> None:
    rows = []
    foreign_key_columns = {
        column
        for relationship in metadata.relationships
        if relationship.source_table == table.qualified_name
        for column in relationship.source_columns
    }
    for column in table.columns:
        constraints = list(column.constraints)
        if column.name in foreign_key_columns:
            constraints.append("FOREIGN KEY")
        if not column.nullable and "NOT NULL" not in constraints:
            constraints.append("NOT NULL")
        rows.append(
            {
                "Column": column.name,
                "Data type": column.data_type,
                "Constraints": ", ".join(constraints) or "—",
                "Default": column.default or "—",
            }
        )
    st.markdown(f"### {table.qualified_name}")
    st.dataframe(pd.DataFrame(rows), width="stretch", hide_index=True)
    if table.constraints:
        st.caption("Table constraints: " + " · ".join(table.constraints))
    with st.expander("View Full Schema DDL"):
        st.code(table.ddl, language="sql", line_numbers=True)


def _render_ai_insights(metadata) -> None:
    schema_text = metadata.to_llm_text()
    fingerprint = metadata.fingerprint
    summary_cache = st.session_state["schema_summaries"]
    question_cache = st.session_state["suggested_questions"]
    summary_column, question_column = st.columns(2)
    with summary_column:
        st.markdown("### AI Schema Summary")
        if st.button("Generate Schema Summary", width="stretch"):
            try:
                with st.spinner("Summarizing schema..."):
                    summary_cache[fingerprint] = generate_schema_summary(schema_text)
            except Exception as exc:
                st.error(f"Unable to generate summary: {exc}")
        if fingerprint in summary_cache:
            st.markdown(summary_cache[fingerprint])
        else:
            st.caption("Generate an architectural overview when you need it.")

    with question_column:
        st.markdown("### Suggested Questions")
        if st.button("Generate Suggested Questions", width="stretch"):
            try:
                with st.spinner("Generating questions..."):
                    question_cache[fingerprint] = generate_suggested_questions(schema_text)
            except Exception as exc:
                st.error(f"Unable to generate questions: {exc}")
        if fingerprint in question_cache:
            for index, question in enumerate(question_cache[fingerprint]):
                label, action = st.columns([5, 1], vertical_alignment="center")
                label.markdown(question)
                if action.button("Use", key=f"schema_question_{fingerprint}_{index}"):
                    st.session_state["question_input"] = question
                    reset_query_state()
                    st.switch_page("pages/query_workspace.py")
                if index < len(question_cache[fingerprint]) - 1:
                    st.divider()
        else:
            st.caption("Generate schema-aware prompts on demand.")


def render() -> None:
    render_page_header(
        "Schema Explorer",
        "Inspect tables, constraints, and relationships in the active schema.",
    )
    try:
        metadata = get_active_schema_metadata()
    except Exception as exc:
        st.error(f"Unable to load schema metadata: {exc}")
        st.stop()

    active_label = (
        "Uploaded Schema" if metadata.source == "custom" else "Sample PostgreSQL Database"
    )
    st.caption(f"Active schema: {active_label}")

    metric_columns = st.columns(4)
    metric_columns[0].metric("Tables / Views", len(metadata.tables))
    metric_columns[1].metric(
        "Total Columns", sum(len(table.columns) for table in metadata.tables)
    )
    metric_columns[2].metric("Relationships", len(metadata.relationships))
    metric_columns[3].metric(
        "Constraints",
        sum(len(column.constraints) for table in metadata.tables for column in table.columns)
        + sum(len(table.constraints) for table in metadata.tables),
    )

    selector, details = st.columns([3, 9], gap="large")
    with selector:
        choices = [table.qualified_name for table in metadata.tables]
        if not choices:
            st.info("No matching tables.")
            selected = None
        else:
            if st.session_state.get("schema_selected_table") not in choices:
                st.session_state["schema_selected_table"] = choices[0]
            selected = st.radio(
                "Tables",
                choices,
                key="schema_selected_table",
                label_visibility="collapsed",
            )
    with details:
        if selected:
            table = metadata.get_table(selected)
            if table:
                _render_table_details(table, metadata)

    st.markdown("### Relationship Viewer")
    _relationship_graph(metadata)
    _render_ai_insights(metadata)


render()
