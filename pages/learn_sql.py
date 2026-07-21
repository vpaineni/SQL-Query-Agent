import pandas as pd
import streamlit as st

from app_state import set_practice_question
from ui_components import render_page_header, render_reference_card


REFERENCE = {
    "SELECT": {
        "description": "Retrieve rows and columns from one or more tables.",
        "syntax": "SELECT column_name\nFROM schema.table_name\nWHERE condition\nORDER BY column_name;",
        "notes": "Use WHERE to filter, ORDER BY to sort, and LIMIT while exploring large datasets.",
    },
    "INSERT": {
        "description": "Add one or more rows to a table.",
        "syntax": "INSERT INTO schema.table_name (column_a, column_b)\nVALUES (value_a, value_b)\nRETURNING *;",
        "notes": "List columns explicitly and use RETURNING to inspect inserted rows. Write SQL is review-only in this app.",
    },
    "UPDATE": {
        "description": "Change values in existing rows.",
        "syntax": "UPDATE schema.table_name\nSET column_name = new_value\nWHERE condition\nRETURNING *;",
        "notes": "Always verify the WHERE condition. An UPDATE without WHERE affects every row.",
    },
    "DELETE": {
        "description": "Remove matching rows from a table.",
        "syntax": "DELETE FROM schema.table_name\nWHERE condition\nRETURNING *;",
        "notes": "Preview the same WHERE clause with SELECT first. Delete statements cannot be executed in this app.",
    },
}

PRACTICE_QUESTIONS = [
    "Show all customers from Chicago.",
    "List every order with the customer name, product, and amount.",
    "Calculate the total order amount for each customer.",
    "Find customers whose total spending is above the average customer spending.",
    "Rank orders by amount within each customer using a window function.",
    "Use a CTE to show the customer with the highest total order amount.",
]


def render() -> None:
    render_page_header(
        "Master PostgreSQL Fundamentals",
        "Learn practical PostgreSQL concepts, patterns, and prompting techniques.",
    )

    fundamentals, tips = st.columns([8, 4], gap="large")
    with fundamentals:
        st.markdown("### PostgreSQL Fundamentals")
        cards = st.columns(3)
        with cards[0]:
            render_reference_card(
                "ACID Compliance",
                "Transactions preserve atomicity, consistency, isolation, and durability for reliable data changes.",
            )
        with cards[1]:
            render_reference_card(
                "Extensibility",
                "PostgreSQL supports extensions, custom functions, operators, indexes, and specialized data types.",
            )
        with cards[2]:
            render_reference_card(
                "Robust Types",
                "Use arrays, JSONB, ranges, UUIDs, timestamps, enums, and precise numeric types.",
            )
    with tips:
        with st.container(border=True):
            st.markdown("### AI Query Tips")
            st.markdown(
                "- Name the tables or business entities you mean.\n"
                "- State filters, date ranges, sorting, and limits.\n"
                "- Describe join relationships in business language.\n"
                "- Ask for the desired output columns and grouping."
            )

    st.markdown("### Query Reference")
    tabs = st.tabs(list(REFERENCE))
    for tab, (operation, content) in zip(tabs, REFERENCE.items()):
        with tab:
            description, example = st.columns([5, 7], gap="large")
            with description:
                st.markdown(f"#### {operation} Query")
                st.write(content["description"])
                st.info(content["notes"])
            with example:
                st.code(content["syntax"], language="sql", line_numbers=True)

    st.markdown("### Common SQL Patterns")
    patterns = st.columns(4)
    pattern_content = [
        (
            "Joins",
            "Combine related rows with INNER, LEFT, RIGHT, or FULL JOIN.",
            "https://www.w3schools.com/postgresql/postgresql_joins.php",
        ),
        (
            "Aggregation",
            "Summarize groups with COUNT, SUM, AVG, MIN, and MAX.",
            "https://www.w3schools.com/postgresql/postgresql_groupby.php",
        ),
        (
            "CTEs",
            "Name intermediate result sets with WITH for readable multi-step queries.",
            "https://www.postgresql.org/docs/current/queries-with.html",
        ),
        (
            "Window Functions",
            "Calculate rankings and running values without collapsing rows.",
            "https://www.postgresql.org/docs/current/tutorial-window.html",
        ),
    ]
    for column, (title, body, href) in zip(patterns, pattern_content):
        with column:
            render_reference_card(title, body, href, borderless=True)

    cheat_sheet, practice = st.columns([6, 6], gap="large")
    with cheat_sheet:
        st.markdown("### PostgreSQL Cheat Sheet")
        cheat_rows = [
            ("INTEGER / NUMERIC", "Whole and precise decimal numbers"),
            ("TEXT / VARCHAR", "Variable-length text"),
            ("JSONB", "Indexed semi-structured data"),
            ("ILIKE", "Case-insensitive pattern matching"),
            ("IS NULL", "Null-safe missing-value check"),
            ("COALESCE", "First non-null value"),
            ("NOW() / DATE_TRUNC", "Current time and date grouping"),
            ("::", "PostgreSQL type casting"),
            ("BTREE / GIN / GiST", "Common index strategies"),
        ]
        st.dataframe(
            pd.DataFrame(cheat_rows, columns=["Feature", "Purpose"]),
            width="stretch",
            hide_index=True,
        )
    with practice:
        st.markdown("### Practice Questions")
        for index, question in enumerate(PRACTICE_QUESTIONS):
            label, action = st.columns([5, 1], vertical_alignment="center")
            label.markdown(question)
            if action.button("Use", key=f"practice_{index}"):
                set_practice_question(question)
                st.switch_page("pages/query_workspace.py")
            if index < len(PRACTICE_QUESTIONS) - 1:
                st.divider()


render()
